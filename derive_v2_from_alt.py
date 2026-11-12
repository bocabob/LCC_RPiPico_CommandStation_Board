# One-time derivation of RPiPico_CS_alt_v2 from RPiPico_CS_alt (2026-09-28).
#
#   py derive_v2_from_alt.py            refuses to overwrite an existing v2 schematic
#   py derive_v2_from_alt.py --force    re-derives from the alt board (loses GUI edits to
#                                       the root and RailCom sheets made since)
#   py generate_main_driver.py          then (re)generates the Main Track Driver sheet
#
# What it changes, relative to RPiPico_CS_alt:
#   Root sheet
#     - removes the main-track DRV8874 block (U104, its passives, power symbols, wires,
#       labels and junctions); R3/R6/R15 pull-downs, J1, and the MAIN_OUT1/KOUT labels stay
#     - adds a hierarchical sheet, "Main Track Driver" (MainDriver_DRV8701E.kicad_sch), whose
#       pins carry MAIN_ENABLE/PHASE/nSLEEP/nFAULT/CS; MAIN_OUT1 and KIN are global labels
#     - J1 (main track) MC 1,5 3.5 mm (8 A) -> MSTBA 2,5 5.08 mm (12 A)
#     - Q1 (reverse polarity) AO4407C (-30 V, SOIC-8) -> IPD90P04P4-05 (-40 V, 4.7 mOhm, DPAK)
#   RailComDetector sheet
#     - D5/D6 S5A (5 A rectifiers) -> SS10P4 (10 A Schottky, TO-277A): they carry the whole
#       main-track current outside the cutout
#   Project: renamed, the new sheet registered; PCB copied unchanged (update it from the
#   schematic in KiCad -- the alt board's PCB was only partly placed and not routed).
import json
import os
import re
import shutil
import sys
import uuid

from sexp_util import top_level_items, kind, prop, at, pts, lib_id, label_name

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "RPiPico_CS_alt")
OLD, NEW = "RPiPico_CS_alt", "RPiPico_CS_alt_v2"
ROOT_UUID = "0cbffc97-6856-4b34-94fa-39a0ff6f1c2b"        # kept from the alt board
MAIN_SHEET_UUID = "3d6b1f0a-58c2-4e7d-9a41-b2c9e0f7a513"  # the new Main Track Driver sheet
MAIN_SHEET_FILE = "MainDriver_DRV8701E.kicad_sch"
MAIN_SHEET_NAME = "Main Track Driver"
DATE = "2026-09-28"
KICAD_SYM = r"C:\Program Files\KiCad\9.0\share\kicad\symbols"

_ns = uuid.UUID("8f2b6a51-3c1e-4d7a-b9e0-5a4c2d1f0e93")
_n = [0]


def u():
    """Deterministic UUIDs, so re-running produces the same file."""
    _n[0] += 1
    return str(uuid.uuid5(_ns, f"derive-{_n[0]}"))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def assemble(item_texts):
    return "(kicad_sch\n\t" + "\n\t".join(item_texts) + "\n)\n"


def rename_project(text):
    return re.sub(r'\(project "%s"(?=\s)' % re.escape(OLD), f'(project "{NEW}"', text)


def set_prop(sym, name, value):
    new, n = re.subn(r'(\(property "%s" )"((?:[^"\\]|\\.)*)"' % re.escape(name),
                     lambda m: m.group(1) + '"' + value + '"', sym, count=1)
    assert n == 1, f"property {name} not found"
    return new


def drop_prop(sym, name):
    s = sym.find(f'(property "{name}"')
    if s < 0:
        return sym
    depth = 0
    for i in range(s, len(sym)):
        if sym[i] == "(":
            depth += 1
        elif sym[i] == ")":
            depth -= 1
            if depth == 0:
                j = i + 1
                break
    k = s
    while k > 0 and sym[k - 1] in " \t":
        k -= 1
    if k > 0 and sym[k - 1] == "\n":
        k -= 1
    return sym[:k] + sym[j:]


def add_hidden_prop(sym, name, value, x, y):
    block = (f'\t\t(property "{name}" "{value}"\n\t\t\t(at {x:g} {y:g} 0)\n\t\t\t(effects\n'
             f'\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t\t(hide yes)\n\t\t\t)\n\t\t)\n')
    i = sym.find('\t\t(pin "')
    assert i > 0
    return sym[:i] + block + sym[i:]


def replace_pins(sym, numbers):
    first = sym.find('\t\t(pin "')
    last = sym.find('\t\t(instances')
    assert 0 < first < last
    block = "".join(f'\t\t(pin "{n}"\n\t\t\t(uuid "{u()}")\n\t\t)\n' for n in numbers)
    return sym[:first] + block + sym[last:]


