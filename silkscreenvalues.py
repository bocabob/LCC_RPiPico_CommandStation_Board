import re
import pcbnew

# Run from the PCB Editor: Tools -> Scripting Console, then
#   exec(open(r'C:\GdriveBG\KiCad\RPiPico_CS_int_v1\silkscreenvalues.py').read())
# Every footprint: value and reference designator text set to 0.8 mm; their layers and visibility
# are otherwise left as they are.
# Resistors and capacitors only -- references R or C followed by a number (R12, C405; not RPiPico301):
# the value also goes on the silkscreen of the footprint's own side and is made visible (KiCad 9
# footprints have their value field hidden by default). Every other footprint's value stays on its
# layer and as visible as it is.
RC = re.compile(r"^[RC][0-9]+[A-Za-z]?$")
SIZE = pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8))
THICK = pcbnew.FromMM(0.1)
board = pcbnew.GetBoard()
n = shown = 0
for fp in board.GetFootprints():
    value = fp.Value()
    value.SetTextSize(SIZE)
    value.SetTextThickness(THICK)
    ref = fp.Reference()
    ref.SetTextSize(SIZE)
    ref.SetTextThickness(THICK)
    if RC.match(fp.GetReference()):
        value.SetLayer(pcbnew.B_SilkS if fp.IsFlipped() else pcbnew.F_SilkS)
        value.SetVisible(True)
        shown += 1
    n += 1
pcbnew.Refresh()
print("value and reference sizes set on %d footprints; values shown on the silkscreen for %d resistors and capacitors" % (n, shown))
