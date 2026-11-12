import sys

def check(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    depth = 0
    in_str = False
    line = 1
    for i, c in enumerate(text):
        if c == "\n":
            line += 1
        if in_str:
            if c == '"' and text[i-1] != "\\":
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth < 0:
                print(f"UNBALANCED: extra ')' at line {line}, offset {i}")
                return
    print(f"final depth: {depth} (should be 0), in_str at EOF: {in_str}")

check(sys.argv[1])
