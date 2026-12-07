#!/usr/bin/env python3
"""Make the plan of a case for a layout's fascia, a display in front and the board behind it, for
the Fusion 360 script beside it.

    py make_case.py [case_settings_7in.json]

The board hangs behind the display with its parts toward the display's back: the display laid face
down beside the board, J311 to its connector, and folded over onto the board. The flat cable then
makes one U and still joins pin 1 to pin 1. With the board's parts toward the back it would join
pin 1 to pin 40 (2026-12-06).

Reads the settings (case_settings_7in.json next to this file by default) and the board they name;
kicad-cli exports the board's 3D model for each part's height, with make_cover.py's code. Writes,
next to the settings:
  <name>/case_plan.json   every solid and cut, in mm, for <name>/<name>.py in Fusion 360
  <check_svg>             the case from the front, the back and the side, and its four walls
and prints what it checked. It stops if anything would hit a part or something else.

Two printed parts, which meet at the joint, a plane just over the board's tallest parts (2026-12-06):
  Front  the bezel, which sits on the fascia's face, with the display's window, and a collar of
         walls back to the joint, through the fascia's cutout. Its top wall follows the display.
         The display screws to it from behind.
  Back   the back panel and the walls round the board, up to the joint. The board hangs from the
         panel on four posts, and the fan sits on it beside the board. Its top wall is at the
         board's top edge, so the plugs there stand out of it: the display reaches past that edge,
         and the plugs go out under the display, between the two parts. Four screws from behind,
         in counterbores in the Back's corner columns, go into the Front's columns. A lip on the
         Back's walls fits inside the Front's.

A Front for a bigger display on the same Back (2026-12-06): settings with "back_from" naming another
case's settings take that case's Back as it is, and its board, parts, shell, columns, posts, fan,
openings and vents; they give only the display, the cable, the bezel and the display's bosses, and
"bracket" and "catches". The display then covers the Back, so it sits over the Back's lip and corner
columns, and the columns under it take no screw. Instead:
  Bracket  a plate beside the Back, between the Front's walls and the Back's, screwed with the
           display to the Front through the display's holes on that side, on spacers
  Catches  turn buttons on two posts of the Bracket, over the edge of the Back's panel
The Front's walls meet the Back's only where they are in line (the right wall, over the cable's
bend); elsewhere the Front is open at the back, as it is over the plugs in the 7-inch case.

A case for a table (2026-12-07): settings with "settings_from" take every setting they do not give
from another file (the fascia case's). Three of their own make it a tabletop case:
  bezel.flush  no wings: the front plate is the walls' outline
  fan.wall     "left": the fan stands in the left wall on the panel, beside the display's edge. Over
               it the Back's wall rises to the front plate through a gap in the Front's, so the
               fan, its grille and its screws are all in the Back; the Back is as deep as the fan
               needs
  stands       two printed wedges under the ends of the bottom wall: the case rests on their
               ledges and leans back on their back supports, a peg of each in a corner column's
               counterbore. Their outline is a convex polygon in y and z (a "prism" shape), and
               the table is under them in the plan's frame
The Fusion script for it has the two shapes this needs: "cylx" (a cylinder along x) and "prism".

The plan's frame is the board's, as in make_cover.py: x to the right and y up as the board's parts
side is seen (KiCad's view), z toward the parts, origin at the board's left and bottom edges on that
side. The parts face the display, so z points out of the display's face: x and y are the case as
seen from the front.
"""
import copy, datetime, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_cover as mc  # noqa: E402
from make_cover import box, rbox, cyl, hexagon, grille, circle_hits_rect, rects_overlap, plan_overlap, subtract  # noqa: E402,F401


def cone(x, y, d0, d1, z0, z1):
    return {'type': 'cone', 'x': round(x, 3), 'y': round(y, 3), 'd0': round(d0, 3), 'd1': round(d1, 3),
            'z0': round(z0, 3), 'z1': round(z1, 3)}


def frustum(x0, y0, x1, y1, z0, z1, grow):
    """A rectangle at z0 that has grown by grow on every side at z1: a window's chamfer."""
    return {'type': 'frustum', 'x0': round(x0, 3), 'y0': round(y0, 3), 'x1': round(x1, 3), 'y1': round(y1, 3),
            'z0': round(z0, 3), 'z1': round(z1, 3), 'grow': round(grow, 3)}


def cylx(y, z, d, x0, x1):
    """A cylinder along x: a hole through a side wall."""
    return {'type': 'cylx', 'y': round(y, 3), 'z': round(z, 3), 'd': round(d, 3), 'x0': round(min(x0, x1), 3),
            'x1': round(max(x0, x1), 3)}


def prism(x0, x1, pts):
    """A convex polygon in y and z, from x0 to x1: a stand's side outline."""
    return {'type': 'prism', 'x0': round(min(x0, x1), 3), 'x1': round(max(x0, x1), 3),
            'pts': [[round(a, 3), round(b, 3)] for a, b in pts]}


