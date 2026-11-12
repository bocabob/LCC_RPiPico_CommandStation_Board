# Renumber the v3.1 node's reference designators by a fixed offset (R5 -> R305),
# in its schematic AND its board together, so the two stay matched and the
# board keeps every placement and track. Step 1 of merging the node into
# RPiPico_CS_int_v1 (the CS root sheet uses 1-24, its sub-sheets 1xx/2xx).
#
# Changes, and nothing else (every other byte is written back as it was):
#   .kicad_sch  each symbol's Reference property and every (reference "...")
#               in its (instances ...), all projects; free text naming a part
#               ("J3 (v3.1): ...", "F1/F2")
#   .kicad_pcb  each footprint's Reference property; auto net names built from
#               a reference ("Net-(D5-K)" -> "Net-(D305-K)"); board text naming
#               a part
#   .kicad_pro  the same auto net names, where net classes list them
# Skipped: power/flag symbols (#PWR, #FLG), unannotated "X?", logos (G***, REF**).
#
# Dry run by default; --write saves, keeping a .bak of each file first.
# Run with KiCad closed, then open the project and run Update PCB from
# Schematic: the report should list no changes at all.
#
#   py renumber_node_refs.py            # show what would change
#   py renumber_node_refs.py --write    # do it

import re
import shutil
import sys

BASE = "LCC-Pico-Node_v3-1 - 1206"
OFFSET = 300

SCH = BASE + ".kicad_sch"
PCB = BASE + ".kicad_pcb"
PRO = BASE + ".kicad_pro"

REF_RE = re.compile(r"^([A-Za-z_]+)(\d+)$")


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def new_ref(ref):
    m = REF_RE.match(ref)
    if not m:
        return None
    n = int(m.group(2))
    if n >= OFFSET:
        sys.exit(f"{ref} is already {OFFSET} or over: already renumbered? Stopping.")
    return f"{m.group(1)}{n + OFFSET}"


def main():
    write = "--write" in sys.argv
    sch, pcb, pro = read(SCH), read(PCB), read(PRO)

    sch_refs = set(re.findall(r'\(property "Reference" "([^"#][^"]*)"', sch))
    sch_refs |= set(re.findall(r'\(reference "([^"#][^"]*)"', sch))
    pcb_refs = set(re.findall(r'\(property "Reference" "([^"]*)"', pcb))
    mapping = {r: new_ref(r) for r in sch_refs | pcb_refs}
    mapping = {k: v for k, v in mapping.items() if v}

    only_sch = sorted(r for r in sch_refs if r in mapping and r not in pcb_refs)
    only_pcb = sorted(r for r in pcb_refs if r in mapping and r not in sch_refs)
    if only_sch:
        print("note: in the schematic but not on the board:", " ".join(only_sch))
    if only_pcb:
        print("note: on the board but not in the schematic:", " ".join(only_pcb))

    clash = set(mapping.values()) & (sch_refs | pcb_refs)
    if clash:
        sys.exit(f"new references already in use: {sorted(clash)}")

    counts = {}

    def sub(pattern, repl_fn, text, key):
        def counted(m):
            out = repl_fn(m)
            if out != m.group(0):
                counts[key] = counts.get(key, 0) + 1
            return out
        return re.sub(pattern, counted, text)

    def ref_repl(m):
        r = m.group(2)
        if r not in mapping:
            return m.group(0)
        return m.group(1) + mapping[r] + m.group(3)

    def net_repl(m):
        r = m.group(1)
        return f"Net-({mapping[r]}-" if r in mapping else m.group(0)

    # Whole-word references in free text; prints each change for review.
    word = re.compile(r"\b(" + "|".join(sorted(map(re.escape, mapping), key=len, reverse=True)) + r")\b")

    def text_repl(file):
        def f(m):
            old = m.group(2)
            new = word.sub(lambda w: mapping[w.group(1)], old)
            if new != old:
                print(f"  {file} text: {old[:70]!r}\n        -> {new[:70]!r}")
                counts[file + " texts"] = counts.get(file + " texts", 0) + 1
            return m.group(1) + new + m.group(3)
        return f

    sch = sub(r'(\(property "Reference" ")([^"]*)(")', ref_repl, sch, "sch Reference properties")
    sch = sub(r'(\(reference ")([^"]*)(")', ref_repl, sch, "sch instance references")
    sch = re.sub(r'(\(text ")((?:[^"\\]|\\.)*)(")', text_repl("sch"), sch)

    pcb = sub(r'(\(property "Reference" ")([^"]*)(")', ref_repl, pcb, "pcb Reference properties")
    pcb = sub(r"Net-\(([A-Za-z_]+\d+)-", net_repl, pcb, "pcb Net-(REF-...) names")
    pcb = re.sub(r'(\(gr_text ")((?:[^"\\]|\\.)*)(")', text_repl("pcb"), pcb)

    pro = sub(r"Net-\(([A-Za-z_]+\d+)-", net_repl, pro, "pro Net-(REF-...) names")

    print(f"\n{len(mapping)} references, +{OFFSET}:")
    print("  " + " ".join(f"{k}->{v}" for k, v in sorted(mapping.items(), key=lambda kv: (REF_RE.match(kv[0]).group(1), int(REF_RE.match(kv[0]).group(2))))))
    for k, v in counts.items():
        print(f"  {k}: {v}")

    if not write:
        print("\nDry run; nothing written. Add --write to save.")
        return
    for path, text in ((SCH, sch), (PCB, pcb), (PRO, pro)):
        shutil.copy2(path, path + ".bak")
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    print("\nWritten (originals kept as .bak).")


if __name__ == "__main__":
    main()
