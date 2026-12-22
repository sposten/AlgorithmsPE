#!/usr/bin/env python3
"""Run every Python listing in the guide and compare it with the output shown.

    uv run --no-project --python 3.15 --with hypothesis --with sortedcontainers \
        python code/check_guide.py

Listings in one section share a namespace, in order. A ```text block right after a
```python block must match what the listing printed. Put <!-- timing --> before an
output block that depends on the machine, and <!-- skip --> before a listing that isn't
meant to run. <!-- from hopline/route.py --> marks an excerpt that must match that file
(a line `# ...` skips over part of it). --extract writes code/sections/sNN.py; --fill pastes in the real output.
"""
import contextlib
import io
import re
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUIDE = HERE.parent / "pro-enough-algorithms-guide.md"
sys.path.insert(0, str(HERE))
BLOCK = re.compile(r"(<!-- (?:timing|skip|from \S+) -->\n)?^((?:> )?)```(\w+)\n(.*?)^(?:> )?```$",
                   re.S | re.M)


def main():
    only = {int(a) for a in sys.argv[1:] if a.isdigit()}
    extract = "--extract" in sys.argv
    bad = ran = compared = 0
    fills = []
    for part in re.split(r"^(?=### \d+\. |## Appendix)", GUIDE.read_text(), flags=re.M)[1:]:
        m = re.match(r"### (\d+)\. (.*)", part)
        if not m or (only and int(m[1]) not in only):
            continue
        space, printed, kept, sec = {"__name__": f"s{m[1]}"}, None, [], int(m[1])
        end = 0
        for b in BLOCK.finditer(part):
            mark, quote, lang, code = b[1] or "", b[2], b[3], b[4]
            if quote:
                code = re.sub(r"^> ?", "", code, flags=re.M)
            close = part[end:b.start()].strip() == ""
            end = b.end()
            if "<!-- from " in mark:                  # an excerpt: must match the real file
                source = (HERE / mark.split()[2]).read_text()
                for piece in re.split(r"^ *(?:#|/\*) \.\.\.(?: \*/)?\n", code, flags=re.M):
                    if piece.strip() not in source:
                        bad += 1
                        print(f"STALE section {sec}: not in {mark.split()[2]}\n{piece}")
                printed = None
            elif lang == "python" and "skip" not in mark:
                kept.append(code)
                out = io.StringIO()
                try:
                    with contextlib.redirect_stdout(out):
                        exec(compile(code, f"section {sec}", "exec"), space)
                except Exception:
                    bad += 1
                    print(f"FAIL  section {sec}")
                    traceback.print_exc(limit=-2)
                printed, ran = out.getvalue(), ran + 1
            elif lang == "text" and close and printed is not None and "timing" not in mark:
                compared += 1
                if printed.rstrip() != code.rstrip():
                    bad += 1
                    fills.append((b[0], b[0].replace(b[4], printed.rstrip() + "\n")))
                    print(f"DIFF  section {sec}\n--- printed\n{printed}--- guide\n{code}")
                printed = None
            else:
                printed = None
        if extract and kept:
            (HERE / "sections").mkdir(exist_ok=True)
            (HERE / "sections" / f"s{sec:02d}.py").write_text(
                f'"""Section {sec}: {m[2].replace(chr(92), "")} (listings from the guide)."""\n' + "\n".join(kept))
    if "--fill" in sys.argv:                      # paste real output over what's there
        text = GUIDE.read_text()
        for old, new in fills:
            text = text.replace(old, new, 1)
        GUIDE.write_text(text)
    print(f"{ran} listings ran, {compared} outputs compared, {bad} problems")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