def wall_grille(cy, cz, d, slot, rib, x0, x1, min_len=4.0):
    """Slots through a side wall, inside a circle of diameter d: upright (along z), so each one's top is a short
    bridge when the part is printed with its panel down."""
    out, r, pitch = [], d / 2, slot + rib
    n = int((d - slot) // pitch) + 1
    for k in range(n):
        o = (k - (n - 1) / 2) * pitch
        far = max(abs(o - slot / 2), abs(o + slot / 2))
        if far >= r:
            continue
        half = math.sqrt(r * r - far * far)
        if 2 * half >= min_len:
            out.append(box(x0, cy + o - slot / 2, cz - half, x1, cy + o + slot / 2, cz + half))
    return out


def clip(poly, planes):
    """A convex polygon cut down to where n . p >= c for every (n, c) in planes."""
    for (ny, nz), cval in planes:
        out = []
        for k in range(len(poly)):
            a, b = poly[k], poly[(k + 1) % len(poly)]
            da, db = ny * a[0] + nz * a[1] - cval, ny * b[0] + nz * b[1] - cval
            if da >= 0:
                out.append(a)
            if (da >= 0) != (db >= 0):
                t = da / (da - db)
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        poly = out
        if len(poly) < 3:
            return []
    return poly


def convex(pts):
    """Whether a polygon's corners all turn the same way."""
    turns = []
    for k in range(len(pts)):
        (a0, b0), (a1, b1), (a2, b2) = pts[k], pts[(k + 1) % len(pts)], pts[(k + 2) % len(pts)]
        turns.append((a1 - a0) * (b2 - b1) - (b1 - b0) * (a2 - a1))
    return all(t < 0 for t in turns) or all(t > 0 for t in turns)


def pad_centres(pcb, ref):
    for fp in mc.kids(pcb, 'footprint'):
        props = {p[1]: p[2] for p in mc.kids(fp, 'property')}
        if props.get('Reference') != ref:
            continue
        a = mc.kid(fp, 'at')
        at = (float(a[1]), float(a[2]), float(a[3]) if len(a) > 3 else 0.0)
        return {p[1]: mc.to_board(at, mc.xy(mc.kid(p, 'at'))) for p in mc.kids(fp, 'pad')}
    return {}


FRONT_KEYS = ('name', 'title', 'check_svg', 'display', 'ffc', 'bezel', 'display_bosses')  # what a Front's own settings give
_GLB = {}  # kicad-cli's export, once per board


def merged_settings(cfg, cfg_dir):
    """A Front for another case's Back: that case's settings for all but the Front's own. Returns the
    settings, and the other case's settings and folder (None without back_from).

    "settings_from" names another case's settings, which give every key this file does not (the
    tabletop case takes the fascia case's that way)."""
    if cfg.get('settings_from'):
        spath = os.path.normpath(os.path.join(cfg_dir, cfg['settings_from']))
        merged = dict(json.load(open(spath, encoding='utf-8')))
        merged.update(cfg)
        del merged['settings_from']
        cfg = merged
    if not cfg.get('back_from'):
        return cfg, None
    bpath = os.path.normpath(os.path.join(cfg_dir, cfg['back_from']))
    bcfg = json.load(open(bpath, encoding='utf-8'))
    merged = {k: v for k, v in bcfg.items() if k not in FRONT_KEYS}
    merged.update(cfg)
    return merged, (bcfg, os.path.dirname(bpath))


def make_plan(cfg, cfg_dir):
    base = None
    cfg, other = merged_settings(cfg, cfg_dir)
    if other:  # that case's plan first: its Back is this one's
        base, _, _ = make_plan(*other)
    board_path = os.path.normpath(os.path.join(cfg_dir, cfg['board']))
    pcb = mc.sexp(open(board_path, encoding='utf-8').read())
    bx0, by0, bx1, by1 = mc.board_outline(pcb)
    t = mc.board_thickness(pcb)
    W, H = bx1 - bx0, by1 - by0
    fps = mc.footprints(pcb)
    gap = cfg.get('min_gap', 0.5)

    def P(kx, ky):  # KiCad point -> plan point
        return kx - bx0, by1 - ky

    def PR(r):  # KiCad rectangle -> plan rectangle
        return r[0] - bx0, by1 - r[3], r[2] - bx0, by1 - r[1]

    report, problems = [], []
    if base:
        problems += ['%s\'s Back: %s' % (base['name'], p) for p in base['problems']]
    if board_path not in _GLB:
        _GLB[board_path] = mc.export_glb(board_path, cfg['kicad_cli'], cfg.get('model_search_dirs', []))
    gltf, missing = _GLB[board_path]
    glb = mc.glb_boxes(gltf, t)
    heights = cfg.get('part_heights', {})

    # every part on the parts side, with its height; and whatever reaches under the board (leads, the Pico)
    parts, below, no_model = [], [], []
    for ref, f in sorted(fps.items()):
        g = glb.get(ref)
        if g and g[4] < -t - 0.05:
            below.append({'ref': ref, 'rect': [round(v, 3) for v in PR(g[:4])], 'z0': round(g[4], 2), 'side': f['side']})
        if f['lib'].startswith('MountingHole') or ref.startswith(('TP', 'G*', 'REF', 'NT')):
            continue
        if f['lib'].startswith(('Jumper:SolderJumper', 'TestPoint', 'Fiducial', 'Symbol')):
            continue
        if f['side'] != 'top':
            if g and g[5] > 0.05:  # a part underneath whose leads come up through the board
                parts.append({'ref': ref, 'value': f['value'], 'rect': [round(v, 3) for v in PR(g[:4])], 'top': round(g[5], 2),
                              'model': True, 'side': 'bottom'})
            continue
        if g:
            rect, top = PR(g[:4]), heights.get(ref, g[5])
        else:
            rect = PR(f['courtyard'])
            top = heights.get(ref)
            if top is None:
                top = cfg.get('default_height', 3.0)
                no_model.append(ref)
        adj = cfg.get('part_adjust', {}).get(ref, {})
        if adj:
            top = adj.get('top', top)
            ext = adj.get('extend', {})
            rect = (rect[0] - ext.get('left', 0), rect[1] - ext.get('bottom', 0),
                    rect[2] + ext.get('right', 0), rect[3] + ext.get('top', 0))
        parts.append({'ref': ref, 'value': f['value'], 'rect': [round(v, 3) for v in rect], 'top': round(top, 2),
                      'model': bool(g), 'side': 'top'})
    part = {p['ref']: p for p in parts}
    anyrect = dict((b['ref'], b['rect']) for b in below)
    anyrect.update((p['ref'], p['rect']) for p in parts)
    if no_model:
        report.append('No 3D model and no height in the settings, taken as %.1f mm: %s' % (
            cfg.get('default_height', 3.0), ', '.join(no_model)))
    if missing:
        report.append('3D models kicad-cli did not find (courtyard and settings used): %s' % ', '.join(
            sorted(set(os.path.basename(m.replace(mc.BS, '/')) for m in missing))))

    # ------------------------------------------------ the flat cable: where J311 is, and the display in line with it
    dp, fc = cfg['display'], cfg['ffc']
    con = dp['con1']
    pw, ph, pt = dp['pcb']
    pads = pad_centres(pcb, 'J311')
    nums = sorted(int(k) for k in pads if k.isdigit())
    p1, pn = P(*pads[str(nums[0])]), P(*pads[str(nums[-1])])
    yc = (p1[1] + pn[1]) / 2
    jr = part['J311']['rect']
    mJ = jr[2]  # J311's mouth, toward the board's right edge
    if not (p1[0] < mJ - 1 and pn[0] < mJ - 1):
        problems.append('J311\'s contacts are not on its left: its mouth is not toward the board\'s right edge')
    if p1[1] < pn[1]:
        problems.append('J311\'s pin 1 is at the bottom and CON1\'s at the top: the cable would join pin 1 to pin 40')
    zJ = part['J311']['top'] / 2  # the cable's plane in J311
    ins, stiff = fc['insert'], fc['stiffener']
    exp = stiff - ins  # the stiffened end that stands out of each connector
    Lmin, Lmax = fc['length'] - fc['tolerance'], fc['length'] + fc['tolerance']
    yd0 = yc - con['cable_center_from_bottom']

    def tallest_under(rect):
        under = [p for p in parts if rects_overlap(p['rect'], rect)]
        return max(under, key=lambda p: p['top']) if under else None

    sh = cfg['shell']
    lp = sh.get('lip')
    lc, lt, lh = (lp['clearance'], lp['thickness'], lp['height']) if lp else (0.0, 0.0, 0.0)
    z_j = sh['joint']  # where the Front's walls meet the Back's
    z_seat = z_j + (lh + lc if lp else 0.0)  # where the columns meet
    rc = cfg['columns']['od'] / 2
    back_tops = []  # with another case's Back: what of it the display covers, and how high it stands
    if base:
        bi, bo = base['geometry']['back_inner'], base['geometry']['back_outer']
        back_cols = [tuple(q) for q in base['features']['columns']]
        back_tops = [('the Back\'s walls', z_j, lambda d: rects_overlap(bo, d, gap)),
                     ('the Back\'s lip', z_j + lh, lambda d: lp and rects_overlap((bi[0] - lt, bi[1] - lt, bi[2] + lt, bi[3]), d, gap)),
                     ('the Back\'s corner columns', z_seat,
                      lambda d: any(circle_hits_rect(cx, cy, rc + gap, d) for cx, cy in back_cols))]

    def under(rect):  # the tallest part under the display, and what is highest under it
        tall = tallest_under(rect)
        top, what = tall['top'], tall['ref']
        for name, z2, hits in back_tops:
            if z2 > top and hits(rect):
                top, what = z2, name
        return tall, top, what

    xd0 = (W - pw) / 2
    for _ in range(4):  # the display's height decides the cable's bend, which decides where the display goes
        drect = (xd0, yd0, xd0 + pw, yd0 + ph)
        tall, floor, floor_what = under(drect)
        z_db = floor + gap + dp['behind']  # the display board's back face
        zC = z_db - con['height'] / 2  # the cable's plane in CON1
        r = (zC - zJ) / 2
        legC = Lmin - 2 * stiff - math.pi * r  # with the shortest cable, J311's end goes straight into the bend
        mC = mJ - legC
        if 'x0' in dp:
            xd0 = dp['x0']
            mC = xd0 + pw - con['mouth_from_right']
        else:
            xd0 = mC + con['mouth_from_right'] - pw
    drect = (xd0, yd0, xd0 + pw, yd0 + ph)
    need = 2 * stiff + math.pi * r + max(mJ - mC, 0) + max(mC - mJ, 0)
    A = (Lmax - 2 * stiff - math.pi * r + mJ + mC + 2 * exp) / 2 + r  # the bend's far side with the longest cable
    A_min = max(mJ, mC) + exp + r  # the bend's far side with the shortest cable
    A = max(A, A_min)
    if Lmin < need - 0.05:
        problems.append('The flat cable must be at least %.1f mm; %.1f mm is too short' % (need, Lmin))
    report.append('J311 (pin 1 at the top, y %.2f) and the display\'s CON1 (pin 1 at the top, datasheet p.10) are in line: '
                  'the cable\'s middle at y %.2f, CON1\'s mouth %.1f mm %s of J311\'s' % (
                      p1[1], yc, abs(mJ - mC), 'left' if mC < mJ else 'right'))
    if not base:
        report.append('Flat cable: one U-bend %.1f mm across (J311 at %.2f mm over the board, CON1 at %.2f), its far side %.1f mm '
                      'past the board\'s right edge with a %.1f mm cable. It takes %.1f to %.1f mm; %.1f mm is the least that '
                      'reaches' % (2 * r, zJ, zC, A - W, Lmax, Lmin, Lmax, need))
    else:  # the Back's right wall is where it is: the bend may reach it, and a longer cable presses on it
        wall_x, wgap, press = bi[2], fc.get('wall_gap', gap), fc.get('press', 2.0)
        if wall_x - A_min < wgap - 1e-6:
            problems.append('The flat cable\'s bend reaches %.1f mm from the Back\'s right wall with the shortest cable; it must '
                            'leave %.1f' % (wall_x - A_min, wgap))
        if A - wall_x > press + 1e-6:
            problems.append('With the longest cable the bend presses %.1f mm into the Back\'s right wall, more than %.1f' % (
                A - wall_x, press))
        report.append('Flat cable: one U-bend %.1f mm across (J311 at %.2f mm over the board, CON1 at %.2f). The Back\'s right '
                      'wall stays where it is: with a %.1f mm cable the bend\'s far side is %.1f mm from it, and a %.1f mm '
                      'cable presses %.1f mm into it, which the cable takes. It takes %.1f to %.1f mm' % (
                          2 * r, zJ, zC, Lmin, wall_x - A_min, Lmax, max(A - wall_x, 0.0), need,
                          need + 2 * (wall_x - A_min + press)))

    # ------------------------------------------------ the fan, beside the board's left edge
    fn = cfg['fan']
    s = fn['size']
    fan_wall = fn.get('wall')  # the tabletop case: standing in the left wall, blowing in through it
    if fan_wall:
        if fan_wall != 'left':
            problems.append('The fan can stand only in the left wall, not the %s' % fan_wall)
        fx1 = math.floor((drect[0] - gap - fn['screw_below']) * 10 - 1e-6) / 10  # its inner face: its nuts clear the display
        fx0 = fx1 - fn['thickness']
    else:
        fx1 = -fn['gap_to_board']
        fx0 = fx1 - s
    fy0, fy1 = fn['center_y'] - s / 2, fn['center_y'] + s / 2

    # ------------------------------------------------ the stands' places (the tabletop case), under the ends of the bottom wall
    st = None if base else cfg.get('stands')

    # ------------------------------------------------ the shell
    c, w = sh['clearance'], sh['wall']
    if not base:
        ix0 = min(drect[0] - c, -c, fx0 if fan_wall else fx0 - c)
        if fan_wall and ix0 < fx0:  # something else is further left: the fan still stands against the wall
            fx0, fx1 = ix0, ix0 + fn['thickness']
        ix1 = max(drect[2] + c, W + c, A + c)
        iy0 = min(drect[1] - c, -c, fy0 - c)
        iy1 = max(drect[3] + dp['flex_top'] + c, H + c, fy1 + c)
        # the Back's walls: the Front's on the left, right and bottom, but its top wall at the board's top edge
        biy1 = max(H + c, fy1 + c)
        bix0, biy0, bix1 = ix0, iy0, ix1
    else:  # the Front round the display, its right wall in line with the Back's over the cable's bend
        bix0, biy0, bix1, biy1 = bi
        ix0 = min(drect[0] - c - dp.get('flex_left', 0.0), bix0)
        iy0 = min(drect[1] - c, biy0)
        ix1 = bix1
        iy1 = max(drect[3] + dp['flex_top'] + c, biy1)
        if drect[2] + c > ix1 + 1e-6:
            problems.append('The display reaches past the Back\'s right wall')
    ox0, oy0, ox1, oy1 = ix0 - w, iy0 - w, ix1 + w, iy1 + w
    box0, boy0, box1, boy1 = bix0 - w, biy0 - w, bix1 + w, biy1 + w
    r_out = sh['corner_radius']
    r_in = max(r_out - w, 0.5)
    stand_x = [(ox0, ox0 + st['width']), (ox1 - st['width'], ox1)] if st else []

    z_pf = z_db + pt  # the display board's front face
    z_glass = z_pf + dp['glass_to_pcb']
    z_pb = z_pf + dp['glass_to_pcb'] + dp['glass_to_pcb_tolerance']  # the bezel's back face, at the glass
    z_front = z_pb + sh['plate']
    low = min(below, key=lambda b: b['z0'])
    z_bp = math.floor((low['z0'] - gap) * 10) / 10  # the back panel's inside
    if fan_wall:  # the fan stands on the panel, its top just under the front plate
        z_bp = min(z_bp, math.floor((z_pb - gap - s) * 10) / 10)
    z_back = z_bp - sh['back']

    bz = cfg['bezel']
    flush = bz.get('flush')  # the tabletop case: no wings, the front plate the walls' outline
    vw = dp['view']
    window = (xd0 + vw[0], yd0 + vw[1], xd0 + vw[2], yd0 + vw[3])
    wcx, wcy = (window[0] + window[2]) / 2, (window[1] + window[3]) / 2
    if flush:
        cut = (ox0, oy0, ox1, oy1)
        bez = [ox0, oy0, ox1, oy1]
    else:
        cc = bz['cutout_clearance']
        cut = (ox0 - cc, oy0 - cc, ox1 + cc, oy1 + cc)
        if bz.get('center_on_window'):
            half = max(wcx - cut[0], cut[2] - wcx) + bz['lip_sides']
            bez = [wcx - half, cut[1] - bz['lip_top_bottom'], wcx + half, cut[3] + bz['lip_top_bottom']]
        else:
            bez = [cut[0] - bz['lip_sides'], cut[1] - bz['lip_top_bottom'], cut[2] + bz['lip_sides'],
                   cut[3] + bz['lip_top_bottom']]

    if flush:
        report.append('Board %.2f x %.2f x %.2f mm, its parts toward the display. Display board %g x %g, its back %.2f mm over the '
                      'board\'s parts side, the tallest part under it %s (%.1f mm), %.1f mm left for the display\'s own parts' % (
                          W, H, t, pw, ph, z_db, tall['ref'], tall['top'], dp['behind']))
        report.append('Front: a %.1f mm plate %.1f x %.1f, flush with its walls, %.1f deep behind it. Back: %.1f x %.1f mm outside, '
                      '%.1f deep, its top wall at the board\'s top edge, %.1f mm inside the Front\'s. They meet %.1f mm over the '
                      'board\'s parts side. In all %.1f x %.1f x %.1f mm' % (
                          sh['plate'], ox1 - ox0, oy1 - oy0, z_pb - z_j, box1 - box0, boy1 - boy0, z_j - z_back, oy1 - boy1, z_j,
                          ox1 - ox0, oy1 - oy0, z_front - z_back))
    elif not base:
        report.append('Board %.2f x %.2f x %.2f mm, its parts toward the display. Display board %g x %g, its back %.2f mm over the '
                      'board\'s parts side, the tallest part under it %s (%.1f mm), %.1f mm left for the display\'s own parts' % (
                          W, H, t, pw, ph, z_db, tall['ref'], tall['top'], dp['behind']))
        report.append('Front: bezel %.1f x %.1f x %.1f, walls %.1f x %.1f mm outside, %.1f deep behind the bezel. Cut the fascia '
                      '%.1f x %.1f mm, at most %.1f mm thick. Back: %.1f x %.1f mm outside, %.1f deep, its top wall at the board\'s '
                      'top edge, %.1f mm inside the Front\'s. They meet %.1f mm over the board\'s parts side. In all %.1f mm deep, '
                      '%.1f behind the fascia\'s face' % (
                          bez[2] - bez[0], bez[3] - bez[1], sh['plate'], ox1 - ox0, oy1 - oy0, z_pb - z_j,
                          cut[2] - cut[0], cut[3] - cut[1], z_pb - z_j, box1 - box0, boy1 - boy0, z_j - z_back,
                          oy1 - boy1, z_j, z_front - z_back, z_pb - z_back))
    else:
        report.append('Board %.2f x %.2f x %.2f mm, its parts toward the display. Display board %g x %g, its back %.2f mm over the '
                      'board\'s parts side: it covers the Back, and the highest thing under it is %s (%.1f mm; the tallest part '
                      '%s, %.1f mm). %.1f mm left for the display\'s own parts' % (
                          W, H, t, pw, ph, z_db, floor_what, floor, tall['ref'], tall['top'], dp['behind']))
        report.append('Front: bezel %.1f x %.1f x %.1f, walls %.1f x %.1f mm outside, %.1f deep behind the bezel. Cut the fascia '
                      '%.1f x %.1f mm, at most %.1f mm thick. Back: %s\'s, unchanged, %.1f x %.1f mm outside; the Front\'s walls '
                      'are %.1f mm further out on the left, %.1f at the bottom and %.1f at the top, in line on the right. In all '
                      '%.1f mm deep, %.1f behind the fascia\'s face' % (
                          bez[2] - bez[0], bez[3] - bez[1], sh['plate'], ox1 - ox0, oy1 - oy0, z_pb - z_j,
                          cut[2] - cut[0], cut[3] - cut[1], z_pb - z_j, base['name'], box1 - box0, boy1 - boy0,
                          box0 - ox0, boy0 - oy0, oy1 - boy1, z_front - z_back, z_pb - z_back))

    # ------------------------------------------------ the front: bezel and walls
    solids = []

    def solid(name, group, z0, z1, circle=None, rect=None, loose=False):
        s2 = {'name': name, 'group': group, 'z0': z0, 'z1': z1, 'loose': loose}
        if circle:
            s2['circle'] = circle
        else:
            s2['rect'] = tuple(rect)
        solids.append(s2)

    # the joint: the Back's walls keep their inner part for a lip above it, and the Front's are cut back to fit over it
    lip_top = z_j + lh + 1
    front = {'name': 'Front', 'print': True,
             'start': rbox(bez[0], bez[1], z_pb, bez[2], bez[3], z_front, r_out if flush else bz['corner_radius']),
             'ops': [{'op': 'join', 'shape': rbox(ox0, oy0, z_j, ox1, oy1, z_pb + 0.2, r_out)},
                     {'op': 'cut', 'shape': rbox(ix0, iy0, z_j - 1, ix1, iy1, z_pb, r_in)}]}
    if base:  # the other case's Back as it is; the Front's right wall cut back over its lip
        back = copy.deepcopy(base['bodies'][1])
        if lp:
            front['ops'].append({'op': 'cut', 'shape': box(ix1 - 0.5, iy0 + r_in, z_j - 1, ix1 + lt + lc, iy1 - r_in, z_seat)})
    else:
        back = {'name': 'Back', 'print': True, 'start': rbox(ox0, oy0, z_back, ox1, boy1, z_j, r_out), 'ops': []}
        if lp:
            front['ops'].append({'op': 'cut', 'shape': rbox(ix0 - lt - lc, iy0 - lt - lc, z_j - 1, ix1 + lt + lc, iy1, z_seat,
                                                             r_in + lt + lc)})
            back['ops'].append({'op': 'join', 'shape': rbox(ix0 - lt, iy0 - lt, z_j - 0.2, ix1 + lt, biy1 + lt, z_j + lh, r_in + lt)})
        back['ops'].append({'op': 'cut', 'shape': rbox(ix0, iy0, z_bp, ix1, biy1, lip_top, r_in)})
        if lp:  # no lip on the Back's top wall: the Front's is further out
            back['ops'].append({'op': 'cut', 'shape': box(ox0 - 1, biy1 - 0.5, z_j, ox1 + 1, boy1 + 1, lip_top)})
    fj, fcut, bj, bcut = [], [], [], []
    features = {'columns': [], 'bosses': [], 'posts': [], 'notches': [], 'vents': [], 'screws': []}
    if z_j < tall['top'] + gap:
        problems.append('The joint (%.1f mm) is under %s (%.1f mm)' % (z_j, tall['ref'], tall['top']))
    if z_j > z_pb - 3:
        problems.append('The joint (%.1f mm) leaves the Front\'s walls under 3 mm deep' % z_j)

    # the window, its edge straight for "land", then opening out at 45 degrees to the face
    land = bz['land']
    fcut.append(box(window[0], window[1], z_pb - 1, window[2], window[3], z_pb + land + 0.01))
    fcut.append(frustum(window[0], window[1], window[2], window[3], z_pb + land, z_front + 0.5, z_front + 0.5 - z_pb - land))

    # columns in the Back's corners, both parts: a screw from behind, in a counterbore in the Back's, into the Front's
    co = cfg['columns']
    unused = []  # with another case's Back: its columns under the display, which take no screw
    for cx, cy in ((bix0 + rc, biy0 + rc), (bix1 - rc, biy0 + rc), (bix0 + rc, biy1 - rc), (bix1 - rc, biy1 - rc)):
        if base and circle_hits_rect(cx, cy, rc + gap, drect):
            unused.append((cx, cy))
            solid('corner column (no screw)', 'column', z_bp, z_seat, circle=(cx, cy, rc))
        else:
            fj.append(cyl(cx, cy, co['od'], z_seat, z_pb + 0.2))
            fcut.append(cyl(cx, cy, co['pilot'], z_seat - 1, z_seat + co['depth']))
            solid('corner column', 'column', z_bp, z_pb, circle=(cx, cy, rc))
        bj.append(cyl(cx, cy, co['od'], z_bp - 0.2, z_seat))
        bcut.append(cyl(cx, cy, co['hole'], z_back - 1, z_seat + 1))
        bcut.append(cyl(cx, cy, co['counterbore'], z_back - 1, z_seat - co['floor']))
        features['columns'].append([round(cx, 2), round(cy, 2)])
    if z_seat + co['depth'] > z_front - 1:
        problems.append('The columns\' pilot holes come within 1 mm of the bezel\'s face')
    screw = co['floor'] + co['depth'] - 1
    if not base:
        report.append('Joint %.1f mm over the board\'s parts side, with a %.1f mm lip on the Back\'s left, right and bottom walls '
                      'inside the Front\'s. 4 screws, M3 x %d (or shorter) thread-forming, from behind in %.1f mm counterbores %.1f mm '
                      'deep in the Back\'s corner columns, into the Front\'s columns' % (
                          z_j, lh, int(screw // 2 * 2), co['counterbore'], z_seat - co['floor'] - z_back))
    else:
        report.append('Joint %.1f mm over the board\'s parts side, on the right wall only, the Front\'s cut back over the Back\'s '
                      'lip. %d screws, M3 x %d (or shorter) thread-forming, from behind in the Back\'s corner columns at x %s into '
                      'the Front\'s columns. The display covers the other %d, at %s: no screw there' % (
                          z_j, 4 - len(unused), int(screw // 2 * 2),
                          ', '.join(sorted(set('%.1f' % q[0] for q in features['columns'] if tuple(q) not in
                                               [(round(u[0], 2), round(u[1], 2)) for u in unused]))),
                          len(unused), ', '.join('(%.1f, %.1f)' % u for u in unused)))
        if len(unused) == 4:
            problems.append('The display covers all four of the Back\'s columns')
        features['columns_no_screw'] = [[round(cx, 2), round(cy, 2)] for cx, cy in unused]

    # the Back's top wall comes down under the display
    z_dl = z_db - dp['behind'] - gap
    bcut.append(dict(box(drect[0] - gap, biy1 - 1, z_dl, drect[2] + gap, boy1 + 1, lip_top), what='under the display'))

    # bosses for the display, from the bezel back to the display board's front
    db = cfg['display_bosses']
    for hx, hy in dp['holes']:
        x, y = xd0 + hx, yd0 + hy
        fj.append(cyl(x, y, db['od'], z_pf, z_pb + 0.2))
        fcut.append(cyl(x, y, db['pilot'], z_pf - 1, z_front - db['skin']))
        solid('display boss', 'boss', z_pf, z_pb, circle=(x, y, db['od'] / 2))
        features['bosses'].append([round(x, 2), round(y, 2)])

    # the bezel's screws into the fascia, countersunk
    sc = bz.get('screws', {})
    n = 0 if flush else sc['per_lip']
    bw = bez[2] - bez[0]
    for yy in ((bez[1] + cut[1]) / 2, (cut[3] + bez[3]) / 2):
        for k in range(n):
            x = bez[0] + bw * (0.15 + 0.7 * k / max(n - 1, 1))
            sink = (sc['head'] - sc['hole']) / 2
            fcut.append(cyl(x, yy, sc['hole'], z_pb - 1, z_front + 1))
            fcut.append(cone(x, yy, sc['hole'], sc['head'] + 0.4, z_front - sink, z_front + 0.2))
            features['screws'].append([round(x, 2), round(yy, 2)])

    # openings in the Back's walls, open at the joint, so the board goes in with what stands past its edges
    def wall_cut(side, a0, a1, z0, z1):
        if side == 'bottom':
            return box(a0, oy0 - 1, z0, a1, iy0 + 1, z1)
        if side == 'top':
            return box(a0, biy1 - 1, z0, a1, boy1 + 1, z1)
        if side == 'left':
            return box(ox0 - 1, a0, z0, ix0 + 1, a1, z1)
        return box(ix1 - 1, a0, z0, ox1 + 1, a1, z1)

    notches = []
    for e in ([] if base else cfg.get('openings', [])):  # another case's Back has its own
        rs = [anyrect[r] for r in e['refs']]
        rect = (min(q[0] for q in rs), min(q[1] for q in rs), max(q[2] for q in rs), max(q[3] for q in rs))
        side = e['wall']
        along_x = side in ('top', 'bottom')
        if 'width' in e:
            mid = (rect[0] + rect[2]) / 2 if along_x else (rect[1] + rect[3]) / 2
            a0, a1 = mid - e['width'] / 2, mid + e['width'] / 2
        else:
            m = e.get('margin', 1.0)
            a0, a1 = (rect[0] - m, rect[2] + m) if along_x else (rect[1] - m, rect[3] + m)
        z0 = z_bp if e.get('bottom') == 'panel' else e.get('bottom', -t - 1.0)
        z1 = e.get('top', lip_top)
        bcut.append(dict(wall_cut(side, a0, a1, z0, z1), what='opening'))
        notches.append((side, a0, a1, z1))
        features['notches'].append({'refs': e['refs'], 'wall': side, 'from': round(a0, 2), 'to': round(a1, 2),
                                    'bottom': round(z0, 2), 'top': round(z1, 2), 'note': e.get('note', '')})
        for cx, cy in features['columns']:
            a = cx if along_x else cy
            near = {'bottom': cy - iy0, 'top': biy1 - cy, 'left': cx - ix0, 'right': ix1 - cx}[side]
            if near < rc + 1 and a0 - rc < a < a1 + rc:
                problems.append('The opening for %s is on a corner column' % '/'.join(e['refs']))
        if side == 'bottom':
            for sx0, sx1 in stand_x:
                if a0 < sx1 + st['opening_gap'] and sx0 - st['opening_gap'] < a1:
                    problems.append('The opening for %s is within %.1f mm of a stand' % ('/'.join(e['refs']), st['opening_gap']))
    for p in ([] if base else parts):  # what stands past the Back's walls must be in an opening open at the joint
        q = p['rect']
        for side, past in (('left', q[0] < ix0), ('right', q[2] > ix1), ('bottom', q[1] < iy0), ('top', q[3] > biy1)):
            if not past:
                continue
            a0p, a1p = (q[0], q[2]) if side in ('top', 'bottom') else (q[1], q[3])
            if not any(s2 == side and a0 <= a0p and a1p <= a1 and top >= z_j for (s2, a0, a1, top) in notches):
                problems.append('%s reaches past the inside of the Back\'s %s wall, and not through an opening' % (p['ref'], side))
            elif side != 'top' and p['top'] > z_j - gap:
                problems.append('%s (%.1f mm) is in the way of the Front\'s %s wall at %.1f mm' % (p['ref'], p['top'], side, z_j))
            elif side == 'top' and q[3] > boy1:
                report.append('%s stands %.1f mm out of the Back\'s top wall, under the display; the Front\'s top wall is %.1f mm '
                              'further out, %.1f mm over the board\'s parts side' % (p['ref'], q[3] - boy1, iy1 - q[3], z_j))

    # vents: only in the gap between the board's parts and the display, on the far side from the fan
    v = None if base else cfg.get('vents')
    if base:
        features['notches'] = copy.deepcopy(base['features']['notches'])
        features['vents'] = copy.deepcopy(base['features']['vents'])
    if v:
        for side, ranges in v['walls'].items():
            along_x = side in ('top', 'bottom')
            lo, hi = (ix0, ix1) if along_x else (iy0, biy1)
            free = [(max(lo + v['end_margin'], a), min(hi - v['end_margin'], b)) for a, b in ranges]
            free = [(a, b) for a, b in free if b > a]
            for (s2, a0, a1, top) in notches:
                if s2 == side:
                    free = subtract(free, a0 - v['keepout'], a1 + v['keepout'])
            if side == 'bottom':  # the stands' ledges cover the bottom wall at its ends
                for sx0, sx1 in stand_x:
                    free = subtract(free, sx0 - v['keepout'], sx1 + v['keepout'])
            for cx, cy in features['columns']:  # and the corner columns, with their counterbores
                near = {'bottom': cy - iy0, 'top': biy1 - cy, 'left': cx - ix0, 'right': ix1 - cx}[side]
                if near < rc + 1:
                    a = cx if along_x else cy
                    free = subtract(free, a - rc - v['keepout'], a + rc + v['keepout'])
            for s2, e2 in free:
                k = int((e2 - s2 - v['slot']) // v['pitch']) + 1
                if e2 - s2 < v['slot'] or k < 1:
                    continue
                start = (s2 + e2) / 2 - (k - 1) * v['pitch'] / 2
                for i in range(k):
                    a = start + i * v['pitch']
                    bcut.append(dict(wall_cut(side, a - v['slot'] / 2, a + v['slot'] / 2, v['z0'], v['z1']), what='vent'))
                    features['vents'].append({'wall': side, 'at': round(a, 2)})
        report.append('%d vents, %.0f mm2, in the Back\'s walls from %.1f to %.1f mm over the board\'s parts side' % (
            len(features['vents']), len(features['vents']) * v['slot'] * (v['z1'] - v['z0']), v['z0'], v['z1']))

    # ------------------------------------------------ the back: posts for the board, the fan
    po = cfg['posts']
    for ref in po['holes']:
        x, y = P(*fps[ref]['at'][:2])
        bj.append(cyl(x, y, po['od'], z_bp - 0.2, -t))
        bcut.append(cyl(x, y, po['pilot'], z_back + po['skin'], -t + 1))
        solid('post ' + ref, 'post', z_bp, -t, circle=(x, y, po['od'] / 2))
        features['posts'].append({'ref': ref, 'x': round(x, 2), 'y': round(y, 2)})
    fcx, fcy = (fx0 + fx1) / 2, (fy0 + fy1) / 2
    hs = fn['hole_spacing'] / 2
    if fan_wall:  # standing on the panel in the left wall, which rises to the front plate over it
        fz0, fz1 = z_bp, z_bp + s
        fcz = (fz0 + fz1) / 2
        rn = fn['nut_af'] / math.sqrt(3)
        solid('fan', 'fan', fz0, fz1, rect=(fx0, fy0, fx1, fy1), loose=True)
        tw = fn['tower']
        ty0, ty1 = fy0 - tw['margin'], fy1 + tw['margin']
        z_tt = z_pb - tw['gap']
        gap_rect = (ox0 - 1, ty0 - tw['clearance'], ix0 + 0.01, ty1 + tw['clearance'])  # the gap in the Front's left wall
        bj.append(dict(box(ox0, ty0, z_j - 0.2, ix0, ty1, z_tt), what='tower'))
        fcut.append(box(gap_rect[0], gap_rect[1], z_j - 1, gap_rect[2], gap_rect[3], z_pb))
        for dy in (-hs, hs):
            for dz in (-hs, hs):
                bcut.append(dict(cylx(fcy + dy, fcz + dz, fn['hole'], ox0 - 1, ix0 + 1), what='fan screw'))
                solid('fan\'s nut', 'fan', fcz + dz - rn, fcz + dz + rn,
                      rect=(fx1, fcy + dy - rn, fx1 + fn['screw_below'], fcy + dy + rn), loose=True)
        bcut += [dict(q, what='grille') for q in wall_grille(fcy, fcz, fn['grille_d'], fn['slot'], fn['rib'], ox0 - 1, ix0 + 1)]
        for cx, cy in features['columns']:
            if circle_hits_rect(cx, cy, rc + gap, gap_rect):
                problems.append('The fan\'s tower comes within %.1f mm of the corner column at (%.1f, %.1f)' % (gap, cx, cy))
        if fcz + fn['grille_d'] / 2 > z_tt - 1 or fcz - fn['grille_d'] / 2 < z_bp + 1:
            problems.append('The fan\'s grille leaves under 1 mm of wall above or below it')
        jr = part['J402']['rect']
        jc = ((jr[0] + jr[2]) / 2, (jr[1] + jr[3]) / 2, part['J402']['top'])
        lead = min(math.dist(jc, (fx1, y, zz)) for y in (fy0, fy1) for zz in (fz0, fz1))
        features['tower'] = {'y0': round(ty0, 2), 'y1': round(ty1, 2), 'z0': z_j, 'z1': round(z_tt, 2),
                             'clearance': tw['clearance']}
        features['fan'] = {'x0': round(fx0, 2), 'y0': round(fy0, 2), 'x1': round(fx1, 2), 'y1': round(fy1, 2),
                           'z0': round(fz0, 2), 'z1': round(fz1, 2), 'wall': fan_wall, 'cy': round(fcy, 2), 'cz': round(fcz, 2),
                           'holes': [[round(fcy + dy, 2), round(fcz + dz, 2)] for dy in (-hs, hs) for dz in (-hs, hs)]}
        report.append('Fan %gx%gx%g standing in the left wall, blowing in through a %g mm grille of upright slots; it stands on the '
                      'panel, its top %.1f mm under the front plate, its inner face %.1f mm from the display\'s edge, room for the '
                      'nuts. Over it the Back\'s left wall rises to the front plate, %.1f mm wide, through a gap in the Front\'s '
                      '(%.1f mm clear each side). Its plug goes to J402, about %.0f mm from the fan\'s nearest inner corner' % (
                          s, s, fn['thickness'], fn['grille_d'], z_pb - fz1, drect[0] - fx1, ty1 - ty0, tw['clearance'], lead))
    else:
        fz0, fz1 = z_bp, z_bp + fn['thickness']
        solid('fan', 'fan', fz0, fz1, rect=(fx0, fy0, fx1, fy1), loose=True)
        for dx in (-hs, hs):
            for dy in (-hs, hs):
                bcut.append(cyl(fcx + dx, fcy + dy, fn['hole'], z_back - 1, z_bp + 1))
                solid('fan\'s nut', 'fan', fz1, fz1 + fn['screw_below'], circle=(fcx + dx, fcy + dy, fn['nut_af'] / math.sqrt(3)), loose=True)
        bcut += grille(fcx, fcy, fn['grille_d'], fn['slot'], fn['rib'], z_back - 1, z_bp + 0.01, fn.get('slots_along', 'y'))
        features['fan'] = {'x0': round(fx0, 2), 'y0': round(fy0, 2), 'x1': round(fx1, 2), 'y1': round(fy1, 2),
                           'z0': round(fz0, 2), 'z1': round(fz1, 2)}
        report.append('Fan %gx%gx%g under the back panel beside the board, %.1f mm from its left edge, blowing in; its face %.1f mm '
                      'over the board\'s parts side. Its plug goes round the board\'s edge onto J402' % (
                          s, s, fn['thickness'], -fx1, fz1))

    # ------------------------------------------------ with another case's Back: the Bracket, its spacers and the catches
    extra = []
    if base:
        bk, ca, db = cfg['bracket'], cfg['catches'], cfg['display_bosses']
        cl = bk['clearance']
        z_bt = z_db - bk['spacer']  # its face toward the display, where the spacers stand
        if z_bt > z_db - dp['behind'] - gap + 1e-6:
            problems.append('The Bracket comes within %.1f mm of the display\'s parts' % (z_db - dp['behind'] - z_bt))
        if z_bt - z_j < bk['min_thickness'] - 1e-6:
            problems.append('The Bracket is only %.1f mm thick' % (z_bt - z_j))
        kx0, ky0, ky1 = ix0 + cl, iy0 + cl, iy1 - cl
        kx1 = bix0 - lt - lc if lp else box0 - gap  # its edge on the Back's left wall, outside the lip
        bracket = {'name': 'Bracket', 'print': True, 'start': rbox(kx0, ky0, z_j, kx1, ky1, z_bt, max(r_in - cl, 0.5)), 'ops': []}
        on, off = [], []
        so = bk['spacer_od']
        for hx, hy in dp['holes']:  # the display's holes over the Bracket: screws through it and a spacer
            x, y = xd0 + hx, yd0 + hy
            if kx0 + so / 2 + 0.5 <= x <= kx1 - so / 2 - 0.5 and ky0 + so / 2 <= y <= ky1 - so / 2:
                on.append((x, y))
                bracket['ops'].append({'op': 'cut', 'shape': cyl(x, y, bk['hole'], z_j - 1, z_bt + 1)})
                extra.append({'name': 'Spacer %d' % len(on), 'component': 'Spacers', 'print': True,
                              'start': cyl(x, y, so, z_bt, z_db),
                              'ops': [{'op': 'cut', 'shape': cyl(x, y, bk['hole'], z_bt - 1, z_db + 1)}]})
            else:
                off.append((x, y))
        if not on:
            problems.append('None of the display\'s holes is over the Bracket')
        # posts for the catches beside the Back's left wall, down to its panel, and ribs that tie them to the screws
        pd, rib, rh = ca['post_od'], ca['rib'], ca['rib_height']
        xc = box0 - gap - pd / 2
        z_pe = z_back + ca['preload']  # the posts' ends, a little short of the panel's face
        ys = ca['at']
        for y in ys:
            bracket['ops'].append({'op': 'join', 'shape': cyl(xc, y, pd, z_pe, z_j + 0.2)})
            bracket['ops'].append({'op': 'join', 'shape': box(kx0 + 1, y - rib / 2, z_j - rh, xc, y + rib / 2, z_j + 0.2)})
            solid('catch post', 'bracket', z_pe, z_j, circle=(xc, y, pd / 2), loose=True)
        bracket['ops'].append({'op': 'join', 'shape': box(xc - rib / 2, min(ys), z_j - rh, xc + rib / 2, max(ys), z_j + 0.2)})
        for y in ys:
            bracket['ops'].append({'op': 'cut', 'shape': cyl(xc, y, ca['pilot'], z_pe - 1, z_pe + ca['depth'])})
        solid('Bracket', 'bracket', z_j, z_bt, rect=(kx0, ky0, kx1, ky1), loose=True)
        extra.insert(0, bracket)
        # the catches: turn buttons on the posts, reaching over the panel's edge; turned half round they clear the Back
        xr = box0 + ca['reach']
        keep = [('the fan\'s screw', fcx + dx, fcy + dy, ca['screw_head'] / 2) for dx in (-hs, hs) for dy in (-hs, hs)]
        keep += [('a column\'s counterbore', cx, cy, co['counterbore'] / 2) for cx, cy in features['columns']]
        keep.append(('the fan\'s grille', fcx, fcy, fn['grille_d'] / 2))
        least = (99.0, '')
        for k, y in enumerate(ys):
            q = (xc - pd / 2, y - pd / 2, xr, y + pd / 2)
            extra.append({'name': 'Catch %d' % (k + 1), 'component': 'Catches', 'print': True,
                          'start': rbox(q[0], q[1], z_back - ca['thickness'], q[2], q[3], z_back, pd / 2),
                          'ops': [{'op': 'cut', 'shape': cyl(xc, y, ca['hole'], z_back - ca['thickness'] - 1, z_back + 1)}]})
            for what, kx, ky, kr in keep:
                nx, ny = min(max(kx, q[0]), q[2]), min(max(ky, q[1]), q[3])
                d = math.hypot(kx - nx, ky - ny) - kr
                least = min(least, (d, what))
                if d < gap:
                    problems.append('Catch %d comes within %.1f mm of %s' % (k + 1, gap, what))
        features['bracket'] = {'rect': [round(v, 2) for v in (kx0, ky0, kx1, ky1)], 'z': [z_j, round(z_bt, 2)],
                               'spacers': [[round(x, 2), round(y, 2)] for x, y in on],
                               'posts': [[round(xc, 2), y] for y in ys], 'reach': round(xr, 2)}
        long_s = int((z_front - db['skin'] - 1 - z_j) // 2 * 2)
        short_s = int((z_front - db['skin'] - 1 - z_db) // 2 * 2)
        report.append('Bracket %.1f x %.1f mm, %.1f thick, beside the Back: on the outer %.1f mm of its left wall, %.1f mm under the '
                      'display\'s back. The display\'s %d holes over it screw through it and %.1f mm spacers into the Front\'s bosses '
                      '(M3 x %d thread-forming); the other %d from behind the display (M3 x %d)' % (
                          kx1 - kx0, ky1 - ky0, z_bt - z_j, kx1 - box0, z_db - z_bt, len(on), bk['spacer'], long_s, len(off), short_s))
        report.append('%d catches on posts %.1f mm from the Back\'s left wall at y %s, each over its panel\'s edge by %.1f mm '
                      '(M3 x %d into the posts); %.1f mm from %s' % (
                          len(ys), gap, ', '.join('%g' % y for y in ys), ca['reach'],
                          int((ca['thickness'] + ca['depth'] - 1) // 2 * 2), least[0], least[1]))

    # ------------------------------------------------ the tabletop case: two stands, under the ends of the bottom wall
    stand_geo = None
    if st:
        th = math.radians(st['tilt'])
        U = (math.cos(th), math.sin(th))  # up from the table, in the case's y and z
        Tw = (-math.sin(th), math.cos(th))  # along the table, toward the viewer

        def dot(a, b2):
            return a[0] * b2[0] + a[1] * b2[1]

        P3, P4 = (oy0, z_front), (oy0, z_back)  # the case's bottom edge, at its face and at its back
        c_t = dot(U, P4) - st['lift']  # the table: dot(U, p) == c_t

        def to_table(p):
            k = dot(U, p) - c_t
            return (p[0] - k * U[0], p[1] - k * U[1])

        yb = oy0 + st['back_height']
        P5, P6 = (yb, z_back), (yb, z_back - st['back_thickness'])
        p0 = to_table(P4)
        Bk = (p0[0] - st['foot_back'] * Tw[0], p0[1] - st['foot_back'] * Tw[1])
        Fr = to_table(P3)
        pts = [P3, P5, P6, Bk, Fr]
        if not convex(pts):
            problems.append('The stands\' outline is not convex: the Fusion script cannot build it')
        # a window through each stand under its ledge, leaving a frame 'frame' mm wide round it
        fr, hole = st.get('frame'), []
        if fr:
            ey, ez = Bk[0] - P6[0], Bk[1] - P6[1]
            cy_, cz_ = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            ns = (-ez, ey) if -ez * (cy_ - P6[0]) + ey * (cz_ - P6[1]) > 0 else (ez, -ey)
            ns = (ns[0] / math.hypot(*ns), ns[1] / math.hypot(*ns))
            hole = clip(pts, [((-1.0, 0.0), -(oy0 - fr)), (U, c_t + fr), ((-Tw[0], -Tw[1]), -dot(Tw, P3) + fr),
                              (ns, dot(ns, P6) + fr)])
            if not hole or min(max(dot(d, p) for p in hole) - min(dot(d, p) for p in hole) for d in (U, Tw)) < 10:
                hole = []
        pg = st['peg']
        pd, pl, pch = pg['d'], pg['length'], pg['chamfer']
        if pd > co['counterbore'] - 0.2:
            problems.append('The stands\' pegs (%.1f mm) do not fit the columns\' counterbores (%.1f mm)' % (pd, co['counterbore']))
        if pl > z_seat - co['floor'] - z_back - 2:
            problems.append('The stands\' pegs reach the joint\'s screws')
        pegs = []
        for k, (sx0, sx1) in enumerate(stand_x):
            name = ('Stand left', 'Stand right')[k]
            body = {'name': name, 'component': 'Stands', 'print': True, 'start': prism(sx0, sx1, pts),
                    'ops': [{'op': 'cut', 'shape': box(sx0 - 1, oy0, z_back, sx1 + 1, oy1 + 1, z_front + 1)}]}
            if hole:
                body['ops'].append({'op': 'cut', 'shape': prism(sx0 - 1, sx1 + 1, hole)})
            cols = [(cx, cy) for cx, cy in features['columns'] if sx0 + pd / 2 + 1 <= cx <= sx1 - pd / 2 - 1 and cy < yb - pd / 2 - 1]
            if not cols:
                problems.append('%s has no corner column over its back support for a peg' % name)
            for cx, cy in cols:
                body['ops'].append({'op': 'join', 'shape': cyl(cx, cy, pd, z_back - 0.5, z_back + pl - pch)})
                body['ops'].append({'op': 'join', 'shape': cone(cx, cy, pd, pd - 2 * pch, z_back + pl - pch, z_back + pl)})
                pegs.append([round(cx, 2), round(cy, 2)])
            extra.append(body)
        # how it stands: heights over the table, and the push at the window's top that would tip it back
        hgt = lambda p: dot(U, p) - c_t  # noqa: E731
        along = lambda p: dot(Tw, p) - dot(Tw, Bk)  # noqa: E731  from the back feet toward the viewer
        com = ((oy0 + oy1) / 2, (z_back + z_front) / 2)
        q_top = (window[3], z_front)
        tip = along(com) / (q_top[0] - Bk[0])  # a push square to the screen, over the case's weight
        z_plug = (0.0 + z_j) / 2
        stand_geo = {'tilt': st['tilt'], 'pts': [[round(a, 3), round(b, 3)] for a, b in pts], 'x': [list(r) for r in stand_x],
                     'hole': [[round(a, 3), round(b, 3)] for a, b in hole],
                     'pegs': pegs, 'peg_d': pd, 'peg_length': pl, 'table': round(c_t, 3), 'back_height': round(yb, 3),
                     'U': U, 'T': Tw}
        report.append('Two stands, %.0f mm wide, under the ends of the bottom wall, each with a %.1f mm peg into the corner column\'s '
                      'counterbore: the case leans back %g degrees, its bottom edge %.1f mm over the table at the back, %.1f at the '
                      'face. A stand is %.1f mm deep on the table and %.1f tall%s; the case\'s top is %.1f mm over the table' % (
                          st['width'], pd, st['tilt'], hgt(P4), hgt(P3), along(Fr), max(hgt(p) for p in pts),
                          ', a frame %g mm wide round a window under its ledge' % fr if hole else '',
                          max(hgt((oy1, z_front)), hgt((oy1, z_back)))))
        near_open = min([min(abs(n['from'] - sx1), abs(sx0 - n['to'])) for n in features['notches'] if n['wall'] == 'bottom'
                         for sx0, sx1 in stand_x] or [99.0])
        report.append('The bottom wall\'s plugs leave it %.1f mm over the table (at the board\'s parts side) and the Pico\'s USB %.1f '
                      'mm (at its window\'s middle), between the stands, the nearest %.1f mm from one. The middle of the case is %.1f '
                      'mm in front of the stands\' back feet: a push square to the screen at the window\'s top edge tips it back only '
                      'past %.2f of the case\'s weight' % (
                          hgt((oy0, z_plug)), hgt((oy0, (z_bp - 2.0) / 2)), near_open, along(com), tip))
        if tip < st.get('least_tip', 0.5):
            problems.append('The case tips back under a push of %.2f of its weight at the window\'s top; lengthen foot_back' % tip)

    # ------------------------------------------------ what is inside, for the checks
    solid('display', 'display', z_db - dp['behind'], z_pb, rect=drect, loose=True)
    glass = (xd0 + dp['glass'][0], yd0 + dp['glass'][1], xd0 + dp['glass'][2], yd0 + dp['glass'][3])
    solid('display\'s glass', 'display glass', z_pf, z_pb, rect=glass, loose=True)
    solid('board', 'board', -t, 0.0, rect=(0, 0, W, H), loose=True)
    band = (yc - fc['width'] / 2 - 0.3, yc + fc['width'] / 2 + 0.3)
    solid('flat cable\'s bend', 'cable', zJ, zC, rect=(max(W, A - r), band[0], A_min if base else A, band[1]), loose=True)

    for s2 in solids:  # what reaches under the board: the posts and the fan must clear it
        if s2['group'] not in ('post', 'fan', 'column'):
            continue
        for b in below:
            if plan_overlap(s2, {'rect': b['rect']}, 0.0 if s2['group'] == 'post' else gap):
                problems.append('The %s is on %s, which reaches %.1f mm under the board' % (s2['name'], b['ref'], -b['z0'] - t))
    for i, a in enumerate(solids):
        for b in solids[i + 1:]:
            if a['group'] == b['group'] or min(a['z1'], b['z1']) <= max(a['z0'], b['z0']):
                continue
            pair = {a['group'], b['group']}
            if pair in ({'display', 'boss'}, {'display glass', 'display'}, {'post', 'board'}):
                continue  # the bosses hold the display, the posts the board
            if not (a['loose'] or b['loose']):
                continue  # the case's own columns, bosses and posts may merge
            g2 = 0.0 if pair == {'display', 'cable'} else gap
            if plan_overlap(a, b, g2):
                problems.append('The %s and the %s are within %.1f mm of each other' % (a['name'], b['name'], g2))
    for s2 in solids:  # the display is in the Front; what is under the joint, in the Back
        if 'rect' in s2 and s2['group'] not in ('board', 'lip'):
            q = s2['rect']
            front_side = s2['group'] in ('display', 'display glass') or s2['z0'] >= z_j
            x0_in, y0_in, top_in = (ix0, iy0, iy1) if front_side else (bix0, biy0, biy1)
            lim = fc.get('wall_gap', 0.5) if s2['group'] == 'cable' else 0.5
            for side, near in (('left', q[0] - x0_in), ('right', ix1 - q[2]), ('bottom', q[1] - y0_in), ('top', top_in - q[3])):
                if fan_wall and s2['name'] == 'fan' and side == fan_wall:
                    continue  # it stands against that wall
                if near < lim - 1e-6:
                    problems.append('The %s is %.1f mm from the inside of the %s wall' % (s2['name'], near, side))
    for p in parts:  # nor may a part reach the columns or the lip
        for s2 in solids:
            if s2['group'] in ('column', 'lip') and s2['z0'] < p['top'] and plan_overlap(s2, {'rect': p['rect']}, gap):
                problems.append('%s is within %.1f mm of the %s' % (p['ref'], gap, s2['name']))
    for p in parts:  # nothing on the board may reach the fan, the cable's legs or the display's back
        if p['ref'] == 'J311':
            continue
        q = p['rect']
        if q[2] > mJ + 0.05 and rects_overlap(q, (mJ, band[0], A, band[1])) and p['top'] > zJ - 0.3:
            problems.append('%s is in the flat cable\'s way out of J311' % p['ref'])
    worst = z_db - dp['behind'] - tall['top']
    report.append('Least gap between a part and the display\'s back: %.1f mm (%s)' % (worst, tall['ref']))
    if base:
        report.append('Least gap between the Back and the display\'s back: %.1f mm (%s)' % (z_db - dp['behind'] - floor, floor_what))
    report.append('Back panel %.1f mm under the board\'s parts side: %s reaches %.1f mm under the board. Posts %.1f mm long' % (
        -z_bp, low['ref'], -low['z0'] - t, -t - z_bp))
    report.append('The display\'s glass %.1f mm behind the bezel (%.1f to %.1f with its tolerance); window %.1f x %.1f mm, its edge '
                  'straight for %.1f mm, then opening at 45 degrees to the face. Window off the bezel\'s centre by %.1f mm across, '
                  '%.1f mm up and down' % (
                      z_pb - z_glass, z_pb - z_glass - dp['glass_to_pcb_tolerance'], z_pb - z_glass + dp['glass_to_pcb_tolerance'],
                      window[2] - window[0], window[3] - window[1], land, wcx - (bez[0] + bez[2]) / 2, wcy - (bez[1] + bez[3]) / 2))

    front['ops'] += [{'op': 'join', 'shape': q} for q in fj] + [{'op': 'cut', 'shape': q} for q in fcut]
    if not base:
        back['ops'] += [{'op': 'join', 'shape': q} for q in bj] + [{'op': 'cut', 'shape': q} for q in bcut]

    # ------------------------------------------------ the reference, to check the fit in Fusion
    reference = [{'name': 'PCB', 'shape': box(0, 0, -t, W, H, 0)}]
    for p in parts:
        if p['top'] >= cfg.get('reference_min_height', 2.0) and p['side'] == 'top':
            q = p['rect']
            reference.append({'name': p['ref'], 'shape': box(q[0], q[1], 0, q[2], q[3], p['top'])})
    for b in below:
        if b['side'] == 'bottom':
            q = b['rect']
            reference.append({'name': b['ref'], 'shape': box(q[0], q[1], b['z0'], q[2], q[3], -t)})
    reference.append({'name': 'Fan %gx%gx%g' % (s, s, fn['thickness']), 'shape': box(fx0, fy0, fz0, fx1, fy1, fz1)})
    reference.append({'name': 'Display board', 'shape': box(drect[0], drect[1], z_db, drect[2], drect[3], z_pf)})
    reference.append({'name': 'Display glass', 'shape': box(glass[0], glass[1], z_pf, glass[2], glass[3], z_glass)})
    reference.append({'name': 'Display back parts (room for)', 'shape': box(drect[0], drect[1], z_db - dp['behind'], drect[2],
                                                                             drect[3], z_db)})
    if stand_geo:  # the table, under the stands
        Bk2 = (Bk[0] - 15 * Tw[0], Bk[1] - 15 * Tw[1])
        Fr2 = (Fr[0] + 15 * Tw[0], Fr[1] + 15 * Tw[1])
        reference.append({'name': 'Table', 'shape': prism(ox0 - 15, ox1 + 15, [Bk2, Fr2, (Fr2[0] - 2 * U[0], Fr2[1] - 2 * U[1]),
                                                                              (Bk2[0] - 2 * U[0], Bk2[1] - 2 * U[1])])})
    th = 0.3
    reference.append({'name': 'Flat cable to J311', 'shape': box(mJ - ins, band[0] + 0.3, zJ - th / 2, A - r, band[1] - 0.3, zJ + th / 2)})
    reference.append({'name': 'Flat cable to CON1', 'shape': box(mC - ins, band[0] + 0.3, zC - th / 2, A - r, band[1] - 0.3, zC + th / 2)})
    steps = 9
    for k in range(steps):
        a0, a1 = -math.pi / 2 + math.pi * k / steps, -math.pi / 2 + math.pi * (k + 1) / steps
        xa, xb = A - r + r * math.cos(a0), A - r + r * math.cos(a1)
        za, zb = (zJ + zC) / 2 + r * math.sin(a0), (zJ + zC) / 2 + r * math.sin(a1)
        reference.append({'name': 'Flat cable bend %d' % (k + 1),
                          'shape': box(min(xa, xb) - th / 2, band[0] + 0.3, min(za, zb) - th / 2, max(xa, xb) + th / 2, band[1] - 0.3,
                                       max(za, zb) + th / 2)})

    geo = {'W': W, 'H': H, 't': t, 'inner': [ix0, iy0, ix1, iy1], 'outer': [ox0, oy0, ox1, oy1], 'cut': list(cut), 'bezel': bez,
           'window': list(window), 'grow': z_front - z_pb - land, 'display': list(drect), 'glass': list(glass),
           'z': {'back': z_back, 'bp': z_bp, 'db': z_db, 'behind': z_db - dp['behind'], 'pf': z_pf, 'glass': z_glass,
                 'pb': z_pb, 'front': z_front},
           'cable': {'mJ': mJ, 'mC': mC, 'A': A, 'r': r, 'zJ': zJ, 'zC': zC, 'band': list(band), 'insert': ins,
                     'need': need, 'min': Lmin, 'max': Lmax},
           'fan': [fx0, fy0, fx1, fy1, fz0, fz1], 'r_out': r_out, 'r_in': r_in,
           'back_inner': [bix0, biy0, bix1, biy1], 'back_outer': [box0, boy0, box1, boy1], 'joint': z_j,
           'under_display': base['geometry']['under_display'] if base else z_dl}
    if flush:
        geo['flush'] = True
    if stand_geo:
        geo['stands'] = stand_geo
    plan = {
        'name': cfg['name'], 'title': cfg.get('title', cfg['name']),
        'made': datetime.date.today().isoformat(), 'board': os.path.basename(board_path), 'units': 'mm',
        'frame': 'the board\'s: x right and y up as the case is seen from the front (the board\'s parts side, KiCad\'s view), '
                 'z toward the viewer; origin at the board\'s left and bottom edges on its parts side',
        'board_size': [round(W, 3), round(H, 3), t], 'kicad_origin': [bx0, by1],
        'heights': {k: round(v, 3) for k, v in geo['z'].items()},
        'bodies': [front, back] + extra, 'reference': reference, 'features': features, 'geometry': geo,
        'report': report, 'problems': problems,
    }
    return plan, parts, below


# ---------------------------------------------------------------- the check drawing

def svg(plan, parts, below, cfg):
    g = plan['geometry']
    z = g['z']
    W, H, t = g['W'], g['H'], g['t']
    ix0, iy0, ix1, iy1 = g['inner']
    ox0, oy0, ox1, oy1 = g['outer']
    bez, win, cut = g['bezel'], g['window'], g['cut']
    f = plan['features']
    bi, bo = g['back_inner'], g['back_outer']
    bk = f.get('bracket')  # with another case's Back: the Bracket, its spacers, posts and catches
    flush, sg, tw = g.get('flush'), g.get('stands'), f.get('tower')  # the tabletop case
    fan_wall = f['fan'].get('wall')
    teal = '#0a8a8a'
    S = 3.6
    M = 30
    width = (bez[2] - bez[0]) * S * 2 + 3 * M
    out = []

    def esc(s):
        return s.replace('&', '&amp;').replace('<', '&lt;')

    def text(x, y, s, **kw):
        a = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
        out.append('<text x="%.1f" y="%.1f" %s>%s</text>' % (x, y, a, esc(s)))

    # ---- front and back views, side by side
    T = M + 30
    vh = (bez[3] - bez[1]) * S

    def view(x0px, mirror):
        def X(x):
            return x0px + ((bez[2] - x) if mirror else (x - bez[0])) * S

        def Y(y):
            return T + (bez[3] - y) * S

        def rect(r, **kw):
            a = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
            xa, xb = sorted((X(r[0]), X(r[2])))
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (xa, Y(r[3]), xb - xa, (r[3] - r[1]) * S, a))

        def circ(x, y, d, **kw):
            a = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" %s/>' % (X(x), Y(y), d / 2 * S, a))
        return X, Y, rect, circ

    # front
    X, Y, rect, circ = view(M, False)
    text(M, M + 8, 'From the front: the front plate and its window, the board behind it' if flush else
         'From the front: the bezel over the fascia, the case behind it', font_size='12', font_weight='bold')
    rect(bez, fill='#eef3fb', stroke='#333', rx='%.1f' % ((g['r_out'] if flush else 5) * S))
    if not flush:
        rect(cut, fill='none', stroke='#333', stroke_dasharray='6 3')
    rect(g['back_outer'], fill='none', stroke='#6a8a3a', stroke_width='1.2', stroke_dasharray='8 3')
    rect((0, 0, W, H), fill='#d9efd9', fill_opacity='0.6', stroke='#2a7a2a', stroke_dasharray='2 2')
    maxh = max(p['top'] for p in parts)
    for p in sorted(parts, key=lambda p: p['top']):
        if p['side'] != 'top':
            continue
        q = p['rect']
        gg = int(225 - 170 * min(p['top'], maxh) / maxh)
        rect(q, fill='rgb(%d,%d,%d)' % (gg, gg, gg), fill_opacity='0.5', stroke='#777', stroke_width='0.3')
    rect(g['display'], fill='none', stroke='#8a2be2', stroke_dasharray='5 3', stroke_width='1.2')
    rect(g['glass'], fill='none', stroke='#8a2be2', stroke_width='0.6')
    gw = g['grow']
    rect((win[0] - gw, win[1] - gw, win[2] + gw, win[3] + gw), fill='none', stroke='#555', stroke_width='0.6')
    rect(win, fill='white', fill_opacity='0.55', stroke='#111', stroke_width='1.2')
    c = g['cable']
    rect((c['mJ'] - c['insert'], c['band'][0], c['A'], c['band'][1]), fill='#c9a0f0', fill_opacity='0.7', stroke='#8a2be2')
    fa = g['fan']
    rect(fa[:4], fill='none', stroke='#1f5fbf', stroke_dasharray='5 3', stroke_width='1.5')
    no_screw = f.get('columns_no_screw', [])
    for cx, cy in f['columns']:
        if [cx, cy] in no_screw:
            circ(cx, cy, cfg['columns']['od'], fill='none', stroke='#a0601a', stroke_dasharray='2 2')
        else:
            circ(cx, cy, cfg['columns']['od'], fill='#f4c27a', stroke='#a0601a')
    for cx, cy in f['bosses']:
        circ(cx, cy, cfg['display_bosses']['od'], fill='#f4c27a', stroke='#a0601a')
    for cx, cy in f['screws']:
        circ(cx, cy, cfg['bezel']['screws']['head'], fill='#6aa0e0', stroke='#1f5fbf')
    biy1, boy1 = bi[3], bo[3]
    for n in f['notches']:  # the Back's
        a0, a1 = n['from'], n['to']
        q = (a0, bo[1], a1, bi[1]) if n['wall'] == 'bottom' else (a0, biy1, a1, boy1)
        rect(q, fill='#e04040')
    for vv in f['vents']:
        a = vv['at']
        q = {'bottom': (a - 1, bo[1], a + 1, bi[1]), 'top': (a - 1, biy1, a + 1, boy1),
             'right': (bi[2], a - 1, bo[2], a + 1), 'left': (bo[0], a - 1, bi[0], a + 1)}[vv['wall']]
        rect(q, fill='#40a040')
    if bk:  # behind the display
        ca = cfg['catches']
        rect(bk['rect'], fill='none', stroke=teal, stroke_width='1.2', stroke_dasharray='6 3')
        for x, y in bk['spacers']:
            circ(x, y, cfg['bracket']['spacer_od'], fill='none', stroke=teal)
        for x, y in bk['posts']:
            rect((x - ca['post_od'] / 2, y - ca['post_od'] / 2, bk['reach'], y + ca['post_od'] / 2), fill='none', stroke=teal,
                 stroke_dasharray='2 2')
        text(X(bk['rect'][0]) + 4, Y(bk['rect'][3]) + 12, 'Bracket, behind', fill=teal, font_size='9')
    text(X(win[0]) + 6, Y(win[3]) + 14, 'window %.1f x %.1f' % (win[2] - win[0], win[3] - win[1]), font_size='10')
    if fan_wall:
        text(X(fa[0]) + 2, Y(fa[3]) - 3, 'fan in the left wall', fill='#1f5fbf', font_size='9')
    else:
        text(X(fa[0]) + 2, Y(fa[3]) - 3, 'fan, behind', fill='#1f5fbf', font_size='9')
    text(X(c['mJ']) - 10, Y(c['band'][1]) - 3, 'flat cable', fill='#8a2be2', font_size='9')
    text(X(g['display'][0]) + 4, Y(g['display'][1]) - 4, 'display board', fill='#8a2be2', font_size='9')
    text(X(0) + 4, Y(0) + 12, 'board (parts toward you)', fill='#2a7a2a', font_size='9')
    if not flush:
        text(X(cut[0]), Y(cut[1]) + 12, 'fascia cutout %.1f x %.1f' % (cut[2] - cut[0], cut[3] - cut[1]), font_size='9')
    text(X(g['back_outer'][0]) + 4, Y(boy1) + 11, 'the Back\'s walls', fill='#6a8a3a', font_size='9')

    # back
    bx = M * 2 + (bez[2] - bez[0]) * S
    X, Y, rect, circ = view(bx, True)
    text(bx, M + 8, 'From the back: the back panel, the board behind it', font_size='12', font_weight='bold')
    rect(g['outer'], fill='none', stroke='#999', stroke_dasharray='6 3', rx='%.1f' % (g['r_out'] * S))
    rect(g['back_outer'], fill='#eef3fb', stroke='#333', rx='%.1f' % (g['r_out'] * S))
    rect((0, 0, W, H), fill='#d9efd9', fill_opacity='0.5', stroke='#2a7a2a', stroke_dasharray='2 2')
    for b in below:
        if b['side'] == 'bottom':
            rect(b['rect'], fill='#999', fill_opacity='0.6', stroke='#444')
            text(X(b['rect'][2]) + 3, Y(b['rect'][3]) + 12, b['ref'], font_size='9')
    for op in plan['bodies'][1]['ops']:
        sh = op['shape']
        if op['op'] == 'join' and sh['type'] == 'cyl':
            circ(sh['x'], sh['y'], sh['d'], fill='#f4c27a', stroke='#a0601a')
        elif op['op'] == 'cut' and sh['type'] == 'cyl' and sh['z0'] < z['back']:
            circ(sh['x'], sh['y'], sh['d'], fill='#6aa0e0', stroke='#1f5fbf', stroke_width='0.5')
        elif op['op'] == 'cut' and sh['type'] == 'box' and sh['z0'] < z['back']:
            rect((sh['x0'], sh['y0'], sh['x1'], sh['y1']), fill='#6aa0e0', stroke='none')
    rect(fa[:4], fill='none', stroke='#1f5fbf', stroke_dasharray='5 3', stroke_width='1.5')
    if fan_wall:
        text(X(fa[2]) - 4, Y(fa[3]) - 3, 'fan in the left wall, blowing in', fill='#1f5fbf', font_size='9', text_anchor='end')
    else:
        text(X(fa[2]) + 2, Y(fa[3]) - 3, 'fan under the panel, blowing in', fill='#1f5fbf', font_size='9')
    if sg:  # the stands' back supports, on the panel, and their pegs in the columns' counterbores
        for sx0, sx1 in sg['x']:
            rect((sx0, bo[1], sx1, sg['back_height']), fill=teal, fill_opacity='0.35', stroke=teal)
            text((X(sx0) + X(sx1)) / 2, Y(sg['back_height']) + 12, 'stand', fill=teal, font_size='9', text_anchor='middle')
        for cx, cy in sg['pegs']:
            circ(cx, cy, sg['peg_d'], fill=teal, stroke=teal)
    if not bk:
        text(X(g['outer'][0]) - 4, Y(g['outer'][3]) + 11, 'the Front (dashed): its top wall follows the display', fill='#777',
             font_size='9', text_anchor='end')
    else:
        text(X(g['outer'][2]) + 4, Y(g['outer'][3]) + 11, 'the Front (dashed), round the display', fill='#777', font_size='9')
        rect(bk['rect'], fill='none', stroke=teal, stroke_width='1.2', stroke_dasharray='6 3')
        text(X(bk['rect'][2]) + 4, Y(bk['rect'][1]) - 4, 'Bracket, beyond the panel', fill=teal, font_size='9')
        pd = cfg['catches']['post_od']
        for x, y in bk['posts']:
            rect((x - pd / 2, y - pd / 2, bk['reach'], y + pd / 2), fill=teal, fill_opacity='0.6', stroke=teal, rx='%.1f' % (pd / 2 * S))
            circ(x, y, cfg['catches']['hole'], fill='white', stroke=teal)
            text(X(x - pd / 2) + 3, Y(y) + 3, 'catch', fill=teal, font_size='9')
        for cx, cy in f['columns_no_screw']:
            text(X(cx) - 14, Y(cy) + 3, 'no screw', font_size='8', text_anchor='end')
    for p in f['posts']:
        text(X(p['x']) + 12, Y(p['y']) + 3, p['ref'], font_size='9')

    yy = T + vh + 40

    # ---- the side: the case cut through the flat cable, seen from below, the front up
    sS = 4.0
    sx0 = M

    def SX(x):
        return sx0 + (x - bez[0]) * sS

    def SZ(zz):
        return yy + 20 + (z['front'] + 2 - zz) * sS

    def srect(x0, z0, x1, z1, **kw):
        a = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (SX(x0), SZ(z1), (x1 - x0) * sS, (z1 - z0) * sS, a))

    text(M, yy + 10, 'The side, through the flat cable (seen from below, the display\'s face up)', font_size='12', font_weight='bold')
    if not flush:
        fas = cfg.get('fascia_drawn', 6.0)
        srect(bez[0], z['pb'] - fas, cut[0], z['pb'], fill='#e8dcc8', stroke='#a08060', stroke_dasharray='3 2')
        srect(cut[2], z['pb'] - fas, bez[2], z['pb'], fill='#e8dcc8', stroke='#a08060', stroke_dasharray='3 2')
        text(SX(bez[0]) + 2, SZ(z['pb'] - fas) + 12, 'fascia (%g mm drawn)' % fas, font_size='9', fill='#806040')
    srect(bez[0], z['pb'], bez[2], z['front'], fill='#b8c8e0', stroke='#333')
    srect(win[0], z['pb'] - 0.01, win[2], z['front'] + 0.01, fill='white', stroke='none')
    zj = g['joint']
    if tw and tw['y0'] <= sum(g['cable']['band']) / 2 <= tw['y1']:  # the section is through the fan's tower
        srect(ox0, zj, ix0, tw['z1'], fill='#d4e2b8', stroke='#333')
    else:
        srect(ox0, zj, ix0, z['pb'], fill='#b8c8e0', stroke='#333')
    srect(ix1, zj, ox1, z['pb'], fill='#b8c8e0', stroke='#333')
    srect(bo[0], z['back'], bi[0], zj, fill='#d4e2b8', stroke='#333')
    srect(bi[2], z['back'], bo[2], zj, fill='#d4e2b8', stroke='#333')
    srect(bo[0], z['back'], bo[2], z['bp'], fill='#d4e2b8', stroke='#333')
    lp = cfg['shell'].get('lip')
    if lp:  # the Front's wall cut back over the Back's lip, where they are in line
        lc, lt, lh = lp['clearance'], lp['thickness'], lp['height']
        if abs(ix0 - bi[0]) < 1e-6:
            srect(ix0 - lt - lc, zj - 0.05, ix0 + 0.05, zj + lh + lc, fill='white', stroke='none')
        if abs(ix1 - bi[2]) < 1e-6:
            srect(ix1 - 0.05, zj - 0.05, ix1 + lt + lc, zj + lh + lc, fill='white', stroke='none')
        srect(bi[0] - lt, zj, bi[0], zj + lh, fill='#d4e2b8', stroke='#333', stroke_width='0.5')
        srect(bi[2], zj, bi[2] + lt, zj + lh, fill='#d4e2b8', stroke='#333', stroke_width='0.5')
    if bk:  # the Bracket and its rib are cut; the posts, catches and spacers are beyond the cut
        ca, kr = cfg['catches'], bk['rect']
        pd = ca['post_od']
        srect(kr[0], bk['z'][0], kr[2], bk['z'][1], fill=teal, fill_opacity='0.5', stroke=teal)
        xc = bk['posts'][0][0]
        srect(xc - ca['rib'] / 2, zj - ca['rib_height'], xc + ca['rib'] / 2, zj, fill=teal, fill_opacity='0.5', stroke=teal)
        srect(xc - pd / 2, z['back'] + ca['preload'], xc + pd / 2, zj, fill='none', stroke=teal, stroke_dasharray='3 2')
        srect(xc - pd / 2, z['back'] - ca['thickness'], bk['reach'], z['back'], fill='none', stroke=teal, stroke_dasharray='3 2')
        so = cfg['bracket']['spacer_od']
        sx = bk['spacers'][0][0]
        srect(sx - so / 2, bk['z'][1], sx + so / 2, z['db'], fill='none', stroke=teal, stroke_dasharray='3 2')
        text(SX(kr[0]) + 2, SZ(z['back']) + 24, 'the Bracket, cut; its spacers, posts and catches (dashed) beyond the cut',
             fill=teal, font_size='9')
    d = g['display']
    srect(d[0], z['behind'], d[2], z['db'], fill='#e9d8f7', stroke='#8a2be2', stroke_dasharray='3 2')
    srect(d[0], z['db'], d[2], z['pf'], fill='#8a2be2', stroke='none')
    srect(g['glass'][0], z['pf'], g['glass'][2], z['glass'], fill='#c9a0f0', stroke='#8a2be2')
    srect(0, -t, W, 0, fill='#2a7a2a', stroke='none')
    for p in parts:
        q = p['rect']
        if p['side'] == 'top' and p['top'] >= 2:
            srect(q[0], 0, q[2], p['top'], fill='#999', fill_opacity='0.35', stroke='#555', stroke_width='0.3')
    for b in below:
        if b['side'] == 'bottom':
            srect(b['rect'][0], b['z0'], b['rect'][2], -t, fill='#999', fill_opacity='0.6', stroke='#444', stroke_width='0.4')
    srect(fa[0], fa[4], fa[2], fa[5], fill='none', stroke='#1f5fbf', stroke_width='1.5', stroke_dasharray='4 2')
    for p in f['posts']:
        srect(p['x'] - cfg['posts']['od'] / 2, z['bp'], p['x'] + cfg['posts']['od'] / 2, -t, fill='#f4c27a', stroke='#a0601a')
    zm = (c['zJ'] + c['zC']) / 2
    out.append('<path d="M %.1f %.1f L %.1f %.1f A %.1f %.1f 0 0 0 %.1f %.1f L %.1f %.1f" fill="none" stroke="#8a2be2" stroke-width="2"/>' % (
        SX(c['mJ'] - c['insert']), SZ(c['zJ']), SX(c['A'] - c['r']), SZ(c['zJ']), c['r'] * sS, c['r'] * sS,
        SX(c['A'] - c['r']), SZ(c['zC']), SX(c['mC'] - c['insert']), SZ(c['zC'])))
    text(SX(c['A']) + 4, SZ(zm) + 3, 'flat cable', fill='#8a2be2', font_size='9')
    for name, zz in (('bezel face', z['front']), ('glass', z['glass']), ('display back', z['db']), ('joint', zj),
                     ('parts side', 0.0), ('back panel', z['bp'])):
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#bbb" stroke-width="0.5"/>' % (
            SX(bez[2]) + 4, SZ(zz), SX(bez[2]) + 14, SZ(zz)))
        text(SX(bez[2]) + 16, SZ(zz) + 3, '%s %.1f' % (name, zz), font_size='9')
    yy = SZ(z['back'] - 2) + 30

    # ---- the tabletop case on its stands, seen from its left side
    if sg:
        U, Tw = sg['U'], sg['T']
        foot = sg['pts'][3]
        pS = 3.0

        def hv(p):  # along the table from the back feet, and height over it
            return (Tw[0] * (p[0] - foot[0]) + Tw[1] * (p[1] - foot[1]), U[0] * p[0] + U[1] * p[1] - sg['table'])

        oy0_, oy1_, boy1 = oy0, oy1, bo[3]
        corners = [(oy0_, z['back']), (oy1_, z['back']), (oy1_, z['front']), (oy0_, z['front'])] + [tuple(q) for q in sg['pts']]
        hs_ = [hv(p)[0] for p in corners]
        vs_ = [hv(p)[1] for p in corners]
        h0, vtop = min(hs_ + [0.0]) - 10, max(vs_) + 8
        px0, py0 = M, yy + 30

        def P_(p):
            h, v = hv(p)
            return px0 + (h - h0) * pS, py0 + (vtop - v) * pS

        def poly(pts, **kw):
            a = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
            out.append('<polygon points="%s" %s/>' % (' '.join('%.1f,%.1f' % P_(p) for p in pts), a))

        def yz_rect(y0, z0, y1, z1, **kw):
            poly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], **kw)

        text(M, yy + 10, 'On its stands, seen from the left: it leans back %g degrees, its face to the right' % sg['tilt'],
             font_size='12', font_weight='bold')
        hmax = max(hs_) + 10
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#806040" stroke-width="2"/>' % (
            px0, py0 + vtop * pS, px0 + (hmax - h0) * pS, py0 + vtop * pS))
        text(px0 + (hmax - h0) * pS + 6, py0 + vtop * pS + 4, 'table', fill='#806040', font_size='9')
        poly([tuple(q) for q in sg['pts']], fill=teal, fill_opacity='0.45', stroke=teal)
        if sg['hole']:
            poly([tuple(q) for q in sg['hole']], fill='white', stroke=teal)
        yz_rect(oy0_, z['back'], boy1, zj, fill='#d4e2b8', stroke='#333')
        yz_rect(oy0_, zj, oy1_, z['front'], fill='#b8c8e0', stroke='#333')
        if tw:
            yz_rect(tw['y0'], zj, tw['y1'], tw['z1'], fill='#d4e2b8', stroke='#333')
        for op in plan['bodies'][1]['ops']:
            sh = op['shape']
            if op['op'] == 'cut' and sh.get('what') == 'grille':
                yz_rect(sh['y0'], sh['z0'], sh['y1'], sh['z1'], fill='#6aa0e0', stroke='none')
            elif op['op'] == 'cut' and sh.get('what') == 'fan screw':
                hx, hy = P_((sh['y'], sh['z']))
                out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#6aa0e0" stroke="#1f5fbf" stroke-width="0.5"/>' % (
                    hx, hy, sh['d'] / 2 * pS))
        fa = g['fan']
        yz_rect(fa[1], fa[4], fa[3], fa[5], fill='none', stroke='#1f5fbf', stroke_width='1.2', stroke_dasharray='5 3')
        for cx, cy in sg['pegs'][:1]:
            yz_rect(cy - sg['peg_d'] / 2, z['back'], cy + sg['peg_d'] / 2, z['back'] + sg['peg_length'], fill='none', stroke=teal,
                    stroke_dasharray='2 2')
        # the screen, and the openings in the bottom wall, where the plugs hang down
        a, b2 = P_((win[1], z['front'])), P_((win[3], z['front']))
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="3"/>' % (a + b2))
        text((a[0] + b2[0]) / 2 + 10, (a[1] + b2[1]) / 2, 'the screen', font_size='9')
        seen = set()
        for n in f['notches']:
            if n['wall'] != 'bottom':
                continue
            z0n, z1n = n['bottom'], min(n['top'], zj)
            a, b2 = P_((oy0_, z0n)), P_((oy0_, z1n))
            out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e04040" stroke-width="4"/>' % (a + b2))
            key = (round(z0n, 1), round(z1n, 1))
            if key not in seen:
                seen.add(key)
                names = ', '.join(r for m in f['notches'] if m['wall'] == 'bottom' and (round(m['bottom'], 1), round(min(m['top'], zj), 1)) == key
                                  for r in m['refs']).replace('RPiPico301', 'the Pico\'s USB')
                corner = P_((oy0_, z['front']))
                text(corner[0] + 8, corner[1] + 12 + 11 * (len(seen) - 1), names + ' (red, in the bottom wall)', fill='#e04040',
                     font_size='9')
        strip = P_((oy1_, (z['back'] + zj) / 2))  # the open strip at the top, under the display
        text(strip[0] - 8, strip[1], 'LCC and J2 plugs go in here,', font_size='9', text_anchor='end')
        text(strip[0] - 8, strip[1] + 11, 'from behind, under the display', font_size='9', text_anchor='end')
        for p, right in (((oy0_, z['back']), False), ((oy1_, z['front']), True)):
            q = P_(p)
            out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#bbb" stroke-width="0.5" stroke-dasharray="2 2"/>' % (
                q[0], q[1], q[0], py0 + vtop * pS))
            text(q[0] + (4 if right else -4), q[1] - 3, '%.0f mm up' % hv(p)[1], font_size='8', fill='#777',
                 text_anchor='start' if right else 'end')
        dep = hv(tuple(sg['pts'][4]))[0]
        text(px0 + (0 - h0) * pS, py0 + vtop * pS + 14, 'a stand: %.0f mm along the table, %.0f tall, %.0f wide' % (
            dep, max(hv(tuple(q))[1] for q in sg['pts']), sg['x'][0][1] - sg['x'][0][0]), fill=teal, font_size='9')
        yy = py0 + vtop * pS + 34

    # ---- the walls, each seen from outside
    wS = 3.0
    for side in ('top', 'right', 'bottom', 'left'):
        along_x = side in ('top', 'bottom')
        lo, hi = (bez[0], bez[2]) if along_x else (bez[1], bez[3])
        flip = side in ('top', 'left')

        def A_(a):
            return M + ((hi - a) if flip else (a - lo)) * wS

        def Z(zz):
            return yy + 18 + (z['front'] - zz) * wS

        title = '%s wall, seen from outside' % side.capitalize()
        further = {'left': bo[0] - ox0, 'right': ox1 - bo[2], 'bottom': bo[1] - oy0, 'top': oy1 - bo[3]}[side]
        if tw and side == fan_wall:
            title += ': the fan\'s grille in the Back\'s wall (green), which rises to the front plate through a gap in the Front\'s (blue)'
        elif sg and side == 'bottom':
            title += ': the stands\' ledges (teal) under its ends'
        elif side == 'top':
            title += ': the Front\'s (blue) follows the display, the Back\'s (green) the board, %.1f mm further in' % further
        elif bk and further > 0.05:
            title += ': the Front\'s (blue) round the display, the Back\'s (green) %.1f mm further in' % further
            if side == 'left':
                title += ', the Bracket\'s posts and catches (teal) between them'
        elif bk:
            title += ': the Front\'s (blue) in line with the Back\'s (green), cut back over its lip'
        text(M, yy + 10, title, font_size='11', font_weight='bold')
        zj = g['joint']
        oa = (ox0, ox1) if along_x else (oy0, oy1)
        ob = (bo[0], bo[2]) if along_x else (bo[1], bo[3])

        def band(a, z0, z1, fill, extra=''):
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#333"%s/>' % (
                min(A_(a[0]), A_(a[1])), Z(z1), abs(A_(a[1]) - A_(a[0])), (z1 - z0) * wS, fill, extra))
        band(ob, z['back'], zj, '#d4e2b8')
        band(oa, zj, z['pb'], '#b8c8e0', ' fill-opacity="0.85"')
        band((lo, hi), z['pb'], z['front'], '#b8c8e0')
        ba = (0, W) if along_x else (0, H)
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#2a7a2a" fill-opacity="0.4"/>' % (
            min(A_(ba[0]), A_(ba[1])), Z(0), abs(A_(ba[1]) - A_(ba[0])), t * wS))
        bi = g['back_inner']
        for p in parts:
            q = p['rect']
            dd = {'left': q[0] - bi[0], 'right': bi[2] - q[2], 'bottom': q[1] - bi[1], 'top': bi[3] - q[3]}[side]
            if p['side'] != 'top' or dd > 14 or p['top'] < 3:
                continue
            a0, a1 = (q[0], q[2]) if along_x else (q[1], q[3])
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#999" fill-opacity="0.5" stroke="#444" stroke-width="0.4"/>' % (
                min(A_(a0), A_(a1)), Z(p['top']), abs(A_(a1) - A_(a0)), p['top'] * wS))
            text(min(A_(a0), A_(a1)) + 1, Z(p['top']) - 2, p['ref'], font_size='8')
        bo = g['back_outer']
        if tw and side == fan_wall:  # the Back's wall over the fan, up to the front plate
            band((tw['y0'], tw['y1']), zj, tw['z1'], '#d4e2b8')
        for op in plan['bodies'][1]['ops']:
            sh = op['shape']
            what = sh.get('what')
            if op['op'] != 'cut' or not what:
                continue
            if sh['type'] == 'cylx':
                if side == 'left' and sh['x0'] < bo[0] + 0.1:
                    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#6aa0e0" stroke="#1f5fbf" stroke-width="0.5"/>' % (
                        A_(sh['y']), Z(sh['z']), sh['d'] / 2 * wS))
                continue
            spans = {'bottom': sh['y0'] < bo[1] + 0.1, 'top': sh['y1'] > bo[3] - 0.1,
                     'left': sh['x0'] < bo[0] + 0.1, 'right': sh['x1'] > bo[2] - 0.1}[side]
            if not spans:
                continue
            a0, a1 = (sh['x0'], sh['x1']) if along_x else (sh['y0'], sh['y1'])
            z0, z1 = max(sh['z0'], z['back']), (sh['z1'] if what == 'grille' else min(sh['z1'], zj))
            col = {'opening': '#e04040', 'vent': '#40a040', 'grille': '#6aa0e0'}.get(what, '#ffffff')
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.6" stroke="%s" stroke-width="0.5"/>' % (
                min(A_(a0), A_(a1)), Z(z1), abs(A_(a1) - A_(a0)), (z1 - z0) * wS, col, '#888' if col == '#ffffff' else col))
        if bk and side == 'left':  # under the Front's left wall: the Bracket's posts, and the catches behind the Back's panel
            ca = cfg['catches']
            pd = ca['post_od']
            for x, y in bk['posts']:
                for z0, z1 in ((z['back'] + ca['preload'], zj), (z['back'] - ca['thickness'], z['back'])):
                    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.6" stroke="%s" '
                               'stroke-width="0.5"/>' % (min(A_(y - pd / 2), A_(y + pd / 2)), Z(z1), pd * wS, (z1 - z0) * wS,
                                                         teal, teal))
        if sg and side == 'bottom':  # the stands' ledges against it
            for sx0, sx1 in sg['x']:
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.45" stroke="%s"/>' % (
                    min(A_(sx0), A_(sx1)), Z(z['front']), abs(A_(sx1) - A_(sx0)), (z['front'] - z['back']) * wS, teal, teal))
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#333" stroke-width="1.2" stroke-dasharray="4 2"/>' % (
            min(A_(oa[0]), A_(oa[1])), Z(zj), max(A_(oa[0]), A_(oa[1])), Z(zj)))
        yy = Z(z['back'] - (cfg['catches']['thickness'] if bk and side == 'left' else 0.0)) + 16

    lines = []
    for line in plan['report'] + ['PROBLEM: ' + p for p in plan['problems']]:
        while len(line) > 150:
            k = line.rfind(' ', 0, 150)
            lines.append(line[:k])
            line = '    ' + line[k + 1:]
        lines.append(line)
    legend = ('Legend: grey board parts (darker = taller), purple the display and the flat cable, orange posts, columns and bosses, '
              'blue holes, slots and the fan, red wall openings (open at the joint), green vents. In the walls: '
              'blue the Front, green the Back, the dashed line the joint, white where the Back\'s top wall comes down under the display.')
    text(M, yy, legend, font_size='10')
    if bk:
        yy += 13
        text(M, yy, 'Teal the Bracket, its spacers, posts and catches; a dashed corner column takes no screw.', font_size='10')
    if sg:
        yy += 13
        text(M, yy, 'Teal the stands and their pegs; blue in the left wall the fan\'s grille and screw holes.', font_size='10')
    yy += 18
    for line in lines:
        text(M, yy, line, font_size='10')
        yy += 13
    head = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Arial" font-size="9">'
            % (width, yy + 10, width, yy + 10), '<rect width="100%" height="100%" fill="white"/>',
            '<text x="%d" y="18" font-size="14" font-weight="bold">%s</text>' % (M, esc(plan['title']))]
    return '\n'.join(head + out + ['</svg>'])


def main():
    cfg_path = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'case_settings_7in.json'))
    cfg_dir = os.path.dirname(cfg_path)
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    plan, parts, below = make_plan(cfg, cfg_dir)
    cfg = merged_settings(cfg, cfg_dir)[0]
    out_dir = os.path.join(cfg_dir, cfg['name'])
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'case_plan.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(plan, fh, indent=1)
        fh.write('\n')
    check = cfg.get('check_svg', 'case_check.svg')
    with open(os.path.join(cfg_dir, check), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(svg(plan, parts, below, cfg) + '\n')
    for line in plan['report']:
        print(line)
    for p in plan['problems']:
        print('PROBLEM:', p)
    n = sum(len(b['ops']) + 1 for b in plan['bodies'])
    print('Wrote %s (%d bodies, %d shapes) and %s' % (os.path.relpath(os.path.join(out_dir, 'case_plan.json'), cfg_dir),
                                                      len(plan['bodies']), n, check))
    return 1 if plan['problems'] else 0


if __name__ == '__main__':
    sys.exit(main())
