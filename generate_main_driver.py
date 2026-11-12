# Generates MainDriver_DRV8701E.kicad_sch -- the RPiPico_CS_alt_v2 main-track power stage
# (DRV8701E gate driver + four external N-channel FETs), started 2026-09-28.
#
#   py generate_main_driver.py
#   kicad-cli sch erc RPiPico_CS_alt_v2.kicad_sch --severity-all
#
# Only this sheet is generated; the root and RailCom sheets came from derive_v2_from_alt.py
# and are edited in KiCad from then on. Re-running this script overwrites this sheet only.
#
# Like the other generated schematics in this family, connections go through short stubs and
# labels, not long wires, so no wire can cross an unrelated pin. Every symbol is placed at
# rotation 0: a pin at library offset (dx, dy) (Y up) lands at sheet (x + dx, y - dy) (Y down).
import os
import re
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = "RPiPico_CS_alt_v2"
ROOT_UUID = "0cbffc97-6856-4b34-94fa-39a0ff6f1c2b"
SHEET_UUID = "3d6b1f0a-58c2-4e7d-9a41-b2c9e0f7a513"   # the sheet symbol in the root
FILE_UUID = "6a1e9c3b-2f47-4d8a-8b15-0c7e4d2a9f61"
OUT = "MainDriver_DRV8701E.kicad_sch"
DATE = "2026-09-28"
KICAD = r"C:\Program Files\KiCad\9.0\share\kicad"

_ns = uuid.UUID("c41d7e2a-9b3f-4a61-8e05-7f2d9c1b6a48")
_n = [0]


def u():
    _n[0] += 1
    return str(uuid.uuid5(_ns, f"main-driver-{_n[0]}"))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def balanced(text, start):
    depth = 0
    in_str = False
    i = start
    while i < len(text):
        c = text[i]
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
                return text[start:i + 1]
        i += 1
    raise ValueError("unbalanced")


def lib_symbol(lib, name):
    text = read(os.path.join(KICAD, "symbols", f"{lib}.kicad_sym"))
    s = text.find(f'(symbol "{name}"')
    assert s >= 0, f"{lib}:{name}"
    body = balanced(text, s)
    assert "(extends" not in body, f"{lib}:{name} is derived; flatten it"
    return body.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)


def root_lib_symbol(name):
    text = read(os.path.join(HERE, f"{PROJECT}.kicad_sch"))
    s = text.find(f'(symbol "{name}"')
    assert s >= 0, name
    return balanced(text, s)


def set_sym_prop(sym, name, value):
    new, n = re.subn(r'(\(property "%s" )"((?:[^"\\]|\\.)*)"' % re.escape(name),
                     lambda m: m.group(1) + '"' + value + '"', sym, count=1)
    assert n == 1, name
    return new


def sym_prop(sym, name):
    m = re.search(r'\(property "%s" "((?:[^"\\]|\\.)*)"' % re.escape(name), sym)
    return m.group(1) if m else None


def csd18532q5b():
    """KiCad's CSD18532Q5B extends Q_NMOS_SSSGD_AvalancheRated; a schematic's symbol cache
    holds flattened symbols, so build it: the parent's graphics and pins, the child's fields."""
    lib = read(os.path.join(KICAD, "symbols", "Transistor_FET.kicad_sym"))
    child = balanced(lib, lib.find('(symbol "CSD18532Q5B"'))
    parent = balanced(lib, lib.find('(symbol "Q_NMOS_SSSGD_AvalancheRated"'))
    s = parent.replace('(symbol "Q_NMOS_SSSGD_AvalancheRated"', '(symbol "Transistor_FET:CSD18532Q5B"', 1)
    s = s.replace('(symbol "Q_NMOS_SSSGD_AvalancheRated_', '(symbol "CSD18532Q5B_')
    for field in ("Value", "Footprint", "Datasheet", "Description", "ki_keywords", "ki_fp_filters"):
        v = sym_prop(child, field)
        if v is not None and sym_prop(s, field) is not None:
            s = set_sym_prop(s, field, v)
    return s


