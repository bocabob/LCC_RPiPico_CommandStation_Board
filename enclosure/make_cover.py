#!/usr/bin/env python3
"""Make a top cover's plan from the KiCad board, for the Fusion 360 script beside it.

    py make_cover.py [cover_settings.json]

Reads the settings (cover_settings.json next to this file by default) and the board they
name. kicad-cli exports the board's 3D model, which gives each part's height; parts without
a model take their height from the settings. Writes, next to the settings:
  <script>/cover_plan.json   every solid and cut, in mm, for <script>/<script>.py in Fusion 360
  cover_check.svg            the cover over the board: a top view and the four walls (the
                             settings' check_svg names it otherwise)
and prints what it checked. It stops if anything under the lid would hit a part, or two
things under it would be in the same place.

The fan goes on the lid, or under it (fan.mount "inside"). A display (the settings' display)
hangs under the lid, its face against the lid's underside, behind a window.

The plan's frame: x to the right and y up as the board is seen from above (KiCad's y turned
over), z up, origin at the board's left and bottom edges (KiCad view) on its top face.
Edges are named as KiCad shows the board: top (KiCad's smallest y), bottom, left, right.
"""
import datetime, json, math, os, re, shutil, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BS = chr(92)

# ---------------------------------------------------------------- KiCad board file

TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def sexp(text):
    stack = [[]]
    for m in TOK.finditer(text):
        t = m.group(0)
        if t == '(':
            stack.append([])
        elif t == ')':
            x = stack.pop()
            stack[-1].append(x)
        elif t[0] == '"':
            stack[-1].append(t[1:-1].replace(BS + '"', '"').replace(BS + BS, BS))
        else:
            stack[-1].append(t)
    return stack[0][0]


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def kid(node, name):
    k = kids(node, name)
    return k[0] if k else None


def xy(node):
    return float(node[1]), float(node[2])


def board_outline(pcb):
    pts = []
    for item in pcb:
        if not isinstance(item, list) or item[0] not in ('gr_line', 'gr_arc', 'gr_rect', 'gr_circle', 'gr_poly'):
            continue
        layer = kid(item, 'layer')
        if not layer or layer[1] != 'Edge.Cuts':
            continue
        if item[0] == 'gr_circle':
            c, e = xy(kid(item, 'center')), xy(kid(item, 'end'))
            r = math.hypot(e[0] - c[0], e[1] - c[1])
            pts += [(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)]
        elif item[0] == 'gr_poly':
            pts += [xy(p) for p in kids(kid(item, 'pts'), 'xy')]
        else:
            pts += [xy(kid(item, k)) for k in ('start', 'mid', 'end') if kid(item, k)]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


def board_thickness(pcb):
    g = kid(pcb, 'general')
    t = kid(g, 'thickness') if g else None
    return float(t[1]) if t else 1.6


def to_board(at, p):
    r = math.radians(at[2])
    return (at[0] + p[0] * math.cos(r) + p[1] * math.sin(r),
            at[1] - p[0] * math.sin(r) + p[1] * math.cos(r))


def footprints(pcb):
    out = {}
    for fp in kids(pcb, 'footprint'):
        a = kid(fp, 'at')
        at = (float(a[1]), float(a[2]), float(a[3]) if len(a) > 3 else 0.0)
        props = {p[1]: p[2] for p in kids(fp, 'property')}
        crt, pads = [], []
        for g in fp:
            if not isinstance(g, list) or g[0] not in ('fp_line', 'fp_rect', 'fp_circle', 'fp_poly', 'fp_arc'):
                continue
            gl = kid(g, 'layer')
            if not gl or not gl[1].endswith('CrtYd'):
                continue
            if g[0] == 'fp_circle':
                c, e = xy(kid(g, 'center')), xy(kid(g, 'end'))
                r = math.hypot(e[0] - c[0], e[1] - c[1])
                local = [(c[0] + r * math.cos(i * math.pi / 8), c[1] + r * math.sin(i * math.pi / 8)) for i in range(16)]
            elif g[0] == 'fp_poly':
                local = [xy(p) for p in kids(kid(g, 'pts'), 'xy')]
            elif g[0] == 'fp_rect':
                s, e = xy(kid(g, 'start')), xy(kid(g, 'end'))
                local = [s, (e[0], s[1]), e, (s[0], e[1])]
            else:
                local = [xy(kid(g, k)) for k in ('start', 'mid', 'end') if kid(g, k)]
            crt += [to_board(at, p) for p in local]
        for pad in kids(fp, 'pad'):
            pat, size = kid(pad, 'at'), kid(pad, 'size')
            if pat and size:
                c, w, h = (float(pat[1]), float(pat[2])), float(size[1]), float(size[2])
                pads += [to_board(at, (c[0] + dx * w / 2, c[1] + dy * h / 2)) for dx in (-1, 1) for dy in (-1, 1)]
        pts = crt or pads or [at[:2]]
        ref = props.get('Reference', '?')
        out[ref] = {
            'ref': ref, 'value': props.get('Value', ''), 'lib': fp[1] if isinstance(fp[1], str) else '',
            'side': 'bottom' if kid(fp, 'layer')[1].startswith('B.') else 'top', 'at': at,
            'courtyard': (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)),
        }
    return out


# ---------------------------------------------------------------- 3D model (GLB) export

def model_index(dirs):
    idx = {}
    for root in dirs:
        for d, _, files in os.walk(root):
            for f in files:
                if f.lower().endswith(('.stp', '.step', '.wrl')):
                    idx.setdefault(f.lower(), os.path.join(d, f).replace(BS, '/'))
    return idx


def export_glb(board_path, kicad_cli, search_dirs):
    """Copy the board to a temporary folder with every 3D model path that does not resolve
    replaced by the same file name found under search_dirs, then export it as GLB."""
    text = open(board_path, encoding='utf-8').read()
    idx = model_index(search_dirs)
    proj = os.path.dirname(os.path.abspath(board_path))

    def fix(m):
        p = m.group(1).replace(BS + BS, BS)
        if '${' in p:
            return m.group(0)  # a KiCad library path; kicad-cli resolves it
        if os.path.exists(p if os.path.isabs(p) else os.path.join(proj, p)):
            return '(model "%s"' % (p if os.path.isabs(p) else os.path.join(proj, p)).replace(BS, '/')
        name = re.split(r'[\\/]', p)[-1].lower()
        return '(model "%s"' % idx[name] if name in idx else m.group(0)

    tmp = tempfile.mkdtemp(prefix='cover_')
    try:
        base = os.path.splitext(os.path.basename(board_path))[0]
        open(os.path.join(tmp, base + '.kicad_pcb'), 'w', encoding='utf-8').write(re.sub(r'\(model "([^"]*)"', fix, text))
        pro = os.path.join(proj, base + '.kicad_pro')
        if os.path.exists(pro):
            shutil.copy(pro, tmp)
        glb = os.path.join(tmp, base + '.glb')
        r = subprocess.run([kicad_cli, 'pcb', 'export', 'glb', '--user-origin', '0x0mm', '-f', '-o', glb,
                            os.path.join(tmp, base + '.kicad_pcb')], capture_output=True, text=True)
        missing = sorted(set(re.findall(r'File not found: (.*)', r.stdout + r.stderr)))
        if not os.path.exists(glb):
            sys.exit('kicad-cli could not export the 3D model:\n' + r.stdout + r.stderr)
        data = open(glb, 'rb').read()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    clen = struct.unpack('<I', data[12:16])[0]
    return json.loads(data[20:20 + clen]), missing


