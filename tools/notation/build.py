#!/usr/bin/env python3
"""Generate jrnotation.sty and the Obsidian MathJax preambles from _extensions/notation/macros.json.

python3 build.py           # write the generated files
python3 build.py --check   # exit 1 if any generated file is out of date
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "_extensions" / "notation" / "macros.json"
STY = HERE / "latex" / "jrnotation.sty"
OBSIDIAN = HERE / "obsidian"
HEADER = "% Generated from _extensions/notation/macros.json by build.py; do not edit.\n"


def load() -> dict[str, Any]:
    return json.loads(SOURCE.read_text())


def load_profiles() -> dict[str, Any]:
    return load()["profiles"]


def body(m: dict[str, Any], target: str) -> str:
    """The macro body for a target ("latex", "katex"); "body" serves MathJax and everything else."""
    return str(m.get("bodies", {}).get(target, m["body"]))


def define(m: dict[str, Any], target: str = "mathjax") -> str:
    comment = f"  % {m['doc']}" if m["doc"] else ""
    return f"\\newcommand{{\\{m['name']}}}{{{body(m, target)}}}{comment}"


def sty(data: dict[str, Any]) -> str:
    profiles = data["profiles"]
    lines = [
        "\\NeedsTeXFormat{LaTeX2e}",
        "\\ProvidesPackage{jrnotation}[2026/10/28 v0.1 House-style math macros]",
        HEADER.rstrip(),
        "% Usage: \\usepackage{jrnotation} for the house style; "
        "\\usepackage[ml]{jrnotation} adds the ML profile.",
        "\\RequirePackage{amsmath}",
        "% amssymb clashes with unicode-math, which already provides \\mathbb; "
        "load this package after unicode-math",
        "\\@ifpackageloaded{unicode-math}{}{\\RequirePackage{amssymb}}",
        "\\newif\\ifjrnotation@ml",
        "\\DeclareOption{ml}{\\jrnotation@mltrue}",
        "\\ProcessOptions\\relax",
        data["latex_preamble"],
        "",
        f"% house: {profiles['house']['description']}",
        *(define(m, "latex") for m in profiles["house"]["macros"]),
        "",
        f"% ml: {profiles['ml']['description']}",
        "\\ifjrnotation@ml",
        *("  " + define(m, "latex") for m in profiles["ml"]["macros"]),
        "\\fi",
        "",
        "\\endinput",
    ]
    return "\n".join(lines) + "\n"


def obsidian(profiles: dict[str, Any], names: list[str]) -> str:
    """A preamble for Obsidian's Extended MathJax plugin.

    MathJax lets \\newcommand redefine built-ins, so no clash check is needed.
    """
    lines = [HEADER.rstrip()]
    for name in names:
        lines.append(f"% {name}: {profiles[name]['description']}")
        lines.extend(define(m) for m in profiles[name]["macros"])
    return "\n".join(lines) + "\n"


def outputs() -> dict[Path, str]:
    data = load()
    profiles = data["profiles"]
    return {
        STY: sty(data),
        OBSIDIAN / "preamble.sty": obsidian(profiles, ["house"]),
        OBSIDIAN / "preamble-ml.sty": obsidian(profiles, ["house", "ml"]),
    }


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    for path, text in outputs().items():
        if check:
            if not path.exists() or path.read_text() != text:
                stale.append(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            print(f"wrote {path.relative_to(HERE)}")
    if stale:
        print("out of date (run build.py):", *(str(p.relative_to(HERE)) for p in stale), sep="\n  ")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