# ---- the DRV8701E symbol -------------------------------------------------------------
# (number, name, electrical type, x, y, rotation) in library coordinates (Y up)
DRV_PINS = [
    ("14", "EN", "input", -15.24, 12.7, 0),
    ("15", "PH", "input", -15.24, 10.16, 0),
    ("13", "~{SLEEP}", "input", -15.24, 7.62, 0),
    ("9", "~{FAULT}", "open_collector", -15.24, 2.54, 0),
    ("10", "SNSOUT", "open_collector", -15.24, 0, 0),
    ("11", "SO", "output", -15.24, -2.54, 0),
    ("6", "VREF", "input", -15.24, -7.62, 0),
    ("12", "IDRIVE", "input", -15.24, -10.16, 0),
    ("7", "AVDD", "power_out", -15.24, -12.7, 0),
    ("8", "DVDD", "power_out", -15.24, -15.24, 0),
    ("17", "GH1", "output", 15.24, 12.7, 180),
    ("18", "SH1", "passive", 15.24, 10.16, 180),
    ("19", "GL1", "output", 15.24, 7.62, 180),
    ("24", "GH2", "output", 15.24, 2.54, 180),
    ("23", "SH2", "passive", 15.24, 0, 180),
    ("22", "GL2", "output", 15.24, -2.54, 180),
    ("21", "SP", "passive", 15.24, -7.62, 180),
    ("20", "SN", "passive", 15.24, -10.16, 180),
    ("1", "VM", "power_in", -7.62, 20.32, 270),
    ("2", "VCP", "passive", -2.54, 20.32, 270),
    ("3", "CPH", "passive", 2.54, 20.32, 270),
    ("4", "CPL", "passive", 7.62, 20.32, 270),
    ("5", "GND", "power_in", -5.08, -20.32, 90),
    ("16", "GND", "power_in", 0, -20.32, 90),
    ("25", "PAD", "power_in", 5.08, -20.32, 90),
]
DRV_FP = "Package_DFN_QFN:VQFN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm_ThermalVias"


def f127(extra=""):
    return f"(effects (font (size 1.27 1.27)){extra})"


def drv8701e_symbol():
    pins = "\n\t\t\t\t".join(
        f'(pin {t} line (at {x:g} {y:g} {r}) (length 2.54) (name "{name}" {f127()}) (number "{num}" {f127()}))'
        for num, name, t, x, y, r in DRV_PINS)
    return (
        f'(symbol "{PROJECT}:DRV8701E"\n\t\t\t(pin_names (offset 1.016))\n\t\t\t(exclude_from_sim no)\n'
        f'\t\t\t(in_bom yes)\n\t\t\t(on_board yes)\n'
        f'\t\t\t(property "Reference" "U" (at -12.7 21.59 0) {f127(" (justify left)")})\n'
        f'\t\t\t(property "Value" "DRV8701E" (at -12.7 -21.59 0) {f127(" (justify left)")})\n'
        f'\t\t\t(property "Footprint" "{DRV_FP}" (at 0 0 0) {f127(" (hide yes)")})\n'
        f'\t\t\t(property "Datasheet" "https://www.ti.com/lit/ds/symlink/drv8701.pdf" (at 0 0 0) {f127(" (hide yes)")})\n'
        f'\t\t\t(property "Description" "Brushed-DC full-bridge gate driver, PH/EN, 5.9-45 V, VQFN-24 (RGE)" (at 0 0 0) {f127(" (hide yes)")})\n'
        f'\t\t\t(property "ki_keywords" "H-bridge gate driver brushed DC DCC" (at 0 0 0) {f127(" (hide yes)")})\n'
        f'\t\t\t(symbol "DRV8701E_0_1"\n\t\t\t\t(rectangle (start -12.7 17.78) (end 12.7 -17.78) '
        f'(stroke (width 0.254) (type default)) (fill (type background)))\n\t\t\t)\n'
        f'\t\t\t(symbol "DRV8701E_1_1"\n\t\t\t\t{pins}\n\t\t\t)\n\t\t\t(embedded_fonts no)\n\t\t)')