def quat_mat(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def node_matrix(n):
    if 'matrix' in n:
        m = n['matrix']
        return [[m[0], m[4], m[8], m[12]], [m[1], m[5], m[9], m[13]], [m[2], m[6], m[10], m[14]], [0, 0, 0, 1]]
    t, r, s = n.get('translation', [0, 0, 0]), quat_mat(n.get('rotation', [0, 0, 0, 1])), n.get('scale', [1, 1, 1])
    return [[r[i][0] * s[0], r[i][1] * s[1], r[i][2] * s[2], t[i]] for i in range(3)] + [[0, 0, 0, 1]]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def glb_boxes(gltf, thickness):
    """Each part's box from the GLB: KiCad x0 y0 x1 y1 (mm) and z0 z1 above the board's top face."""
    nodes, meshes, acc = gltf['nodes'], gltf['meshes'], gltf['accessors']
    out = {}

    def walk(i, m, box):
        n = nodes[i]
        m = mul(m, node_matrix(n))
        if 'mesh' in n:
            for prim in meshes[n['mesh']]['primitives']:
                a = acc[prim['attributes']['POSITION']]
                for cx in (a['min'][0], a['max'][0]):
                    for cy in (a['min'][1], a['max'][1]):
                        for cz in (a['min'][2], a['max'][2]):
                            p = [m[k][0] * cx + m[k][1] * cy + m[k][2] * cz + m[k][3] for k in range(3)]
                            for k in range(3):
                                box[k] = (min(box[k][0], p[k]), max(box[k][1], p[k]))
        for c in n.get('children', []):
            walk(c, m, box)

    root = nodes[gltf['scenes'][gltf.get('scene', 0)]['nodes'][0]]
    for c in root.get('children', []):
        name = nodes[c].get('name', '?')
        box = [(math.inf, -math.inf)] * 3
        walk(c, node_matrix(root), box)
        if box[0][0] == math.inf:
            continue
        b = (box[0][0] * 1000, box[2][0] * 1000, box[0][1] * 1000, box[2][1] * 1000,
             box[1][0] * 1000 - thickness, box[1][1] * 1000 - thickness)
        if name in out:
            o = out[name]
            b = (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]), min(o[4], b[4]), max(o[5], b[5]))
        out[name] = b
    return out


# ---------------------------------------------------------------- shapes (plan frame, mm)

def box(x0, y0, z0, x1, y1, z1):
    return {'type': 'box', 'x0': round(min(x0, x1), 3), 'y0': round(min(y0, y1), 3), 'z0': round(min(z0, z1), 3),
            'x1': round(max(x0, x1), 3), 'y1': round(max(y0, y1), 3), 'z1': round(max(z0, z1), 3)}


def rbox(x0, y0, z0, x1, y1, z1, r):
    b = box(x0, y0, z0, x1, y1, z1)
    b.update(type='rbox', r=round(r, 3))
    return b


def cyl(x, y, d, z0, z1):
    return {'type': 'cyl', 'x': round(x, 3), 'y': round(y, 3), 'd': round(d, 3), 'z0': round(z0, 3), 'z1': round(z1, 3)}


def hexagon(x, y, af, z0, z1, angle=0.0):
    return {'type': 'hex', 'x': round(x, 3), 'y': round(y, 3), 'af': round(af, 3), 'z0': round(z0, 3), 'z1': round(z1, 3),
            'angle': angle}


