#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Color-coded equation terms: check a palette, expand \\term macros, emit LaTeX, install the tools.

A term spec maps a key to a color and a label:

    colorterms:
      energy: {color: blue, label: "energy at frequency k"}
      signal: {color: vermilion, label: "the signal"}

`color` is a palette name (see palette.json) or a hex code; a hex code may carry a `dark:`
variant for dark backgrounds. The spec lives in a YAML file or in a Markdown/Quarto file's
front matter.

Commands:
    check SPEC              contrast and color-vision checks (the spec's colors, or the palette)
    expand FILE             rewrite \\term{key}{...} and [text]{term=key} for KaTeX/MathJax targets
    latex SPEC              print \\definecolor lines for a LaTeX preamble using colorterms.sty
    install quarto|latex DIR  copy the Quarto extension or the .sty into a project
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
EXT_DIR = HERE / "_extensions" / "colorterms"
PALETTE_FILE = EXT_DIR / "palette.json"
STY_FILE = HERE / "latex" / "colorterms.sty"

LIGHT_BG = "#ffffff"
DARK_BG = "#222222"
MIN_CONTRAST = (
    4.5  # WCAG 2 AA for normal-size text; math glyphs are thin, so no large-text discount
)
MIN_CVD_DISTANCE = 0.06  # OKLab distance below which two term colors are hard to tell apart

# Machado, Oliveira and Fernandes (2009), severity 1.0, applied to linear RGB.
CVD_MATRICES = {
    "protanopia": [
        [0.152286, 1.052583, -0.204868],
        [0.114503, 0.786281, 0.099216],
        [-0.003882, -0.048116, 1.051998],
    ],
    "deuteranopia": [
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501, 0.047413],
        [-0.011820, 0.042940, 0.968881],
    ],
    "tritanopia": [
        [1.255528, -0.076749, -0.178779],
        [-0.078411, 0.930809, 0.147602],
        [0.004733, 0.691367, 0.303900],
    ],
}


# ---------------------------------------------------------------- color math


def normalize_hex(code: str) -> str:
    """Return `#rrggbb` for a 3- or 6-digit hex code; LaTeX's HTML color model needs 6 digits."""
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", code.strip())
    if not m:
        raise ValueError(f"not a hex color: {code!r}")
    digits = m.group(1)
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return "#" + digits.upper()