# ---- library symbols used on this sheet ------------------------------------------------
LIB = {
    "R": ("Device:R_Small", lib_symbol("Device", "R_Small")),
    "C": ("Device:C_Small", lib_symbol("Device", "C_Small")),
    "CP": ("Device:C_Polarized_Small", lib_symbol("Device", "C_Polarized_Small")),
    "LED": ("Device:LED_Small", lib_symbol("Device", "LED_Small")),
    "BAT54S": ("Diode:BAT54S", lib_symbol("Diode", "BAT54S")),
    "HDR": ("Connector_Generic:Conn_02x03_Odd_Even", lib_symbol("Connector_Generic", "Conn_02x03_Odd_Even")),
    "TP": ("Connector:TestPoint", lib_symbol("Connector", "TestPoint")),
    "NT": ("Device:NetTie_2", lib_symbol("Device", "NetTie_2")),
    "GND": ("power:GND", lib_symbol("power", "GND")),
    "VM": ("_my:VM", root_lib_symbol("_my:VM")),
    "IOREF": ("_my:IOREF", root_lib_symbol("_my:IOREF")),
    "NMOS": ("Transistor_FET:CSD18532Q5B", csd18532q5b()),
    "DRV": (f"{PROJECT}:DRV8701E", drv8701e_symbol()),
}

# pin offsets (library coordinates, Y up) by symbol kind
PINS = {
    "R": {"1": (0, 2.54), "2": (0, -2.54)},
    "C": {"1": (0, 2.54), "2": (0, -2.54)},
    "CP": {"1": (0, 2.54), "2": (0, -2.54)},
    "LED": {"1": (-2.54, 0), "2": (2.54, 0)},                 # 1 = K, 2 = A
    "BAT54S": {"1": (-7.62, 0), "2": (7.62, 0), "3": (0, -5.08)},   # 1 = A, 2 = K, 3 = common
    "HDR": {"1": (-5.08, 2.54), "3": (-5.08, 0), "5": (-5.08, -2.54),
            "2": (7.62, 2.54), "4": (7.62, 0), "6": (7.62, -2.54)},
    "TP": {"1": (0, 0)},
    "NT": {"1": (-2.54, 0), "2": (2.54, 0)},
    "GND": {"1": (0, 0)}, "VM": {"1": (0, 0)}, "IOREF": {"1": (0, 0)},
    "NMOS": {"4": (-5.08, 0), "5": (2.54, 5.08), "1": (2.54, -5.08), "2": (2.54, -5.08), "3": (2.54, -5.08)},
    "DRV": {num: (x, y) for num, _n, _t, x, y, _r in DRV_PINS},
}
DRV_BY_NAME = {name if name not in ("GND",) else f"GND{num}": num for num, name, *_ in DRV_PINS}

FOOTPRINTS_USED = set()
items = []
_pwr = [0]


def prop_block(name, value, x, y, hide=False, justify=None):
    extra = ""
    if justify and justify != "center":        # KiCad centres a field when justify is absent
        extra += f" (justify {justify})"
    if hide:
        extra += " (hide yes)"
    return f'\t\t(property "{name}" "{value}" (at {x:g} {y:g} 0) {f127(extra)})\n'


def place(kind, ref, value, x, y, footprint="", datasheet="~", description="", lcsc=None,
          ref_at=None, val_at=None, hide_value=False, dnp=False, in_bom=True, on_board=True,
          ref_just="left", val_just="left"):
    lib_id, _ = LIB[kind]
    if footprint:
        FOOTPRINTS_USED.add(footprint)
    rx, ry = ref_at if ref_at else (x + 2.54, y - 1.27)
    vx, vy = val_at if val_at else (x + 2.54, y + 1.27)
    hide_ref = ref.startswith("#")
    body = (f'(symbol\n\t\t(lib_id "{lib_id}")\n\t\t(at {x:g} {y:g} 0)\n\t\t(unit 1)\n'
            f'\t\t(exclude_from_sim no)\n\t\t(in_bom {"yes" if in_bom else "no"})\n'
            f'\t\t(on_board {"yes" if on_board else "no"})\n\t\t(dnp {"yes" if dnp else "no"})\n'
            f'\t\t(uuid "{u()}")\n')
    body += prop_block("Reference", ref, rx, ry, hide=hide_ref, justify=None if hide_ref else ref_just)
    body += prop_block("Value", value, vx, vy, hide=hide_value, justify=val_just)
    body += prop_block("Footprint", footprint, x, y, hide=True)
    body += prop_block("Datasheet", datasheet, x, y, hide=True)
    body += prop_block("Description", description, x, y, hide=True)
    if lcsc:
        body += prop_block("LCSC Part #", lcsc, x, y, hide=True)
    for num in PINS[kind]:
        body += f'\t\t(pin "{num}" (uuid "{u()}"))\n'
    body += (f'\t\t(instances\n\t\t\t(project "{PROJECT}"\n\t\t\t\t(path "/{ROOT_UUID}/{SHEET_UUID}"\n'
             f'\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)')
    items.append(body)
    return {num: (x + dx, y - dy) for num, (dx, dy) in PINS[kind].items()}