def grille(cx, cy, d, slot, rib, z0, z1, along='x', min_len=4.0):
    """Parallel slots inside a circle of diameter d: every corner of every slot lies within it."""
    out, r, pitch = [], d / 2, slot + rib
    n = int((d - slot) // pitch) + 1
    for k in range(n):
        o = (k - (n - 1) / 2) * pitch
        far = max(abs(o - slot / 2), abs(o + slot / 2))
        if far >= r:
            continue
        half = math.sqrt(r * r - far * far)
        if 2 * half < min_len:
            continue
        if along == 'x':
            out.append(box(cx - half, cy + o - slot / 2, z0, cx + half, cy + o + slot / 2, z1))
        else:
            out.append(box(cx + o - slot / 2, cy - half, z0, cx + o + slot / 2, cy + half, z1))
    return out


def circle_hits_rect(cx, cy, r, rect):
    x0, y0, x1, y1 = rect
    nx, ny = min(max(cx, x0), x1), min(max(cy, y0), y1)
    return math.hypot(cx - nx, cy - ny) < r


def rects_overlap(a, b, gap=0.0):
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def plan_overlap(a, b, gap=0.0):
    """Whether two solids' outlines seen from above come within gap of each other. Each has
    'circle' (x, y, r) or 'rect' (x0, y0, x1, y1)."""
    if 'circle' in a and 'circle' in b:
        (ax, ay, ar), (bx, by, br) = a['circle'], b['circle']
        return math.hypot(ax - bx, ay - by) < ar + br + gap
    if 'circle' in a or 'circle' in b:
        c, r = (a, b) if 'circle' in a else (b, a)
        return circle_hits_rect(c['circle'][0], c['circle'][1], c['circle'][2] + gap, r['rect'])
    return rects_overlap(a['rect'], b['rect'], gap)


def subtract(intervals, a, b):
    out = []
    for s, e in intervals:
        if b <= s or a >= e:
            out.append((s, e))
            continue
        if a > s:
            out.append((s, a))
        if b < e:
            out.append((b, e))
    return out


# ---------------------------------------------------------------- the plan

def make_plan(cfg, cfg_dir):
    board_path = os.path.normpath(os.path.join(cfg_dir, cfg['board']))
    pcb = sexp(open(board_path, encoding='utf-8').read())
    bx0, by0, bx1, by1 = board_outline(pcb)
    t = board_thickness(pcb)
    W, H = bx1 - bx0, by1 - by0
    fps = footprints(pcb)

    def P(kx, ky):  # KiCad point -> plan point
        return kx - bx0, by1 - ky

    def PR(r):  # KiCad rectangle -> plan rectangle
        return r[0] - bx0, by1 - r[3], r[2] - bx0, by1 - r[1]

    report, problems = [], []
    gltf, missing = export_glb(board_path, cfg['kicad_cli'], cfg.get('model_search_dirs', []))
    glb = glb_boxes(gltf, t)
    heights = cfg.get('part_heights', {})
    parts = []
    no_model = []
    for ref, f in sorted(fps.items()):
        if f['side'] != 'top' or f['lib'].startswith('MountingHole') or ref.startswith(('TP', 'G*', 'REF', 'NT')):
            continue
        if f['lib'].startswith(('Jumper:SolderJumper', 'TestPoint', 'Fiducial', 'Symbol')):
            continue
        if ref in glb:
            g = glb[ref]
            rect, top = PR((g[0], g[1], g[2], g[3])), g[5]
            if ref in heights:
                top = heights[ref]
        else:
            rect = PR(f['courtyard'])
            top = heights.get(ref)
            if top is None:
                top = cfg.get('default_height', 3.0)
                no_model.append(ref)
        adj = cfg.get('part_adjust', {}).get(ref, {})
        if adj:  # the real part differs from its 3D model: a new height, or the box grown toward an edge
            top = adj.get('top', top)
            ext = adj.get('extend', {})
            rect = (rect[0] - ext.get('left', 0), rect[1] - ext.get('bottom', 0),
                    rect[2] + ext.get('right', 0), rect[3] + ext.get('top', 0))
        parts.append({'ref': ref, 'value': f['value'], 'rect': [round(v, 3) for v in rect], 'top': round(top, 2),
                      'model': ref in glb})
    part = {p['ref']: p for p in parts}
    if no_model:
        report.append('No 3D model and no height in the settings, taken as %.1f mm: %s' % (
            cfg.get('default_height', 3.0), ', '.join(no_model)))
    if missing:
        report.append('3D models kicad-cli did not find (courtyard and settings used): %s' % ', '.join(
            sorted(set(os.path.basename(m.replace(BS, '/')) for m in missing))))

    sh = cfg['shell']
    w, lid = sh['wall'], sh['lid']
    cs = sh['clearance']  # one number for every side, or each side's own
    if isinstance(cs, dict):
        clr = {k: cs.get(k, cs.get('default', 0.5)) for k in ('left', 'right', 'bottom', 'top')}
    else:
        clr = {k: cs for k in ('left', 'right', 'bottom', 'top')}
    ix0, iy0, ix1, iy1 = -clr['left'], -clr['bottom'], W + clr['right'], H + clr['top']  # the walls' inside faces
    ignore = set(sh.get('ignore_for_height', []))
    tallest = max((p for p in parts if p['ref'] not in ignore), key=lambda p: p['top'])
    z_in = sh.get('inner_height') or math.ceil((tallest['top'] + sh['headroom']) * 2) / 2
    z_bot = -t - sh.get('skirt', 0.0)
    z_top = z_in + lid
    r_out = sh['corner_radius']
    ox0, oy0, ox1, oy1 = ix0 - w, iy0 - w, ix1 + w, iy1 + w
    report.append('Board %.2f x %.2f x %.2f mm; cover outside %.2f x %.2f x %.2f mm (%.2f above the board top)' % (
        W, H, t, ox1 - ox0, oy1 - oy0, z_top - z_bot, z_top))
    if len(set(clr.values())) > 1:
        report.append('Walls clear of the board\'s edges by %s' % ', '.join('%g mm at the %s' % (clr[k], k) for k in clr))
    report.append('Inside height %.1f mm over the board: the tallest part is %s, %.2f mm' % (z_in, tallest['ref'], tallest['top']))

    cover = {'name': 'Cover', 'print': True,
             'start': rbox(ox0, oy0, z_bot, ox1, oy1, z_top, r_out),
             'ops': [{'op': 'cut', 'shape': rbox(ix0, iy0, z_bot - 1, ix1, iy1, z_in, max(r_out - w, 0.5))}]}
    joins, cuts, features = [], [], {'posts': [], 'notches': [], 'vents': [], 'leds': [], 'buttons': []}
    extra = []
    solids = []  # what is under the lid, for the checks: a circle or a rectangle seen from above, from z0 to z1

    def solid(name, group, z0, z1, circle=None, rect=None, loose=False):
        # loose: not part of the cover (the fan under the lid, the display), so it must not meet anything
        s = {'name': name, 'group': group, 'z0': z0, 'z1': z1, 'loose': loose}
        if circle:
            s['circle'] = circle
        else:
            s['rect'] = tuple(rect)
        solids.append(s)

    def wall_cut(side, a0, a1, z0, z1):  # a slot through one wall, from a0 to a1 along it
        if side == 'bottom':
            return box(a0, oy0 - 1, z0, a1, iy0 + 1, z1)
        if side == 'top':
            return box(a0, iy1 - 1, z0, a1, oy1 + 1, z1)
        if side == 'left':
            return box(ox0 - 1, a0, z0, ix0 + 1, a1, z1)
        return box(ix1 - 1, a0, z0, ox1 + 1, a1, z1)

    # posts at the mounting holes: they rest on the board, a screw goes down through each into a standoff
    po = cfg['posts']
    post_keep = []
    for ref in po['holes']:
        x, y = P(*fps[ref]['at'][:2])
        joins.append(cyl(x, y, po['od'], 0.0, z_in + 0.2))
        cuts.append(cyl(x, y, po['hole'], z_bot - 1, z_top + 1))
        cuts.append(cyl(x, y, po['head_bore'], po['floor'], z_top + 1))
        solid('post ' + ref, 'post ' + ref, 0.0, z_in, circle=(x, y, po['od'] / 2))
        post_keep.append((x, y, po['od'] / 2))
        features['posts'].append({'ref': ref, 'x': round(x, 2), 'y': round(y, 2)})

    # openings in the walls for the connectors at the board's edges, open at the bottom of the wall
    def wall_of(rect):
        d = {'left': rect[0], 'right': W - rect[2], 'bottom': rect[1], 'top': H - rect[3]}
        return min(d, key=d.get)

    notches = []
    for e in cfg.get('edge_openings', []):
        rs = [part[r]['rect'] for r in e['refs']]
        rect = (min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs))
        ptop = max(part[r]['top'] for r in e['refs'])
        side = e.get('wall') or wall_of(rect)
        top = e['top'] if 'top' in e else ptop + e.get('above', 1.0)
        m = e.get('margin', 1.0)
        a0, a1 = (rect[0] - m, rect[2] + m) if side in ('top', 'bottom') else (rect[1] - m, rect[3] + m)
        cuts.append(wall_cut(side, a0, a1, z_bot - 1, top))
        notches.append((side, a0, a1, top))
        features['notches'].append({'refs': e['refs'], 'wall': side, 'from': round(a0, 2), 'to': round(a1, 2),
                                    'top': round(top, 2), 'note': e.get('note', '')})
        if top >= z_in - 2:
            problems.append('The opening for %s reaches %.1f mm, within 2 mm of the lid' % ('/'.join(e['refs']), top))

    # parts that reach past the inside of a wall need an opening
    for p in parts:
        r = p['rect']
        out = r[0] < ix0 or r[1] < iy0 or r[2] > ix1 or r[3] > iy1
        if out and not any(p['ref'] in e['refs'] for e in cfg.get('edge_openings', [])):
            problems.append('%s reaches past the inside of the %s wall and has no opening' % (p['ref'], wall_of(r)))

    # the fan, blowing down through a grille in the lid: on top of the lid, its nuts held in bosses
    # under it; or under the lid ("mount": "inside"), its screws through the lid and the fan into nuts
    # under the fan
    fan = cfg.get('fan')
    fan_rect = None
    inside = bool(fan) and fan.get('mount', 'lid') == 'inside'
    if fan:
        fx, fy = P(*fan['center'])
        s, hs = fan['size'], fan['hole_spacing'] / 2
        fan_rect = (fx - s / 2, fy - s / 2, fx + s / 2, fy + s / 2)
        if inside:
            fz0 = z_in - fan['thickness']
            solid('fan', 'fan', fz0, z_in, rect=fan_rect, loose=True)
            for dx in (-hs, hs):
                for dy in (-hs, hs):
                    x, y = fx + dx, fy + dy
                    cuts.append(cyl(x, y, fan['hole'], z_in - 1, z_top + 1))
                    solid('fan\'s nut', 'fan', fz0 - fan.get('screw_below', 3.5), fz0,
                          circle=(x, y, fan['nut_af'] / math.sqrt(3)), loose=True)
        else:
            if fan_rect[0] < ox0 + 1 or fan_rect[2] > ox1 - 1 or fan_rect[1] < oy0 + 1 or fan_rect[3] > oy1 - 1:
                problems.append('The fan does not fit on the lid')
            zb = z_in - fan['boss_h']
            for dx in (-hs, hs):
                for dy in (-hs, hs):
                    x, y = fx + dx, fy + dy
                    joins.append(cyl(x, y, fan['boss_od'], zb, z_in + 0.2))
                    cuts.append(cyl(x, y, fan['hole'], zb - 1, z_top + 1))
                    cuts.append(hexagon(x, y, fan['nut_af'], zb - 1, zb + fan['nut_depth'], 0.0))
                    solid('fan screw boss', 'fan', zb - fan.get('screw_below', 2.0), z_in,
                          circle=(x, y, fan['boss_od'] / 2))
        cuts += grille(fx, fy, fan['grille_d'], fan['slot'], fan['rib'], z_in - 0.01, z_top + 1, fan.get('slots_along', 'x'))
        ch = None if inside else fan.get('cable_hole')
        if ch:
            tx, ty = P(*fps[ch['toward']]['at'][:2])
            dx, dy = tx - fx, ty - fy
            gap = s / 2 + ch.get('gap', 2.0)
            along = ch.get('along', 0.0)  # moves the hole along the fan's side, mm (KiCad x or y, + right or down)
            if abs(dx) >= abs(dy):
                hx, hy, hw, hh = fx + math.copysign(gap + ch['w'] / 2, dx), fy - along, ch['w'], ch['l']
            else:
                hx, hy, hw, hh = fx + along, fy + math.copysign(gap + ch['w'] / 2, dy), ch['l'], ch['w']
            cuts.append(box(hx - hw / 2, hy - hh / 2, z_in - 1, hx + hw / 2, hy + hh / 2, z_top + 1))
            features['fan_cable_hole'] = {'x': round(hx, 2), 'y': round(hy, 2), 'w': hw, 'h': hh}
            for (px, py, pr) in post_keep:
                if circle_hits_rect(px, py, pr + 1, (hx - hw / 2, hy - hh / 2, hx + hw / 2, hy + hh / 2)):
                    problems.append('The fan cable hole is on a post')
        features['fan'] = {'x': round(fx, 2), 'y': round(fy, 2), 'size': s, 'thickness': fan['thickness'],
                           'mount': 'inside' if inside else 'lid'}
        if fan.get('guard') and not inside:
            g = fan['guard']
            gz0 = z_top + fan['thickness']
            body = {'name': 'Fan guard', 'print': True,
                    'start': rbox(fx - s / 2, fy - s / 2, gz0, fx + s / 2, fy + s / 2, gz0 + g['thickness'], g.get('corner_radius', 3.0)),
                    'ops': []}
            for dx in (-hs, hs):
                for dy in (-hs, hs):
                    body['ops'].append({'op': 'cut', 'shape': cyl(fx + dx, fy + dy, fan['hole'], gz0 - 1, gz0 + g['thickness'] + 1)})
            body['ops'] += [{'op': 'cut', 'shape': b} for b in grille(fx, fy, fan['grille_d'] + 1, fan['slot'], fan['rib'],
                                                                     gz0 - 1, gz0 + g['thickness'] + 1, 'y' if fan.get('slots_along', 'x') == 'x' else 'x')]
            extra.append(body)

    # buttons: a sleeve down from the lid over each, and a loose plunger in it
    bt = cfg.get('buttons')
    button_keep = []
    if bt:
        for b in bt['parts']:
            x, y = P(*fps[b['ref']]['at'][:2])
            zs = bt['actuator_top'] + bt['sleeve_gap']
            joins.append(cyl(x, y, bt['sleeve_od'], zs, z_in + 0.2))
            cuts.append(cyl(x, y, bt['bore'], zs - 1, z_top + 1))
            solid('sleeve ' + b['ref'], 'sleeve ' + b['ref'], zs, z_in, circle=(x, y, bt['sleeve_od'] / 2))
            button_keep.append((x, y, bt['sleeve_od'] / 2))
            features['buttons'].append({'ref': b['ref'], 'label': b['label'], 'x': round(x, 2), 'y': round(y, 2)})
            hz = z_top + bt['head_gap']
            extra.append({'name': 'Plunger %s %s' % (b['ref'], b['label']), 'print': True,
                          'start': cyl(x, y, bt['plunger_d'], bt['actuator_top'], hz + 0.2),
                          'ops': [{'op': 'join', 'shape': cyl(x, y, bt['head_d'], hz, hz + bt['head_h'])}]})

    # a display under the lid: its face against the lid's underside, seen through a window; four
    # bosses down from the lid to its board, and screws from behind through its board into them
    dp = cfg.get('display')
    window = None
    display_ref = []
    if dp:
        dcx, dcy = P(*dp['center'])
        rot = int(dp.get('rotation', 0)) % 360
        if rot not in (0, 90, 180, 270):
            sys.exit('display.rotation must be 0, 90, 180 or 270')
        rc, rs = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[rot]

        def D(dx, dy):  # the display's own frame (x right, y up on its face, its board's centre the origin) -> plan
            return dcx + dx * rc - dy * rs, dcy + dx * rs + dy * rc

        def DR(off, size):  # a rectangle on the display, by its centre and size -> plan rectangle
            pts = [D(off[0] + sx * size[0] / 2, off[1] + sy * size[1] / 2) for sx in (-1, 1) for sy in (-1, 1)]
            return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))

        pw, ph, pt = dp['pcb']
        fr, vw, hl, bo = dp['frame'], dp['view'], dp['holes'], dp['boss']
        z_front = z_in - fr['height']  # the display's board, its front face
        z_back = z_front - pt
        pcb_rect = DR((0, 0), (pw, ph))
        frame_rect = DR(fr.get('offset', (0, 0)), fr['size'])
        m = vw.get('margin', 1.0)
        window = DR(vw.get('offset', (0, 0)), (vw['size'][0] + 2 * m, vw['size'][1] + 2 * m))
        cuts.append(box(window[0], window[1], z_in - 1, window[2], window[3], z_top + 1))
        solid('display\'s board', 'display', z_back - dp.get('behind', 0.0), z_front, rect=pcb_rect, loose=True)
        solid('display\'s face', 'display', z_front, z_in, rect=frame_rect, loose=True)
        holes = []
        ho = hl.get('offset', (0, 0))
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = D(ho[0] + sx * hl['spacing'][0] / 2, ho[1] + sy * hl['spacing'][1] / 2)
                joins.append(cyl(x, y, bo['od'], z_front, z_in + 0.2))
                cuts.append(cyl(x, y, bo['pilot'], z_front - 1, z_top - bo.get('skin', 1.0)))
                solid('display\'s boss', 'display boss', z_front, z_in, circle=(x, y, bo['od'] / 2))
                holes.append([round(x, 2), round(y, 2)])
        extras = []
        for e in dp.get('extras', []):
            r = e['rect']
            rr = DR(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), (r[2] - r[0], r[3] - r[1]))
            solid('display\'s ' + e['name'], 'display', z_back - e['depth'], z_back, rect=rr, loose=True)
            extras.append({'name': e['name'], 'rect': [round(v, 2) for v in rr], 'z0': round(z_back - e['depth'], 2)})
            display_ref.append({'name': 'Display ' + e['name'], 'shape': box(rr[0], rr[1], z_back - e['depth'], rr[2], rr[3], z_back)})
        display_ref = [{'name': 'Display board', 'shape': box(*pcb_rect[:2], z_back, *pcb_rect[2:], z_front)},
                       {'name': 'Display face', 'shape': box(*frame_rect[:2], z_front, *frame_rect[2:], z_in)}] + display_ref
        for s2 in solids:
            if s2['group'].startswith(('post', 'sleeve')) and plan_overlap(s2, {'rect': window}, 1.0):
                problems.append('The display\'s window is on the %s' % s2['name'])
        if fan_rect and rects_overlap(window, fan_rect, 1.0):
            problems.append('The display\'s window is on the fan')
        features['display'] = {'name': dp.get('name', 'display'), 'x': round(dcx, 2), 'y': round(dcy, 2), 'rotation': rot,
                               'pcb': [round(v, 2) for v in pcb_rect], 'face': [round(v, 2) for v in frame_rect],
                               'window': [round(v, 2) for v in window], 'holes': holes, 'extras': extras,
                               'board_front': round(z_front, 2), 'board_back': round(z_back, 2)}
        report.append('Display: %s. Its face is against the lid\'s underside, behind a %.1f x %.1f mm window; its board, '
                      '%.1f mm under the lid, is held by four screws from behind into bosses (%.1f mm pilot holes, '
                      '%.1f mm deep from the board)' % (
                          dp.get('name', 'display'), window[2] - window[0], window[3] - window[1], fr['height'],
                          bo['pilot'], z_top - bo.get('skin', 1.0) - z_front))
    if inside:
        report.append('Fan under the lid, %.1f to %.1f mm over the board; its nuts reach down to %.1f mm' % (
            z_in - fan['thickness'], z_in, z_in - fan['thickness'] - fan.get('screw_below', 3.5)))

    # windows over the LEDs; or, with "pipes", light pipes: a sleeve down from the lid to just over each
    # LED, holding a clear rod that carries its light up through the lid
    lw = cfg.get('led_windows')
    if lw:
        pp = lw.get('pipes')
        leds = [r for r, f in sorted(fps.items()) if f['side'] == 'top' and f['lib'].startswith(lw.get('library', 'LED_SMD:'))]
        groups = []  # with pipes, LEDs closer than "merge" (an antiparallel pair) share one pipe, between them
        for ref in leds:
            if ref in lw.get('skip', []):
                continue
            x, y = P(*fps[ref]['at'][:2])
            near = [g for g in groups if pp and any(math.hypot(x - gx, y - gy) < pp.get('merge', 0.0) for gx, gy in g['at'])]
            if near:
                near[0]['refs'].append(ref)
                near[0]['at'].append((x, y))
            else:
                groups.append({'refs': [ref], 'at': [(x, y)]})
        rad = pp['bore'] / 2 + pp['wall'] if pp else lw['d'] / 2
        rods = []
        for g in groups:
            ref = '/'.join(g['refs'])
            x, y = sum(a[0] for a in g['at']) / len(g['at']), sum(a[1] for a in g['at']) / len(g['at'])
            why = None
            seen = {'circle': (x, y, rad + 1)}
            covered = [s2 for s2 in solids if s2['group'] in ('fan', 'display', 'display boss') and plan_overlap(s2, seen)]
            if fan_rect and circle_hits_rect(x, y, rad + 1, fan_rect):
                why = 'under the fan'
            elif covered:
                why = 'under the ' + ('fan' if covered[0]['group'] == 'fan' else 'display')
            elif any(math.hypot(x - px, y - py) < pr + rad + 1 for px, py, pr in post_keep + button_keep):
                why = 'on a post or sleeve'
            if why:
                report.append('No %s over %s: %s' % ('light pipe' if pp else 'window', ref, why))
                continue
            led = {'ref': ref, 'value': fps[g['refs'][0]]['value'], 'x': round(x, 2), 'y': round(y, 2)}
            if not pp:
                cuts.append(cyl(x, y, lw['d'], z_in - 1, z_top + 1))
            else:
                led_top = max(part[r]['top'] for r in g['refs'])
                od = 2 * rad
                zs = led_top + pp.get('gap', 1.0)  # the sleeve's foot: over the LED, and clear of any part under its rim
                for p in parts:
                    if p['ref'] not in g['refs'] and circle_hits_rect(x, y, rad, p['rect']):
                        zs = max(zs, p['top'] + cfg.get('min_gap', 0.5))
                joins.append(cyl(x, y, od, zs, z_in + 0.2))
                cuts.append(cyl(x, y, pp['bore'], zs - 1, z_top + 1))
                solid('light pipe ' + ref, 'pipe ' + ref, zs, z_in, circle=(x, y, rad))
                rod = z_top + pp.get('proud', 0.0) - led_top - pp.get('rod_gap', 0.5)
                led.update({'sleeve_from': round(zs, 2), 'rod': round(rod, 1)})
                rods.append('%s %.1f' % (ref, rod))
            features['leds'].append(led)
        if rods:
            report.append('Light pipes: a %.1f mm bore in a %.1f mm sleeve, from the lid down to %.1f mm over each LED (higher '
                          'where a part under its rim is taller). The rods, %s and %.1f mm over their LEDs: %s mm' % (
                              pp['bore'], 2 * rad, pp.get('gap', 1.0),
                              'flush with the lid' if not pp.get('proud') else '%.1f mm proud of the lid' % pp['proud'],
                              pp.get('rod_gap', 0.5), ', '.join(rods)))

    # extra openings in the lid (a cable straight up from a header, say)
    for o in cfg.get('lid_openings', []):
        x, y = P(*fps[o['over']]['at'][:2]) if 'over' in o else P(*o['at'])
        x += o.get('dx', 0.0)
        y -= o.get('dy', 0.0)
        cuts.append(box(x - o['w'] / 2, y - o['l'] / 2, z_in - 1, x + o['w'] / 2, y + o['l'] / 2, z_top + 1))
        features.setdefault('lid_openings', []).append({'note': o.get('note', ''), 'x': round(x, 2), 'y': round(y, 2),
                                                        'w': o['w'], 'l': o['l']})

    # vents: vertical slots along each wall, clear of the corners, posts and openings
    v = cfg.get('vents')
    if v:
        z0, z1 = v['z0'], z_in - v['top_margin']
        for side in v['walls']:
            along_x = side in ('top', 'bottom')
            lo, hi = (ix0, ix1) if along_x else (iy0, iy1)
            free = [(lo + v['end_margin'], hi - v['end_margin'])]
            for (s2, a0, a1, top) in notches:
                if s2 == side:
                    free = subtract(free, a0 - v['keepout'], a1 + v['keepout'])
            for (px, py, pr) in post_keep:
                near = {'left': px, 'right': W - px, 'bottom': py, 'top': H - py}[side]
                if near < pr + clr[side] + v['keepout']:
                    a = px if along_x else py
                    free = subtract(free, a - pr - v['keepout'], a + pr + v['keepout'])
            for s2, e in free:
                n = int((e - s2 - v['slot']) // v['pitch']) + 1
                if e - s2 < v['slot'] or n < 1:
                    continue
                start = (s2 + e) / 2 - (n - 1) * v['pitch'] / 2
                for k in range(n):
                    a = start + k * v['pitch']
                    cuts.append(wall_cut(side, a - v['slot'] / 2, a + v['slot'] / 2, z0, z1))
                    features['vents'].append({'wall': side, 'at': round(a, 2)})
        area = len(features['vents']) * v['slot'] * (z1 - z0)
        report.append('%d vents, %.0f mm2 open in the walls' % (len(features['vents']), area))

    # what is under the lid must clear every part, the walls and everything else under the lid
    worst, worst_at = math.inf, ''
    for s2 in solids:
        for p in parts:
            if plan_overlap(s2, {'rect': p['rect']}):
                gap = s2['z0'] - p['top']
                if gap < worst:
                    worst, worst_at = gap, '%s over %s' % (s2['name'], p['ref'])
                if gap < cfg.get('min_gap', 0.5):
                    problems.append('The %s (down to %.1f mm) is over %s (%.1f mm tall)' % (s2['name'], s2['z0'], p['ref'], p['top']))
        if 'rect' in s2:
            r = s2['rect']
            for side, near in (('left', r[0] - ix0), ('right', ix1 - r[2]), ('bottom', r[1] - iy0), ('top', iy1 - r[3])):
                if near < 0.5:
                    problems.append('The %s is %.1f mm from the inside of the %s wall' % (s2['name'], near, side))
    for i, a in enumerate(solids):
        for b in solids[i + 1:]:
            if a['group'] == b['group'] or not (a['loose'] or b['loose']) or min(a['z1'], b['z1']) <= max(a['z0'], b['z0']):
                continue  # the cover's own posts, sleeves and bosses may merge
            gap = 0.0 if {a['group'], b['group']} == {'display', 'display boss'} else 0.5
            if plan_overlap(a, b, gap):
                problems.append('The %s and the %s are within %.1f mm of each other' % (a['name'], b['name'], gap))
    report.append('Least gap between a part and what is over it under the lid: %.1f mm (%s)' % (worst, worst_at))
    report.append('Least gap between a part and the lid: %.1f mm (%s)' % (z_in - tallest['top'], tallest['ref']))

    cover['ops'] += [{'op': 'join', 'shape': s} for s in joins] + [{'op': 'cut', 'shape': s} for s in cuts]
    reference = [{'name': 'PCB', 'shape': box(0, 0, -t, W, H, 0)}]
    for p in parts:
        if p['top'] >= cfg.get('reference_min_height', 2.0):
            r = p['rect']
            reference.append({'name': p['ref'], 'shape': box(r[0], r[1], 0, r[2], r[3], p['top'])})
    for ref, f in sorted(fps.items()):
        if f['side'] == 'bottom' and ref in glb:
            g = glb[ref]
            r = PR((g[0], g[1], g[2], g[3]))
            reference.append({'name': ref, 'shape': box(r[0], r[1], g[4], r[2], r[3], min(g[5], 0) if g[5] > 0 and g[4] < -t else g[5])})
    if fan:
        fx, fy = features['fan']['x'], features['fan']['y']
        s = fan['size']
        fz = z_in - fan['thickness'] if inside else z_top
        reference.append({'name': 'Fan %gx%gx%g' % (s, s, fan['thickness']),
                          'shape': box(fx - s / 2, fy - s / 2, fz, fx + s / 2, fy + s / 2, fz + fan['thickness'])})
    reference += display_ref

    plan = {
        'name': cfg['name'], 'title': cfg.get('title', cfg['name']),
        'made': datetime.date.today().isoformat(), 'board': os.path.basename(board_path),
        'units': 'mm',
        'frame': 'x right and y up as the board is seen from above, z up; origin at the board\'s left and bottom edges '
                 '(KiCad view) on its top face',
        'board_size': [round(W, 3), round(H, 3), t], 'kicad_origin': [bx0, by1],
        'heights': {'board_bottom': round(z_bot, 3), 'lid_inside': z_in, 'top': z_top},
        'bodies': [cover] + extra, 'reference': reference, 'features': features,
        'report': report, 'problems': problems,
    }
    return plan, parts


# ---------------------------------------------------------------- the check drawing

def svg(plan, parts, cfg):
    W, H, t = plan['board_size']
    hz = plan['heights']
    cover = plan['bodies'][0]
    o = cover['start']
    S = 5.0
    M = 30
    vw = (o['x1'] - o['x0']) * S + 2 * M
    T = M + 26  # room for the title and for parts that reach past the walls
    top_h = (o['y1'] - o['y0']) * S + M + T
    el_S = 4.0
    el_h = (hz['top'] - hz['board_bottom']) * el_S + 40
    walls = ['top', 'right', 'bottom', 'left']
    total_h = top_h + len(walls) * (el_h + 10) + 60
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Arial" font-size="9">'
           % (vw, total_h, vw, total_h), '<rect width="100%" height="100%" fill="white"/>']

    def X(x):
        return M + (x - o['x0']) * S

    def Y(y):
        return T + (o['y1'] - y) * S

    def rect(x0, y0, x1, y1, **kw):
        a = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
        return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (X(x0), Y(y1), (x1 - x0) * S, (y1 - y0) * S, a)

    out.append('<text x="%d" y="18" font-size="13" font-weight="bold">%s: seen from above through the lid, board %g x %g mm, '
               'inside %.1f mm high</text>' % (M, plan['title'], W, H, hz['lid_inside']))
    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="#eef3fb" stroke="#333"/>' % (
        X(o['x0']), Y(o['y1']), (o['x1'] - o['x0']) * S, (o['y1'] - o['y0']) * S, o['r'] * S))
    inner = cover['ops'][0]['shape']
    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="white" stroke="#666" stroke-dasharray="4 2"/>' % (
        X(inner['x0']), Y(inner['y1']), (inner['x1'] - inner['x0']) * S, (inner['y1'] - inner['y0']) * S, inner['r'] * S))
    out.append(rect(0, 0, W, H, fill='#d9efd9', stroke='#2a7a2a'))
    maxh = max(p['top'] for p in parts)
    for p in sorted(parts, key=lambda p: p['top']):
        r = p['rect']
        g = int(225 - 170 * min(p['top'], maxh) / maxh)
        out.append(rect(r[0], r[1], r[2], r[3], fill='rgb(%d,%d,%d)' % (g, g, g), stroke='#555', stroke_width='0.4'))
        if p['top'] >= 5:
            out.append('<text x="%.1f" y="%.1f" fill="%s">%s %.1f</text>' % (
                X(r[0]) + 1, Y(r[3]) + 9, '#fff' if g < 140 else '#000', p['ref'], p['top']))
    f = plan['features']
    for sh in [op['shape'] for op in cover['ops'][1:] if op['op'] == 'cut']:
        if sh['type'] == 'box' and sh['z1'] > hz['top']:  # through the lid
            out.append(rect(sh['x0'], sh['y0'], sh['x1'], sh['y1'], fill='#6aa0e0', fill_opacity='0.8', stroke='none'))
    if 'fan' in f:
        fa = f['fan']
        s = fa['size']
        out.append(rect(fa['x'] - s / 2, fa['y'] - s / 2, fa['x'] + s / 2, fa['y'] + s / 2, fill='none', stroke='#1f5fbf',
                        stroke_dasharray='5 3', stroke_width='1.5'))
        out.append('<text x="%.1f" y="%.1f" fill="#1f5fbf">fan %gx%gx%g %s the lid</text>' % (
            X(fa['x'] - s / 2), Y(fa['y'] + s / 2) - 3, s, s, fa['thickness'],
            'under' if fa.get('mount') == 'inside' else 'on'))
    if 'display' in f:
        d = f['display']
        for r, dash, wid in [(d['pcb'], '5 3', '1.5'), (d['face'], 'none', '0.8')] + [(e['rect'], '2 2', '1') for e in d['extras']]:
            out.append(rect(r[0], r[1], r[2], r[3], fill='none', stroke='#8a2be2', stroke_dasharray=dash, stroke_width=wid))
        for e in d['extras']:
            r = e['rect']
            out.append('<text x="%.1f" y="%.1f" fill="#8a2be2" font-size="7">%s</text>' % (X(r[0]) + 2, Y(r[1]) - 3, e['name']))
        r = d['pcb']
        out.append('<text x="%.1f" y="%.1f" fill="#8a2be2" font-weight="bold" text-anchor="middle">%s, under the lid</text>' % (
            (X(r[0]) + X(r[2])) / 2, Y(r[1]) - 5, d['name']))
    for op in cover['ops'][1:]:
        sh = op['shape']
        if op['op'] == 'join' and sh['type'] == 'cyl':
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f4c27a" fill-opacity="0.7" stroke="#a0601a"/>' % (
                X(sh['x']), Y(sh['y']), sh['d'] / 2 * S))
        if op['op'] == 'cut' and sh['type'] in ('cyl', 'hex') and sh['z1'] > hz['top']:
            d = sh.get('d', sh.get('af', 0))
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#6aa0e0" stroke="#1f5fbf" stroke-width="0.5"/>' % (
                X(sh['x']), Y(sh['y']), d / 2 * S))
    for b in f['buttons']:
        right = b['x'] > W * 0.75
        out.append('<text x="%.1f" y="%.1f" fill="#7a2a9a" font-weight="bold" text-anchor="%s">%s %s</text>' % (
            X(b['x']) + (-22 if right else 22), Y(b['y']) + 3, 'end' if right else 'start', b['ref'], b['label']))
    for l in f['leds']:
        out.append('<text x="%.1f" y="%.1f" fill="#9a7a00">%s</text>' % (X(l['x']) + 9, Y(l['y']) + 3, l['ref']))
    for n in f['notches']:
        side, a0, a1 = n['wall'], n['from'], n['to']
        if side in ('top', 'bottom'):
            y0, y1 = (o['y0'], inner['y0']) if side == 'bottom' else (inner['y1'], o['y1'])
            out.append(rect(a0, y0, a1, y1, fill='#e04040'))
        else:
            x0, x1 = (o['x0'], inner['x0']) if side == 'left' else (inner['x1'], o['x1'])
            out.append(rect(x0, a0, x1, a1, fill='#e04040'))
    for vnt in f['vents']:
        side, a = vnt['wall'], vnt['at']
        if side in ('top', 'bottom'):
            y0, y1 = (o['y0'], inner['y0']) if side == 'bottom' else (inner['y1'], o['y1'])
            out.append(rect(a - 1, y0, a + 1, y1, fill='#40a040'))
        else:
            x0, x1 = (o['x0'], inner['x0']) if side == 'left' else (inner['x1'], o['x1'])
            out.append(rect(x0, a - 1, x1, a + 1, fill='#40a040'))
    yy = top_h
    legend = ['Legend: grey parts (darker = taller, mm), orange posts, sleeves and bosses under the lid, blue holes and slots '
              'through the lid, red wall openings, green wall vents.']
    if 'display' in f:
        legend.append('Purple: the display, its board dashed, its face solid, what is behind it dotted.')
        yy += 13
    for k, line in enumerate(legend):
        out.append('<text x="%d" y="%.0f" font-size="10">%s</text>' % (M, yy - 8 - 13 * (len(legend) - 1 - k), line))

    # the walls, each seen from outside
    for side in walls:
        yy += 10
        along_x = side in ('top', 'bottom')
        lo, hi = (o['x0'], o['x1']) if along_x else (o['y0'], o['y1'])
        flip = side in ('top', 'left')  # seen from outside: the top wall runs right to left, the left wall top to bottom

        def A(a):
            return M + ((hi - a) if flip else (a - lo)) * el_S

        def Z(z):
            return yy + 20 + (hz['top'] - z) * el_S

        out.append('<text x="%d" y="%.0f" font-size="11" font-weight="bold">%s wall, seen from outside</text>' % (M, yy + 12, side.capitalize()))
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#eef3fb" stroke="#333"/>' % (
            M, Z(hz['top']), (hi - lo) * el_S, (hz['top'] - hz['board_bottom']) * el_S))
        bl = (0, W) if along_x else (0, H)
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#d9efd9" stroke="#2a7a2a" stroke-width="0.5"/>' % (
            min(A(bl[0]), A(bl[1])), Z(0), abs(A(bl[1]) - A(bl[0])), t * el_S))
        for p in parts:
            r = p['rect']
            d = {'left': r[0], 'right': W - r[2], 'bottom': r[1], 'top': H - r[3]}[side]
            if d > cfg.get('elevation_depth', 12.0):
                continue
            a0, a1 = (r[0], r[2]) if along_x else (r[1], r[3])
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#999" fill-opacity="0.6" stroke="#444" stroke-width="0.4"/>' % (
                min(A(a0), A(a1)), Z(p['top']), abs(A(a1) - A(a0)), p['top'] * el_S))
            if p['top'] >= 4:
                out.append('<text x="%.1f" y="%.1f" font-size="8">%s</text>' % (min(A(a0), A(a1)) + 1, Z(p['top']) - 2, p['ref']))
        for op in cover['ops'][1:]:
            sh = op['shape']
            if op['op'] != 'cut' or sh['type'] != 'box' or sh['z1'] > hz['top']:
                continue
            spans_wall = {'bottom': sh['y0'] < o['y0'] + 0.1, 'top': sh['y1'] > o['y1'] - 0.1,
                          'left': sh['x0'] < o['x0'] + 0.1, 'right': sh['x1'] > o['x1'] - 0.1}[side]
            if not spans_wall:
                continue
            a0, a1 = (sh['x0'], sh['x1']) if along_x else (sh['y0'], sh['y1'])
            z0 = max(sh['z0'], hz['board_bottom'])
            col = '#e04040' if sh['z0'] < hz['board_bottom'] else '#40a040'
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.55" stroke="%s" stroke-width="0.5"/>' % (
                min(A(a0), A(a1)), Z(sh['z1']), abs(A(a1) - A(a0)), (sh['z1'] - z0) * el_S, col, col))
        yy += el_h
    yy += 10
    lines = []
    for line in plan['report'] + ['PROBLEM: ' + p for p in plan['problems']]:
        while len(line) > 140:
            cut = line.rfind(' ', 0, 140)
            lines.append(line[:cut])
            line = '    ' + line[cut + 1:]
        lines.append(line)
    for line in lines:
        out.append('<text x="%d" y="%.0f" font-size="10">%s</text>' % (M, yy, line.replace('&', '&amp;').replace('<', '&lt;')))
        yy += 13
    out.append('</svg>')
    return '\n'.join(out).replace('viewBox="0 0 %d %d"' % (vw, total_h), 'viewBox="0 0 %d %d"' % (vw, yy + 10)).replace(
        'height="%d" viewBox' % total_h, 'height="%d" viewBox' % (yy + 10))


def main():
    cfg_path = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'cover_settings.json'))
    cfg_dir = os.path.dirname(cfg_path)
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    plan, parts = make_plan(cfg, cfg_dir)
    out_dir = os.path.join(cfg_dir, cfg['name'])
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'cover_plan.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(plan, fh, indent=1)
        fh.write('\n')
    check = cfg.get('check_svg', 'cover_check.svg')
    with open(os.path.join(cfg_dir, check), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(svg(plan, parts, cfg) + '\n')
    for line in plan['report']:
        print(line)
    for p in plan['problems']:
        print('PROBLEM:', p)
    n = sum(len(b['ops']) + 1 for b in plan['bodies'])
    print('Wrote %s (%d bodies, %d shapes) and %s' % (os.path.relpath(os.path.join(out_dir, 'cover_plan.json'), cfg_dir),
                                                      len(plan['bodies']), n, check))
    return 1 if plan['problems'] else 0


if __name__ == '__main__':
    sys.exit(main())
