# Minimal KiCad S-expression helpers: split a .kicad_sch into top-level items
# (as raw text spans, so untouched items are written back byte-for-byte) and
# pull coordinates / properties out of them for inspection.
import re


def top_level_items(text):
    """Return (header_end, items, tail_start): items = list of (start, end) spans
    of the direct children of the outer (kicad_sch ...) form."""
    assert text.lstrip().startswith("(kicad_sch")
    depth = 0
    items = []
    i = 0
    n = len(text)
    in_str = False
    start = None
    while i < n:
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
            if depth == 2:
                start = i
        elif c == ")":
            if depth == 2:
                items.append((start, i + 1))
            depth -= 1
            if depth == 0:
                return items, i
        i += 1
    raise ValueError("unbalanced")


def kind(item_text):
    m = re.match(r"\(\s*([A-Za-z_]+)", item_text)
    return m.group(1) if m else "?"


def prop(item_text, name):
    m = re.search(r'\(property "%s" "((?:[^"\\]|\\.)*)"' % re.escape(name), item_text)
    return m.group(1) if m else None


def at(item_text):
    m = re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", item_text)
    return (float(m.group(1)), float(m.group(2))) if m else None


def pts(item_text):
    return [(float(a), float(b)) for a, b in re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)", item_text)]


def lib_id(item_text):
    m = re.search(r'\(lib_id "([^"]+)"\)', item_text)
    return m.group(1) if m else None


def label_name(item_text):
    m = re.match(r'\(\s*(?:label|global_label|hierarchical_label|text)\s+"((?:[^"\\]|\\.)*)"', item_text)
    return m.group(1) if m else None