def wire(p, q):
    (x1, y1), (x2, y2) = p, q
    if abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6:
        return
    items.append(f'(wire (pts (xy {x1:g} {y1:g}) (xy {x2:g} {y2:g})) (stroke (width 0) (type default)) (uuid "{u()}"))')


def junction(p):
    items.append(f'(junction (at {p[0]:g} {p[1]:g}) (diameter 0) (color 0 0 0 0) (uuid "{u()}"))')


STEP = {"L": (-1, 0), "R": (1, 0), "U": (0, -1), "D": (0, 1)}   # sheet coordinates, Y down


def stub(p, direction, length=2.54):
    dx, dy = STEP[direction]
    q = (p[0] + dx * length, p[1] + dy * length)
    wire(p, q)
    return q


ANGLE = {"R": 0, "U": 90, "L": 180, "D": 270}


def label(name, p, side="R"):
    a = ANGLE[side]
    just = "left bottom" if side in ("R", "U") else "right bottom"
    items.append(f'(label "{name}" (at {p[0]:g} {p[1]:g} {a}) {f127(f" (justify {just})")} (uuid "{u()}"))')


def hlabel(name, shape, p, side="R"):
    a = ANGLE[side]
    just = "left" if side in ("R", "U") else "right"
    items.append(f'(hierarchical_label "{name}" (shape {shape}) (at {p[0]:g} {p[1]:g} {a}) '
                 f'{f127(f" (justify {just})")} (uuid "{u()}"))')


def glabel(name, p, side="R", shape="output"):
    a = ANGLE[side]
    just = "left" if side in ("R", "U") else "right"
    items.append(f'(global_label "{name}" (shape {shape}) (at {p[0]:g} {p[1]:g} {a}) (fields_autoplaced yes) '
                 f'{f127(f" (justify {just})")} (uuid "{u()}") '
                 f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {p[0]:g} {p[1]:g} 0) '
                 f'{f127(f" (justify {just}) (hide yes)")}))')


def power(kind, p):
    _pwr[0] += 1
    ref = f"#PWR{200 + _pwr[0]:04d}"
    below = kind == "GND"
    place(kind, ref, {"GND": "GND", "VM": "VM", "IOREF": "IOREF"}[kind], p[0], p[1],
          val_at=(p[0], p[1] + (3.81 if below else -3.81)), val_just="center")


def note(msg, x, y, size=1.27):
    msg = msg.replace('"', "'").replace("\n", "\\n")
    items.append(f'(text "{msg}" (exclude_from_sim no) (at {x:g} {y:g} 0) '
                 f'(effects (font (size {size:g} {size:g})) (justify left top)) (uuid "{u()}"))')


def to_power(p, direction, kind, length=2.54):
    power(kind, stub(p, direction, length))


def to_label(p, direction, name, side=None, length=2.54):
    label(name, stub(p, direction, length), side or direction)


# ======================================================================================
FP_0805_C = "Capacitor_SMD:C_0805_2012Metric"
FP_1206_C = "Capacitor_SMD:C_1206_3216Metric"
FP_0805_R = "Resistor_SMD:R_0805_2012Metric"
FP_1206_R = "Resistor_SMD:R_1206_3216Metric"
FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"

note("Main Track Driver: DRV8701E gate driver + 4x CSD18532Q5B (60 V, 2.5 mOhm) -- replaces the "
     "main-track DRV8874 of RPiPico_CS_alt", 15.24, 12.7, size=2)

# ---- U201 ------------------------------------------------------------------------------
UX, UY = 114.3, 99.06
u201 = place("DRV", "U201", "DRV8701ERGER", UX, UY, footprint=DRV_FP,
             datasheet="https://www.ti.com/lit/ds/symlink/drv8701.pdf",
             description="Full-bridge gate driver, PH/EN interface; EP (pin 25) to GND with vias",
             lcsc="C90964", ref_at=(UX + 13.97, UY - 19.05), val_at=(UX + 13.97, UY + 19.05))