def set_lib_id(sym, new_id):
    new, n = re.subn(r'\(lib_id "[^"]+"\)', f'(lib_id "{new_id}")', sym, count=1)
    assert n == 1
    return new


def lib_children(lib_text):
    """Split the text of a (lib_symbols ...) item into its (symbol ...) children."""
    kids = []
    depth = 0
    start = None
    in_str = False
    i = 0
    while i < len(lib_text):
        c = lib_text[i]
        if in_str:
            if c == "\\":
                i += 2
                continue
            if c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "(":
            depth += 1
            if depth == 2:
                start = i
        elif c == ")":
            if depth == 2:
                kids.append(lib_text[start:i + 1])
            depth -= 1
        i += 1
    return kids


def lib_name(sym_text):
    return re.match(r'\(symbol "([^"]+)"', sym_text).group(1)


def rebuild_lib(lib_text, drop=(), add=()):
    kids = [k for k in lib_children(lib_text) if lib_name(k) not in drop] + list(add)
    kids.sort(key=lib_name)
    return "(lib_symbols\n\t\t" + "\n\t\t".join(kids) + "\n\t)"


def kicad_lib_symbol(lib, name, new_name=None):
    text = read(os.path.join(KICAD_SYM, f"{lib}.kicad_sym"))
    s = text.find(f'(symbol "{name}"')
    assert s >= 0, name
    depth = 0
    for i in range(s, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                break
    body = text[s:i + 1]
    return body.replace(f'(symbol "{name}"', f'(symbol "{new_name or lib + ":" + name}"', 1)


def wire(x1, y1, x2, y2):
    return (f'(wire\n\t\t(pts\n\t\t\t(xy {x1:g} {y1:g}) (xy {x2:g} {y2:g})\n\t\t)\n\t\t(stroke\n'
            f'\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{u()}")\n\t)')


def local_label(name, x, y, angle=0):
    just = "left bottom" if angle in (0, 90) else "right bottom"
    return (f'(label "{name}"\n\t\t(at {x:g} {y:g} {angle})\n\t\t(effects\n\t\t\t(font\n'
            f'\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify {just})\n\t\t)\n\t\t(uuid "{u()}")\n\t)')


def text_item(msg, x, y, size=1.27):
    msg = msg.replace('"', "'").replace("\n", "\\n")
    return (f'(text "{msg}"\n\t\t(exclude_from_sim no)\n\t\t(at {x:g} {y:g} 0)\n\t\t(effects\n'
            f'\t\t\t(font\n\t\t\t\t(size {size:g} {size:g})\n\t\t\t)\n\t\t\t(justify left top)\n\t\t)\n'
            f'\t\t(uuid "{u()}")\n\t)')


def close(a, b, tol=0.02):
    return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol


# ---------------------------------------------------------------------------------------
#  Root sheet
# ---------------------------------------------------------------------------------------
DELETE_REFS = {"U104", "C101", "C102", "C103", "C107", "C109", "R109", "R111", "C112",
               "#PWR0116", "#PWR0117", "#PWR0120", "#PWR0122", "#PWR0124", "#PWR0132", "#PWR0135"}


def in_main_block(x, y):
    return x < 97 and y < 95


KEEP_WIRES = [((80.01, 31.75), (81.28, 31.75)), ((80.01, 40.64), (81.28, 40.64)),
              ((80.01, 49.53), (81.28, 49.53)), ((88.9, 31.75), (90.17, 31.75)),
              ((88.9, 40.64), (90.17, 40.64)), ((88.9, 49.53), (90.17, 49.53)),
              ((72.39, 68.58), (74.93, 68.58))]           # KOUT -> J1 pin 2
KEEP_LABELS = [(80.01, 31.75), (80.01, 40.64), (80.01, 49.53)]   # R3/R6/R15 pull-downs
KEEP_GLOBALS = ["MAIN_OUT1", "KOUT"]

# The sheet symbol: pins on its right edge, each wired to a local label of the same name.
SHEET_X, SHEET_Y, SHEET_W, SHEET_H = 15.24, 25.4, 30.48, 25.4
SHEET_PINS = [("MAIN_ENABLE", "input", 30.48), ("MAIN_PHASE", "input", 33.02),
              ("MAIN_nSLEEP", "input", 35.56), ("MAIN_nFAULT", "output", 40.64),
              ("MAIN_CS", "output", 43.18)]


def sheet_symbol():
    right = SHEET_X + SHEET_W
    pins = "".join(
        f'\t\t(pin "{name}" {shape}\n\t\t\t(at {right:g} {y:g} 0)\n\t\t\t(uuid "{u()}")\n'
        f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n'
        f'\t\t\t\t(justify right)\n\t\t\t)\n\t\t)\n'
        for name, shape, y in SHEET_PINS)
    return (f'(sheet\n\t\t(at {SHEET_X:g} {SHEET_Y:g})\n\t\t(size {SHEET_W:g} {SHEET_H:g})\n'
            f'\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n'
            f'\t\t(fields_autoplaced yes)\n\t\t(stroke\n\t\t\t(width 0.1524)\n\t\t\t(type solid)\n\t\t)\n'
            f'\t\t(fill\n\t\t\t(color 0 0 0 0.0000)\n\t\t)\n\t\t(uuid "{MAIN_SHEET_UUID}")\n'
            f'\t\t(property "Sheetname" "{MAIN_SHEET_NAME}"\n\t\t\t(at {SHEET_X:g} {SHEET_Y - 0.7116:g} 0)\n'
            f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n'
            f'\t\t\t\t(justify left bottom)\n\t\t\t)\n\t\t)\n'
            f'\t\t(property "Sheetfile" "{MAIN_SHEET_FILE}"\n'
            f'\t\t\t(at {SHEET_X:g} {SHEET_Y + SHEET_H + 0.5846:g} 0)\n'
            f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n'
            f'\t\t\t\t(justify left top)\n\t\t\t)\n\t\t)\n'
            f'{pins}'
            f'\t\t(instances\n\t\t\t(project "{NEW}"\n\t\t\t\t(path "/{ROOT_UUID}"\n'
            f'\t\t\t\t\t(page "3")\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)')


ROOT_NOTE = ("DRV8701E + 4x CSD18532Q5B, 8 A continuous,\n"
             "chops at ~11.5 A (sheet 3). MAIN_OUT1 -> J1-1;\n"
             "KIN -> RailCom detector -> KOUT -> J1-2.\n"
             "Pull-downs R3/R6/R15 stay on this sheet.")
ROOT_NOTE_AT = (15.24, 55.88)

CS_NOTE = ("Main track current sense (v2): DRV8701E shunt\n"
           "amplifier, not IPROPI. MAIN_CS = 20 V/V x 10 mOhm\n"
           "= 0.2 V/A plus a 50-250 mV offset (firmware must\n"
           "zero it). Chop limit ~11.5 A typ (9.5-13 A).\n"
           "Details: Main Track Driver sheet, README.md.")
CS_NOTE_AT = (190.5, 139.7)


def derive_root():
    text = rename_project(read(os.path.join(SRC, f"{OLD}.kicad_sch")))
    items, _ = top_level_items(text)
    out = []
    removed = {"symbol": 0, "wire": 0, "label": 0, "global_label": 0, "junction": 0}
    q_pmos = kicad_lib_symbol("Transistor_FET", "Q_PMOS_GDS")
    for a, b in items:
        t = text[a:b]
        k = kind(t)
        if k == "title_block":
            t = ('(title_block\n\t\t(title "RPiPico_CS_alt_v2")\n\t\t(date "%s")\n\t\t(rev "v2-A")\n'
                 '\t\t(company "Bob Gamble")\n\t)' % DATE)
        elif k == "lib_symbols":
            t = rebuild_lib(t, drop={"Transistor_FET:IRF7404"}, add=[q_pmos])
        elif k == "symbol":
            ref = prop(t, "Reference")
            if ref in DELETE_REFS:
                removed["symbol"] += 1
                continue
            if ref == "J1":
                t = set_prop(t, "Value", "MSTBA 2,5/ 2-G-5,08")
                t = set_prop(t, "Footprint",
                             "Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal")
            elif ref == "Q1":
                t = set_lib_id(t, "Transistor_FET:Q_PMOS_GDS")
                t = replace_pins(t, ["1", "2", "3"])
                t = set_prop(t, "Value", "IPD90P04P4-05")
                t = set_prop(t, "Footprint", "Package_TO_SOT_SMD:TO-252-2")
                t = set_prop(t, "Datasheet", "https://www.infineon.com/dgdl/Infineon-IPD90P04P4_05-DS-v01_00-EN.pdf")
                t = set_prop(t, "Description",
                             "P-channel -40 V 4.7 mOhm reverse-polarity FET, DPAK (was AO4407C, -30 V SOIC-8)")
                t = set_prop(t, "LCSC Part #", "C536914")
        elif k == "wire":
            p = pts(t)
            if all(in_main_block(*q) for q in p):
                if not any((close(p[0], w[0]) and close(p[1], w[1])) or (close(p[0], w[1]) and close(p[1], w[0]))
                           for w in KEEP_WIRES):
                    removed["wire"] += 1
                    continue
        elif k == "label":
            pos = at(t)
            if in_main_block(*pos) and not any(close(pos, q) for q in KEEP_LABELS):
                removed["label"] += 1
                continue
        elif k == "global_label":
            pos = at(t)
            if in_main_block(*pos) and label_name(t) not in KEEP_GLOBALS:
                removed["global_label"] += 1
                continue
        elif k == "junction":
            if in_main_block(*at(t)):
                removed["junction"] += 1
                continue
        elif k == "text":
            name = label_name(t)
            if name == "DRV8874 Main":
                t = t.replace('"DRV8874 Main"', '"Main Track Driver (DRV8701E)"', 1)
            elif name and name.startswith("DRV8874 (max 6A) Current Sensing"):
                t = text_item(CS_NOTE, *CS_NOTE_AT)
        elif k == "sheet_instances":
            # new items go just before sheet_instances, where KiCad keeps its sheets
            out.append(wire(72.39, 66.04, 74.93, 66.04))   # MAIN_OUT1 label -> J1 pin 1
            out.append(sheet_symbol())
            for name, _shape, y in SHEET_PINS:
                x0 = SHEET_X + SHEET_W
                out.append(wire(x0, y, x0 + 5.08, y))
                out.append(local_label(name, x0 + 5.08, y, 0))
            out.append(text_item(ROOT_NOTE, *ROOT_NOTE_AT))
        out.append(t)
    print("root: removed", removed)
    assert removed == {"symbol": 16, "wire": 43, "label": 9, "global_label": 1, "junction": 8}, removed
    return assemble(out)


# ---------------------------------------------------------------------------------------
#  RailComDetector sheet
# ---------------------------------------------------------------------------------------
SCHOTTKY_NAME = f"{NEW}:D_Schottky_TO277A"


def schottky_symbol(old_1n5400):
    """SamacSys 1N5400 geometry (K at 0,0 / A at 15.24,0) so D5/D6 keep their wires, but
    renumbered for TO-277A (pads 1+2 anode, pad 3 = tab = cathode) and drawn as a Schottky."""
    s = old_1n5400.replace('(symbol "SamacSys_Parts:1N5400"', f'(symbol "{SCHOTTKY_NAME}"', 1)
    s = s.replace('(symbol "1N5400_1_1"', '(symbol "D_Schottky_TO277A_1_1"', 1)
    for name in ("Height", "Mouser Part Number", "Mouser Price/Stock"):
        s = drop_prop(s, name)
    s = set_prop(s, "Value", "SS10P4-M3/86A")
    s = set_prop(s, "Footprint", "Package_TO_SOT_SMD:TO-277A")
    s = set_prop(s, "Datasheet", "https://www.vishay.com/docs/88939/ss10p3.pdf")
    s = set_prop(s, "Description", "10 A 40 V Schottky, TO-277A: pads 1+2 anode, pad 3 (tab) cathode")
    s = set_prop(s, "Manufacturer_Name", "Vishay")
    s = set_prop(s, "Manufacturer_Part_Number", "SS10P4-M3/86A")
    # Schottky cathode bar
    bar_old = "(xy 5.08 2.54) (xy 5.08 -2.54)"
    assert s.count(bar_old) == 1
    s = s.replace(bar_old, "(xy 5.715 1.905) (xy 5.715 2.54) (xy 5.08 2.54) (xy 5.08 -2.54) "
                           "(xy 4.445 -2.54) (xy 4.445 -1.905)")
    # K: pin 1 -> 3; A: pin 2 -> 1, plus a hidden pin 2 stacked on it
    k = s.find('(name "K"')
    n = s.find('(number "1"', k)
    assert k > 0 and n > k
    s = s[:n] + '(number "3"' + s[n + len('(number "1"'):]
    a_at = s.find("(at 15.24 0 180)")
    start = s.rfind("(pin passive line", 0, a_at)
    end = balanced_end(s, start)
    a_pin = s[start:end]
    assert '(number "2"' in a_pin
    a1 = a_pin.replace('(number "2"', '(number "1"', 1)
    a2 = a_pin.replace("(length 2.54)", "(length 2.54)\n\t\t\t\t\t(hide yes)", 1)
    indent = s[s.rfind("\n", 0, start) + 1:start]
    return s[:start] + a1 + "\n" + indent + a2 + s[end:]


def balanced_end(s, start):
    depth = 0
    in_str = False
    i = start
    while i < len(s):
        c = s[i]
        if in_str:
            if c == "\\":
                i += 2
                continue
            if c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError("unbalanced")


def derive_railcom():
    text = rename_project(read(os.path.join(SRC, "RailComDetector.kicad_sch")))
    items, _ = top_level_items(text)
    old_sym = None
    for a, b in items:
        t = text[a:b]
        if kind(t) == "lib_symbols":
            old_sym = next(k for k in lib_children(t) if lib_name(k) == "SamacSys_Parts:1N5400")
    new_sym = schottky_symbol(old_sym)
    out = []
    swapped = 0
    for a, b in items:
        t = text[a:b]
        k = kind(t)
        if k == "title_block":
            t = ('(title_block\n\t\t(title "RailCom Detector")\n\t\t(date "%s")\n\t\t(rev "C")\n'
                 '\t\t(comment 1 "v2: D5/D6 SS10P4 10 A Schottky (were S5A) for the 8 A main track")\n\t)' % DATE)
        elif k == "lib_symbols":
            t = rebuild_lib(t, drop={"SamacSys_Parts:1N5400"}, add=[new_sym])
        elif k == "symbol" and prop(t, "Reference") in ("D5", "D6"):
            t = set_lib_id(t, SCHOTTKY_NAME)
            t = replace_pins(t, ["1", "2", "3"])
            for name in ("Height", "Mouser Part Number", "Mouser Price/Stock"):
                t = drop_prop(t, name)
            t = set_prop(t, "Value", "SS10P4-M3/86A")
            t = set_prop(t, "Footprint", "Package_TO_SOT_SMD:TO-277A")
            t = set_prop(t, "Datasheet", "https://www.vishay.com/docs/88939/ss10p3.pdf")
            t = set_prop(t, "Description", "10 A 40 V Schottky, TO-277A (was S5A)")
            t = set_prop(t, "Manufacturer_Name", "Vishay")
            t = set_prop(t, "Manufacturer_Part_Number", "SS10P4-M3/86A")
            x, y = at(t)
            t = add_hidden_prop(t, "LCSC Part #", "C968538", x, y)
            swapped += 1
        out.append(t)
    assert swapped == 2
    out.append(text_item(
        "v2: D5/D6 are SS10P4 (10 A, 40 V Schottky, TO-277A; tab = cathode = pad 3).\n"
        "They carry the whole main-track current outside the cutout: about\n"
        "0.45 V x 8 A = 3.6 W shared, ~1.8 W average per diode. Give each tab\n"
        "copper on both layers with vias. R4 now sees at most ~0.5 V (~0.15 W).",
        20.32, 25.4))
    return assemble(out)


# ---------------------------------------------------------------------------------------
def main():
    force = "--force" in sys.argv
    root_path = os.path.join(HERE, f"{NEW}.kicad_sch")
    if os.path.exists(root_path) and not force:
        sys.exit(f"{root_path} exists -- re-run with --force to re-derive it (GUI edits would be lost)")
    write(root_path, derive_root())
    write(os.path.join(HERE, "RailComDetector.kicad_sch"), derive_railcom())

    pro = json.loads(read(os.path.join(SRC, f"{OLD}.kicad_pro")))
    pro["meta"]["filename"] = f"{NEW}.kicad_pro"
    sheets = [s for s in pro.get("sheets", []) if s[0] != MAIN_SHEET_UUID]
    sheets.append([MAIN_SHEET_UUID, MAIN_SHEET_NAME])
    pro["sheets"] = sheets
    write(os.path.join(HERE, f"{NEW}.kicad_pro"), json.dumps(pro, indent=2) + "\n")

    prl_src = os.path.join(SRC, f"{OLD}.kicad_prl")
    if os.path.exists(prl_src):
        prl = json.loads(read(prl_src))
        prl.setdefault("meta", {})["filename"] = f"{NEW}.kicad_prl"
        write(os.path.join(HERE, f"{NEW}.kicad_prl"), json.dumps(prl, indent=2) + "\n")

    pcb = read(os.path.join(SRC, f"{OLD}.kicad_pcb"))
    pcb = pcb.replace(f'(title "{OLD}")', f'(title "{NEW}")')
    write(os.path.join(HERE, f"{NEW}.kicad_pcb"), pcb)
    shutil.copy2(os.path.join(SRC, "silkscreenvalues.py"), os.path.join(HERE, "silkscreenvalues.py"))
    print("derived", NEW, "from", OLD)


if __name__ == "__main__":
    main()