def hex_to_rgb(code: str) -> tuple[float, float, float]:
    digits = normalize_hex(code)[1:]
    r, g, b = (int(digits[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return (r, g, b)


def to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_rgb(code: str) -> tuple[float, float, float]:
    r, g, b = hex_to_rgb(code)
    return (to_linear(r), to_linear(g), to_linear(b))


def luminance(code: str) -> float:
    r, g, b = linear_rgb(code)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg: str, bg: str) -> float:
    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def oklab(lin: tuple[float, float, float]) -> tuple[float, float, float]:
    r, g, b = lin
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def simulate(code: str, kind: str | None) -> tuple[float, float, float]:
    lin = linear_rgb(code)
    if kind is None:
        return lin
    m = CVD_MATRICES[kind]
    r, g, b = (min(1.0, max(0.0, sum(m[i][j] * lin[j] for j in range(3)))) for i in range(3))
    return (r, g, b)


def distance(a: str, b: str, kind: str | None = None) -> float:
    pa, pb = oklab(simulate(a, kind)), oklab(simulate(b, kind))
    return sum((x - y) ** 2 for x, y in zip(pa, pb, strict=True)) ** 0.5


# ---------------------------------------------------------------- specs


def load_palette() -> dict[str, dict]:
    return json.loads(PALETTE_FILE.read_text())["colors"]


FRONT_MATTER_RE = re.compile(r"^---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.DOTALL)
MARKDOWN_SUFFIXES = {".md", ".qmd", ".markdown", ".Rmd"}


def read_spec(path: Path) -> dict:
    """Return the `colorterms` mapping from a YAML file or a Markdown/Quarto file's front matter.

    A Markdown file needs a `colorterms:` key in its front matter; a YAML file may hold the
    mapping under `colorterms:` or at the top level.
    """
    text = path.read_text()
    if path.suffix in MARKDOWN_SUFFIXES:
        m = FRONT_MATTER_RE.match(text)
        data = (yaml.safe_load(m.group(1)) if m else None) or {}
        if not isinstance(data, dict) or "colorterms" not in data:
            raise ValueError(f"{path}: no colorterms: block in the front matter")
        spec = data["colorterms"]
    else:
        data = yaml.safe_load(text) or {}
        spec = data.get("colorterms", data) if isinstance(data, dict) else data
    if not isinstance(spec, dict):
        # a bad spec is a user error: ValueError, which main() reports
        raise ValueError(  # noqa: TRY004
            f"{path}: the colorterms spec must map term keys to {{color, label}} entries"
        )
    return spec


def resolve(spec: dict, palette: dict | None = None) -> dict[str, dict]:
    """Map each term key to {light, dark, label}, resolving palette names."""
    palette = palette if palette is not None else load_palette()
    terms = {}
    for key, raw in spec.items():
        # ASCII only, to match the Lua filter's %w
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", str(key)):
            raise ValueError(
                f"term key {key!r}: use ASCII letters, digits, '-' or '_', starting with a letter"
            )
        entry = raw or {}
        if not isinstance(entry, dict):
            # a bad spec is a user error: ValueError, which main() reports
            raise ValueError(  # noqa: TRY004
                f"term {key!r}: expected {{color: ..., label: ...}}, got {entry!r}"
            )
        color = str(entry.get("color", "")).strip()
        if not color:
            raise ValueError(f"term {key!r} has no color")
        if color in palette:
            light, dark = palette[color]["light"], palette[color]["dark"]
        elif color.startswith("#"):
            light = normalize_hex(color)
            dark = normalize_hex(str(entry.get("dark", color)))
        else:
            raise ValueError(
                f"term {key!r}: unknown color {color!r}; "
                f"use one of {', '.join(palette)} or a hex code"
            )
        terms[str(key)] = {"light": light, "dark": dark, "label": str(entry.get("label", key))}
    return terms


# ---------------------------------------------------------------- check


def check(terms: dict[str, dict]) -> tuple[list[str], list[str]]:
    """Return (problems, notes). Problems are failures; notes are the measured values."""
    problems, notes = [], []
    for key, t in terms.items():
        cl, cd = contrast(t["light"], LIGHT_BG), contrast(t["dark"], DARK_BG)
        notes.append(
            f"{key}: {t['light']} on white {cl:.1f}:1, {t['dark']} on {DARK_BG} {cd:.1f}:1"
        )
        if cl < MIN_CONTRAST:
            problems.append(
                f"{key}: {t['light']} has contrast {cl:.1f}:1 on white (need {MIN_CONTRAST}:1)"
            )
        if cd < MIN_CONTRAST:
            problems.append(
                f"{key}: dark variant {t['dark']} has contrast {cd:.1f}:1 on {DARK_BG} "
                f"(need {MIN_CONTRAST}:1)"
            )
    for (ka, a), (kb, b) in itertools.combinations(terms.items(), 2):
        for kind in [None, *CVD_MATRICES]:
            for mode in ("light", "dark"):
                d = distance(a[mode], b[mode], kind)
                if d < MIN_CVD_DISTANCE:
                    who = kind or "normal vision"
                    problems.append(
                        f"{ka} vs {kb}: {mode} colors are hard to tell apart under {who} "
                        f"(OKLab distance {d:.3f})"
                    )
    if len(terms) > 4:
        notes.append(
            f"{len(terms)} colored terms; more than 4 tends to distract "
            "(color only the terms the prose discusses)"
        )
    return problems, notes


# ---------------------------------------------------------------- expand

TERM_RE = re.compile(r"\\term\s*\{([^{}]*)\}\s*\{")
SPAN_RE = re.compile(r"\[([^\[\]]+)\]\{\s*term\s*=\s*\"?([A-Za-z0-9_-]+)\"?\s*\}")
# Markdown regions, matched left to right so whichever starts first wins, as in Pandoc:
# fenced code (to its closing fence, or the end of the file, as CommonMark says), math, and
# inline code (never across a blank line). expand rewrites math and text, never code.
MARKDOWN_RE = re.compile(
    r"(?P<fenced>^(?P<fence>[ ]{0,3}(?:`{3,}|~{3,}))[^\n]*\n.*?"
    r"(?:^[ ]{0,3}(?P=fence)[`~]*[ \t]*$|\Z))"
    r"|(?P<math>(?<!\\)\$\$.+?\$\$|(?<!\\)\$(?![\s$])(?:[^$\\\n]|\\.|\n(?![ \t]*\n))+?(?<!\s)\$)"
    r"|(?P<code>(?P<ticks>`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)(?P=ticks)(?!`))",
    re.DOTALL | re.MULTILINE,
)


def match_brace(text: str, start: int) -> int:
    """Index just past the `}` closing the group whose `{` is at text[start - 1]."""
    depth, i = 1, start
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError(
        f"unbalanced braces in \\term starting near: {text[max(0, start - 20) : start + 20]!r}"
    )


def expand_math(text: str, terms: dict[str, dict]) -> str:
    """Rewrite \\term{key}{body} as {\\color{#hex}body}, which KaTeX, MathJax and GitHub render."""
    out, pos = [], 0
    while m := TERM_RE.search(text, pos):
        key = m.group(1).strip()
        if key not in terms:
            raise KeyError(f"\\term{{{key}}} is not defined in the spec")
        end = match_brace(text, m.end())
        body = expand_math(text[m.end() : end - 1], terms)
        out.append(text[pos : m.start()])
        out.append("{\\color{" + terms[key]["light"] + "}" + body + "}")
        pos = end
    out.append(text[pos:])
    return "".join(out)


def expand_prose(text: str, terms: dict[str, dict], mode: str) -> str:
    def repl(m: re.Match) -> str:
        words, key = m.group(1), m.group(2)
        if key not in terms:
            raise KeyError(f"[...]{{term={key}}} is not defined in the spec")
        color = terms[key]["light"]
        if mode == "html":
            return f'<span style="color:{color}">{words}</span>'
        if mode == "math":
            return "$\\textcolor{" + color + "}{\\text{" + words + "}}$"
        return words

    return SPAN_RE.sub(repl, text)


def outside_code(text: str, fn) -> str:
    """Apply fn to the parts of a Markdown text that are not code spans or fenced code."""
    out, pos = [], 0
    for m in MARKDOWN_RE.finditer(text):
        if m.group("math") is not None:
            continue  # math is rewritten with the text around it
        out.append(fn(text[pos : m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(fn(text[pos:]))
    return "".join(out)


def code_free(text: str) -> str:
    """The text with code spans and fenced code removed."""
    parts: list[str] = []

    def keep(t: str) -> str:
        parts.append(t)
        return t

    outside_code(text, keep)
    return "".join(parts)


def strip_spec(text: str) -> str:
    """Drop the colorterms block from front matter, and the front matter if nothing else is left.

    Cuts the block's lines, located by the YAML parser, so the rest of the front matter
    (comments, quoting, key order) is kept as written. Falls back to a YAML round trip, which
    loses comments, when the cut would leave invalid YAML (an alias to an anchor in the block).
    """
    m = FRONT_MATTER_RE.match(text)
    if not m:
        return text
    front, rest = m.group(1), text[m.end() :]
    root = yaml.compose(front)
    if not isinstance(root, yaml.MappingNode):
        return text
    span = next(
        (
            (k.start_mark.line, v.end_mark.line + (1 if v.end_mark.column > 0 else 0))
            for k, v in root.value
            if k.value == "colorterms"
        ),
        None,
    )
    if span is None:
        return text
    lines = front.split("\n")
    kept = "\n".join(lines[: span[0]] + lines[span[1] :]).strip("\n")
    try:
        data = yaml.safe_load(kept)
    except yaml.YAMLError:
        data = yaml.safe_load(front)
        data.pop("colorterms", None)
        kept = yaml.safe_dump(data, sort_keys=False, allow_unicode=True).strip("\n")
    if not data:
        return rest
    return "---\n" + kept + "\n---\n" + rest


# ---------------------------------------------------------------- latex


def latex_preamble(spec: dict, palette: dict | None = None) -> str:
    palette = palette if palette is not None else load_palette()
    terms = resolve(spec, palette)
    lines = ["\\usepackage{colorterms}"]
    for key, t in terms.items():
        name = str(spec[key]["color"]).strip()
        label = t["label"].replace("\n", " ")
        if name in palette:
            lines.append(f"\\defterm{{{key}}}{{ct-{name}}}  % {label}")
        else:
            lines.append(f"\\defterm[HTML]{{{key}}}{{{t['light'][1:]}}}  % {label}")
    return "\n".join(lines)


# ---------------------------------------------------------------- cli


def cmd_check(args) -> int:
    palette = load_palette()
    if args.spec:
        terms = resolve(read_spec(Path(args.spec)), palette)
    else:
        terms = {name: {**c, "label": name} for name, c in palette.items()}
    problems, notes = check(terms)
    for n in notes:
        print(n)
    if problems:
        print("\nProblems:")
        for p in problems:
            print(f"  {p}")
        return 1
    print(
        "\nOK: every color passes contrast, and every pair stays distinct under simulated "
        "color-vision deficiency."
    )
    return 0


def cmd_expand(args) -> int:
    path = Path(args.file)
    terms = resolve(read_spec(Path(args.spec) if args.spec else path))
    text = path.read_text()
    if not args.keep_spec:
        text = strip_spec(text)
    text = outside_code(text, lambda t: expand_prose(expand_math(t, terms), terms, args.prose))
    if re.search(r"\\termtext\b", code_free(text)):
        print(
            "warning: \\termtext is the LaTeX macro and is left as is; "
            "in Markdown, write colored prose as [words]{term=key}",
            file=sys.stderr,
        )
    if args.output:
        Path(args.output).write_text(text)
    else:
        sys.stdout.write(text)
    return 0


def cmd_latex(args) -> int:
    print(latex_preamble(read_spec(Path(args.spec))))
    return 0


def cmd_install(args) -> int:
    dest = Path(args.dir)
    if args.target == "quarto":
        target = dest / "_extensions" / "colorterms"
        if target.exists() and not args.force:
            print(f"{target} exists; pass --force to replace it", file=sys.stderr)
            return 1
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(EXT_DIR, target)
    else:
        target = dest / STY_FILE.name
        if target.exists() and not args.force:
            print(f"{target} exists; pass --force to replace it", file=sys.stderr)
            return 1
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(STY_FILE, target)
    print(f"installed {target}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="contrast and color-vision checks")
    c.add_argument("spec", nargs="?", help="YAML or .md/.qmd spec; omit to check the whole palette")
    c.set_defaults(func=cmd_check)

    e = sub.add_parser(
        "expand",
        help="rewrite \\term macros for KaTeX/MathJax-only targets (Obsidian, GitHub); "
        "uses the light colors only",
    )
    e.add_argument("file")
    e.add_argument("--spec", help="spec file (default: the input's front matter)")
    e.add_argument(
        "--prose",
        choices=["html", "math", "plain"],
        default="html",
        help="colored prose as an HTML span (Obsidian), inline math (GitHub strips styles), "
        "or plain text",
    )
    e.add_argument(
        "--keep-spec", action="store_true", help="keep the colorterms block in the front matter"
    )
    e.add_argument("-o", "--output")
    e.set_defaults(func=cmd_expand)

    lx = sub.add_parser("latex", help="print preamble lines for colorterms.sty")
    lx.add_argument("spec")
    lx.set_defaults(func=cmd_latex)

    i = sub.add_parser("install", help="copy the Quarto extension or the .sty into a project")
    i.add_argument("target", choices=["quarto", "latex"])
    i.add_argument("dir", nargs="?", default=".")
    i.add_argument("--force", action="store_true")
    i.set_defaults(func=cmd_install)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except (KeyError, ValueError, yaml.YAMLError) as err:
        print(f"error: {err.args[0] if err.args else err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