P = lambda name: u201[DRV_BY_NAME[name]]
# SNSOUT (low while U201 chops) shares MAIN_nFAULT with nFAULT, both open drain. While U201 chops,
# the current through R201 -- and so MAIN_CS -- drops to nothing for each 25 us brake, so a short the
# chopper holds would read as a small current; the firmware's "nFAULT low for half the readings"
# rule sees the chopping instead. There is no free pin on IO2/IO3 for SNSOUT on its own.
for name, net, shape in (("EN", "MAIN_ENABLE", "input"), ("PH", "MAIN_PHASE", "input"),
                         ("~{SLEEP}", "MAIN_nSLEEP", "input"), ("~{FAULT}", "MAIN_nFAULT", "output"),
                         ("SNSOUT", "MAIN_nFAULT", "output")):
    hlabel(net, shape, stub(P(name), "L", 7.62), "L")
for name, net in (("SO", "SO"), ("VREF", "VREF"), ("IDRIVE", "IDRIVE"),
                  ("AVDD", "AVDD"), ("DVDD", "DVDD")):
    label(net, stub(P(name), "L", 7.62), "L")
for name, net in (("GH1", "GH1"), ("GL1", "GL1"), ("GH2", "GH2"), ("GL2", "GL2"), ("SP", "SP"), ("SN", "SN")):
    label(net, stub(P(name), "R", 7.62), "R")
glabel("MAIN_OUT1", stub(P("SH1"), "R", 7.62), "R")
glabel("KIN", stub(P("SH2"), "R", 7.62), "R")
to_power(P("VM"), "U", "VM", 5.08)
for name in ("VCP", "CPH", "CPL"):
    to_label(P(name), "U", name, "U", 5.08)
for name in ("GND5", "GND16", "PAD"):
    to_power(P(name), "D", "GND")

# ---- supply bypass and charge pump (top left) --------------------------------------------
note("Place each at its U201 pin: C201+C202 VM bypass, C203 VCP-VM,\n"
     "C204 CPH-CPL (VM-rated), C205 AVDD, C206 DVDD.", 20.32, 22.86)
X0, Y0 = 25.4, 40.64
c = place("C", "C201", "100n 50V", X0, Y0, FP_0805_C, description="VM bypass at U201 pin 1 (X7R)")
to_power(c["1"], "U", "VM"); to_power(c["2"], "D", "GND")
c = place("C", "C202", "10u 50V", X0 + 12.7, Y0, FP_1206_C, description="VM local bulk at U201 (X7R)")
to_power(c["1"], "U", "VM"); to_power(c["2"], "D", "GND")
c = place("C", "C203", "1u 25V", X0 + 25.4, Y0, FP_0805_C, description="charge pump VCP-VM (datasheet: 1 uF 16 V)")
to_power(c["1"], "U", "VM"); to_label(c["2"], "D", "VCP", "R")
c = place("C", "C204", "100n 50V", X0 + 38.1, Y0, FP_0805_C, description="charge pump flying cap CPH-CPL, rated for VM (X7R)")
to_label(c["1"], "U", "CPH", "R"); to_label(c["2"], "D", "CPL", "R")
c = place("C", "C205", "1u 10V", X0 + 50.8, Y0, FP_0805_C, description="AVDD (4.8 V LDO) bypass")
to_label(c["1"], "U", "AVDD", "R"); to_power(c["2"], "D", "GND")
c = place("C", "C206", "1u 10V", X0 + 63.5, Y0, FP_0805_C, description="DVDD (3.3 V LDO) bypass")
to_label(c["1"], "U", "DVDD", "R"); to_power(c["2"], "D", "GND")

note("Current limit: ICHOP = (VREF - VOFF) / (20 V/V x R201), VREF = 2.40 V from IOREF (R202/R203),\n"
     "= (2.40 V - 0.05 V) / 0.2 V/A = 11.75 A typ, 9.5-13.7 A worst case (VOFF 0-250 mV, gain 18-22).\n"
     "Chopping brakes the bridge for 25 us. SNSOUT and nFAULT share MAIN_nFAULT (both open drain),\n"
     "so sustained chopping trips the firmware's 'nFAULT low for half the readings' rule; D201 lights.\n"
     "MAIN_CS = 0.2 V/A + VOFF: the firmware measures VOFF in each RailCom cutout (bridge braked).\n"
     "Hard-short backstops: VDS OCP (0.8-1 V across any FET), VSP OCP (0.8-1 V on R201), after 4.5 us.",
     106.68, 22.86)

