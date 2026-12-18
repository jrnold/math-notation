#!/usr/bin/env python3
"""Copy each skill's references and tools into the skill's own folder.

The files under references/ and tools/ are the source of truth. A skill must be self-contained to
work outside Claude Code (any agent that reads Agent Skills folders), so each skill gets copies in
skills/<name>/references/ and skills/<name>/scripts/, laid out like tools/ so the scripts find
their files. Never edit the copies.

python3 tools/sync_skills.py           # rewrite the copies
python3 tools/sync_skills.py --check   # exit 1 if any copy is missing, stale or extra
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# skill folder -> [(source, destination inside the skill folder)]
COPIES: dict[str, list[tuple[str, str]]] = {
    "skills/notation": [
        ("references/notation.md", "references/notation.md"),
        ("tools/notation/install.py", "scripts/install.py"),
        ("tools/notation/_extensions/notation", "scripts/_extensions/notation"),
        ("tools/notation/latex", "scripts/latex"),
        ("tools/notation/obsidian", "scripts/obsidian"),
    ],
    "skills/color-equations": [
        ("references/color-equations.md", "references/color-equations.md"),
        ("tools/colorterms/colorterms.py", "scripts/colorterms.py"),
        ("tools/colorterms/_extensions/colorterms", "scripts/_extensions/colorterms"),
        ("tools/colorterms/latex", "scripts/latex"),
    ],
}
MANAGED = ("references", "scripts")  # folders in each skill that hold only copies
IGNORE = {"__pycache__", ".DS_Store"}


def _files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(p for p in path.rglob("*") if p.is_file() and not IGNORE.intersection(p.parts))


def expected() -> dict[Path, Path]:
    """Map every copy (absolute path) to its source file."""
    out: dict[Path, Path] = {}
    for skill, pairs in COPIES.items():
        for src, dst in pairs:
            src_path, dst_path = ROOT / src, ROOT / skill / dst
            if not src_path.exists():
                raise FileNotFoundError(src_path)
            for f in _files(src_path):
                out[dst_path / f.relative_to(src_path) if src_path.is_dir() else dst_path] = f
    return out


def problems() -> list[str]:
    want = expected()
    have = {
        f
        for skill in COPIES
        for d in MANAGED
        if (ROOT / skill / d).exists()
        for f in _files(ROOT / skill / d)
    }
    out = []
    for dst, src in want.items():
        rel = dst.relative_to(ROOT)
        if not dst.exists():
            out.append(f"missing {rel}")
        elif not filecmp.cmp(src, dst, shallow=False):
            out.append(f"stale {rel} (differs from {src.relative_to(ROOT)})")
        elif (src.stat().st_mode & 0o111) != (dst.stat().st_mode & 0o111):
            out.append(f"mode {rel} (executable bit differs from {src.relative_to(ROOT)})")
    out += [f"extra {f.relative_to(ROOT)} (no source)" for f in sorted(have - set(want))]
    return out


def sync() -> None:
    for skill in COPIES:
        for d in MANAGED:
            shutil.rmtree(ROOT / skill / d, ignore_errors=True)
    for dst, src in expected().items():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--check", action="store_true", help="report out-of-date copies; change nothing")
    args = p.parse_args(argv)
    if args.check:
        found = problems()
        for line in found:
            print(line, file=sys.stderr)
        if found:
            print("run: python3 tools/sync_skills.py", file=sys.stderr)
        return 1 if found else 0
    sync()
    print(f"synced {len(expected())} files into {len(COPIES)} skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
