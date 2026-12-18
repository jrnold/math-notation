#!/usr/bin/env python3
"""Copy the notation macros into a project.

python3 install.py quarto DIR            # DIR/_extensions/notation (the Quarto/Pandoc filter)
python3 install.py latex DIR             # DIR/jrnotation.sty
python3 install.py obsidian VAULT [--ml] # VAULT/preamble.sty (house style, or the ML profile)

Pass --force to replace a file or folder that is already there.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXT_DIR = HERE / "_extensions" / "notation"
STY_FILE = HERE / "latex" / "jrnotation.sty"
PREAMBLES = {False: HERE / "obsidian" / "preamble.sty", True: HERE / "obsidian" / "preamble-ml.sty"}


def install(target: str, dest: Path, *, ml: bool = False, force: bool = False) -> Path:
    """Copy the files for `target` into `dest` and return the path written.

    Raises FileExistsError when the destination exists and `force` is false.
    """
    if target == "quarto":
        out = dest / "_extensions" / "notation"
        if out.exists() and not force:
            raise FileExistsError(out)
        shutil.rmtree(out, ignore_errors=True)
        shutil.copytree(EXT_DIR, out)
        return out
    src = STY_FILE if target == "latex" else PREAMBLES[ml]
    out = dest / ("preamble.sty" if target == "obsidian" else src.name)
    if out.exists() and not force:
        raise FileExistsError(out)
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, out)
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Copy the notation macros into a project.")
    p.add_argument("target", choices=["quarto", "latex", "obsidian"])
    p.add_argument("dir", help="project directory (for obsidian, the vault root)")
    p.add_argument(
        "--ml", action="store_true", help="obsidian only: install the ML-profile preamble"
    )
    p.add_argument("--force", action="store_true", help="replace an existing install")
    args = p.parse_args(argv)
    if args.ml and args.target != "obsidian":
        p.error(
            "--ml applies to obsidian only; for Quarto set notation-profile: ml, "
            "for LaTeX \\usepackage[ml]{jrnotation}"
        )
    try:
        out = install(args.target, Path(args.dir), ml=args.ml, force=args.force)
    except FileExistsError as e:
        print(f"{e} exists; pass --force to replace it", file=sys.stderr)
        return 1
    print(f"installed {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