# ---- nFAULT pull-up and the current-limit LED ---------------------------------------------
r = place("R", "R207", "47k", 25.4, 66.04, FP_0805_R, description="nFAULT pull-up (open drain, >= 10k)")
to_power(r["1"], "U", "IOREF")
hlabel("MAIN_nFAULT", "output", stub(r["2"], "D"), "R")
r = place("R", "R208", "1k", 68.58, 68.58, FP_0805_R, description="current-limit LED, ~1.3 mA from IOREF")
to_power(r["1"], "U", "IOREF")
d = place("LED", "D201", "RED", 60.96, 76.2, "LED_SMD:LED_0805_2012Metric",
          description="lit while U201 limits the current (SNSOUT) or reports a fault (nFAULT)",
          ref_at=(60.96, 73.66), val_at=(60.96, 80.01), ref_just="center", val_just="center")
wire(r["2"], (68.58, 76.2)); wire((68.58, 76.2), d["2"])
hlabel("MAIN_nFAULT", "output", stub(d["1"], "L"), "L")
tp = place("TP", "TP204", "nFAULT", 78.74, 76.2, FP_TP, in_bom=False, hide_value=True,
           description="scope: nFAULT / SNSOUT (current limiting)")
hlabel("MAIN_nFAULT", "output", stub(tp["1"], "D"), "R")

# ---- VREF divider -------------------------------------------------------------------------
r1 = place("R", "R202", "3.74k 1%", 25.4, 93.98, FP_0805_R,
           description="VREF divider top, from IOREF: ratiometric with the Pico's ADC (AVDD is 4.4-5.2 V)")
to_power(r1["1"], "U", "IOREF")
r2 = place("R", "R203", "10k 1%", 25.4, 104.14, FP_0805_R, description="VREF divider bottom: VREF = 2.40 V")
wire(r1["2"], (25.4, 99.06)); wire((25.4, 99.06), r2["1"])
label("VREF", (25.4, 99.06), "L")
to_power(r2["2"], "D", "GND")
c = place("C", "C207", "100n", 38.1, 101.6, FP_0805_C, description="VREF filter")
to_label(c["1"], "U", "VREF", "R"); to_power(c["2"], "D", "GND")
tp = place("TP", "TP205", "VREF", 50.8, 96.52, FP_TP, in_bom=False, hide_value=True)
to_label(tp["1"], "D", "VREF", "R")

# ---- current sense output -> MAIN_CS -------------------------------------------------------
r = place("R", "R209", "2.2k", 25.4, 127, FP_0805_R,
          description="SO series resistor: SO allows <= 1 nF directly; with C211 tau = 48 us")
to_label(r["1"], "U", "SO", "R")
hlabel("MAIN_CS", "output", stub(r["2"], "D"), "R")
c = place("C", "C211", "22n", 58.42, 134.62, FP_0805_C, description="MAIN_CS filter (tau 48 us with R209)")
hlabel("MAIN_CS", "output", stub(c["1"], "U"), "R")
to_power(c["2"], "D", "GND")
d = place("BAT54S", "D202", "BAT54S", 35.56, 147.32, "Package_TO_SOT_SMD:SOT-23", lcsc="C19726",
          description="clamps MAIN_CS to 0..3.3 V: SO can reach AVDD (4.8 V) in a hard short",
          ref_at=(35.56, 142.24), val_at=(35.56, 144.78), ref_just="center", val_just="center")
to_power(d["1"], "L", "GND")
to_power(d["2"], "R", "IOREF")
hlabel("MAIN_CS", "output", stub(d["3"], "D"), "R")
tp = place("TP", "TP203", "MAIN_CS", 73.66, 149.86, FP_TP, in_bom=False, hide_value=True)
hlabel("MAIN_CS", "output", stub(tp["1"], "D"), "R")

# ---- IDRIVE selection ---------------------------------------------------------------------
j = place("HDR", "J201", "IDRIVE", 40.64, 172.72, "Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical",
          description="gate-drive current select: one jumper, or none", ref_at=(41.91, 166.37),
          val_at=(41.91, 179.07), ref_just="center", val_just="center")
for pin in ("1", "3", "5"):
    to_label(j[pin], "L", "IDRIVE", "L")
for pin, net in (("2", "IDR_33K"), ("4", "IDR_200K"), ("6", "IDR_68K")):
    to_label(j[pin], "R", net, "R")
r = place("R", "R204", "33k", 68.58, 172.72, FP_0805_R, description="IDRIVE 33k to GND: 12.5 mA source / 25 mA sink")
to_label(r["1"], "U", "IDR_33K", "R"); to_power(r["2"], "D", "GND")
r = place("R", "R205", "200k", 83.82, 172.72, FP_0805_R, description="IDRIVE 200k to GND: 25 mA source / 50 mA sink")
to_label(r["1"], "U", "IDR_200K", "R"); to_power(r["2"], "D", "GND")
r = place("R", "R206", "68k", 99.06, 172.72, FP_0805_R, description="IDRIVE 68k to AVDD: 150 mA source / 300 mA sink")
to_label(r["1"], "U", "AVDD", "R"); to_label(r["2"], "D", "IDR_68K", "R")
note("J201 sets the gate-drive current, and so the edge time with CSD18532Q5B (Qgd 6.9 nC):\n"
     "  1-2  33k to GND        12.5 mA   ~550 ns\n"
     "  3-4  200k to GND       25 mA     ~280 ns   <- start here\n"
     "  5-6  68k to AVDD       150 mA    ~45 ns\n"
     "  no jumper (Hi-Z)       100 mA    ~70 ns\n"
     "Never tie IDRIVE straight to GND (6 mA): the FETs would still be in the Miller plateau\n"
     "when VDS monitoring starts (tDRIVE 2.5 us) and U201 would report overcurrent.", 35.56, 184.15)

# ---- the H-bridge ---------------------------------------------------------------------------
FET_DESC = "60 V 2.5 mOhm N-FET, SON 5x6 (alt: BSC034N06NS, C534325, same footprint)"


def fet(ref, x, y):
    return place("NMOS", ref, "CSD18532Q5B", x, y, "Package_TO_SOT_SMD:TDSON-8-1",
                 datasheet="https://www.ti.com/lit/ds/symlink/csd18532q5b.pdf",
                 description=FET_DESC, lcsc="C882766", ref_at=(x + 5.08, y - 1.27), val_at=(x + 5.08, y + 1.27))


def half_bridge(hs_ref, ls_ref, x, gh, gl, out_net):
    hs = fet(hs_ref, x, 73.66)
    ls = fet(ls_ref, x, 93.98)
    to_label(hs["4"], "L", gh, "L")
    to_label(ls["4"], "L", gl, "L")
    to_power(hs["5"], "U", "VM")
    mid = (hs["1"][0], 83.82)
    wire(hs["1"], mid); wire(mid, ls["5"]); junction(mid)
    tap = (mid[0] + 7.62, mid[1])
    wire(mid, tap)
    glabel(out_net, tap, "R")
    return stub(ls["1"], "D")          # low-side source -> the SP bus


sp_left = half_bridge("Q201", "Q202", 170.18, "GH1", "GL1", "MAIN_OUT1")
sp_right = half_bridge("Q203", "Q204", 210.82, "GH2", "GL2", "KIN")
sp_mid = (193.04, sp_left[1])
wire(sp_left, sp_mid); wire(sp_mid, sp_right); junction(sp_mid)
label("SP", sp_left, "L")
rs = place("R", "R201", "10m 3W 1%", 193.04, 106.68, "Resistor_SMD:R_2512_6332Metric",
           datasheet="https://www.bourns.com/docs/Product-Datasheets/cra.pdf",
           description="current sense, Bourns CRA2512-FZ-R010ELF: 0.64 W at 8 A, 1.3 W at 11.5 A",
           lcsc="C840621")
wire(sp_mid, rs["1"])
to_power(rs["2"], "D", "GND")
nt = place("NT", "NT201", "NetTie_2", 193.04, 124.46, "NetTie:NetTie-2_SMD_Pad0.5mm", in_bom=False,
           description="SN Kelvin connection: place at R201's GND pad", ref_at=(193.04, 121.92),
           hide_value=True, ref_just="center")
to_label(nt["1"], "L", "SN", "L")
to_power(nt["2"], "R", "GND")

# bulk capacitance at the bridge
for ref, value, x, kind, fp, lcsc, desc in (
        ("C208", "10u 50V", 228.6, "C", FP_1206_C, None, "bridge HF bulk, at Q201/Q202 (X7R)"),
        ("C209", "10u 50V", 241.3, "C", FP_1206_C, None, "bridge HF bulk, at Q203/Q204 (X7R)"),
        ("C210", "220u 50V", 254.0, "CP", "Capacitor_SMD:CP_Elec_10x10.5", "C88818",
         "bridge bulk, Rubycon 50TZV220M10X10.5")):
    c = place(kind, ref, value, x, 60.96, fp, description=desc, lcsc=lcsc)
    to_power(c["1"], "U", "VM"); to_power(c["2"], "D", "GND")

# snubbers: footprints only, fitted if the A/B test shows ringing
for rref, cref, x, net in (("R210", "C212", 233.68, "MAIN_OUT1"), ("R211", "C213", 251.46, "KIN")):
    r = place("R", rref, "2.2", x, 99.06, FP_1206_R, dnp=True, description="optional RC snubber (DNP)")
    glabel(net, stub(r["1"], "U"), "R")
    c = place("C", cref, "2.2n 100V", x, 106.68, FP_0805_C, dnp=True, description="optional RC snubber (DNP)")
    wire(r["2"], c["1"])
    to_power(c["2"], "D", "GND")

# test points for the bench comparison
for ref, x, net in (("TP201", 170.18, "MAIN_OUT1"), ("TP202", 200.66, "KIN")):
    tp = place("TP", ref, net, x, 134.62, FP_TP, in_bom=False, hide_value=True, description="scope: track edge")
    glabel(net, stub(tp["1"], "D"), "R")
tp = place("TP", "TP206", "GND", 231.14, 134.62, FP_TP, in_bom=False, hide_value=True, description="scope ground")
to_power(tp["1"], "D", "GND")

note("Layout: keep each half-bridge loop (C208/C209 -> high side -> low side -> R201) tight.\n"
     "Route SP and SN as Kelvin traces from R201's pads (NT201 is the SN tie at the GND pad).\n"
     "Size SH1/SH2, VM, GND and the track path for 12 A; FET drain tabs on copper pours with\n"
     "vias (RthJA 40 C/W on 1 in2 of 2 oz). U201's EP to GND with vias.\n"
     "R210/C212, R211/C213 are DNP: fit only if the bench shows ringing (start 2.2 ohm + 2.2 nF).",
     152.4, 147.32)


# ======================================================================================
def check_footprints():
    missing = []
    for fp in sorted(FOOTPRINTS_USED):
        lib, name = fp.split(":", 1)
        if not os.path.exists(os.path.join(KICAD, "footprints", f"{lib}.pretty", f"{name}.kicad_mod")):
            missing.append(fp)
    assert not missing, f"footprints not in the KiCad library: {missing}"
    qfn = read(os.path.join(KICAD, "footprints", "Package_DFN_QFN.pretty", DRV_FP.split(":")[1] + ".kicad_mod"))
    assert '(pad "25"' in qfn, "DRV8701E exposed pad must be pad 25"


def write_sheet():
    libs = "\n\t\t".join(sym for _, sym in sorted(LIB.values()))
    text = (f'(kicad_sch\n\t(version 20250114)\n\t(generator "eeschema")\n\t(generator_version "9.0")\n'
            f'\t(uuid "{FILE_UUID}")\n\t(paper "USLetter")\n'
            f'\t(title_block\n\t\t(title "Main Track Driver (DRV8701E)")\n\t\t(date "{DATE}")\n'
            f'\t\t(rev "v2-A")\n\t\t(company "Bob Gamble")\n'
            f'\t\t(comment 1 "Generated by generate_main_driver.py -- edit the script, not this file")\n\t)\n'
            f'\t(lib_symbols\n\t\t{libs}\n\t)\n\t' + "\n\t".join(items) + "\n\t(embedded_fonts no)\n)\n")
    with open(os.path.join(HERE, OUT), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"wrote {OUT}: {len(items)} items")


check_footprints()
write_sheet()
