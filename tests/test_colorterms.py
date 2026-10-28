"""Tests for colorterms: palette, CLI, Pandoc/Quarto Lua filter and LaTeX package."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "colorterms"
EXT = TOOL / "_extensions" / "colorterms"
FILTER = EXT / "colorterms.lua"
EXAMPLES = TOOL / "examples"
sys.path.insert(0, str(TOOL))

import colorterms as ct  # noqa: E402  (importable only after the sys.path insert above)

SPEC = {
    "energy": {"color": "blue", "label": "energy"},
    "signal": {"color": "#C24E00", "dark": "#F28A4B", "label": "the signal"},
}


# ---------------------------------------------------------------- palette


def test_palette_passes_its_own_check():
    palette = ct.load_palette()
    terms = {name: {**c, "label": name} for name, c in palette.items()}
    problems, _ = ct.check(terms)
    assert problems == []


def test_palette_distinct_from_body_text():
    for c in ct.load_palette().values():
        for kind in [None, *ct.CVD_MATRICES]:
            assert ct.distance(c["light"], "#1A1A1A", kind) >= ct.MIN_CVD_DISTANCE
            assert ct.distance(c["dark"], "#E0E0E0", kind) >= ct.MIN_CVD_DISTANCE


def test_sty_palette_matches_json():
    sty = (TOOL / "latex" / "colorterms.sty").read_text()
    in_sty = {
        m[0]: "#" + m[1] for m in re.findall(r"\\definecolor\{ct-(\w+)\}\{HTML\}\{(\w+)\}", sty)
    }
    in_json = {k: v["light"].upper() for k, v in ct.load_palette().items()}
    assert in_sty == in_json


def test_check_flags_low_contrast_and_red_green():
    problems, _ = ct.check(
        ct.resolve(
            {
                "pale": {"color": "#F0E442"},
                "red": {"color": "#C80000"},
                "green": {"color": "#007A00"},
            }
        )
    )
    text = "\n".join(problems)
    assert "pale: #F0E442 has contrast" in text
    assert "red vs green" in text
    assert "deuteranopia" in text


def test_contrast_reference_values():
    assert ct.contrast("#000000", "#ffffff") == pytest.approx(21.0)
    assert ct.contrast("#777777", "#ffffff") == pytest.approx(4.48, abs=0.01)


# ---------------------------------------------------------------- spec


def test_resolve_palette_name_and_hex():
    terms = ct.resolve(SPEC)
    assert terms["energy"]["light"] == "#0072B2"
    assert terms["energy"]["dark"] == "#56B4E9"
    assert terms["signal"] == {"light": "#C24E00", "dark": "#F28A4B", "label": "the signal"}


@pytest.mark.parametrize(
    ("spec", "msg"),
    [
        ({"x": {"color": "chartreuse"}}, "unknown color"),
        ({"x": {}}, "no color"),
        ({"1x": {"color": "blue"}}, "term key"),
        ({"x": {"color": "#12345"}}, "not a hex color"),
    ],
)
def test_resolve_errors(spec, msg):
    with pytest.raises(ValueError, match=msg):
        ct.resolve(spec)


def test_read_spec_from_front_matter():
    assert set(ct.read_spec(EXAMPLES / "dft.md")) == {"energy", "spin", "signal", "average"}


# ---------------------------------------------------------------- expand


def test_expand_math_nested_and_escaped_braces():
    terms = ct.resolve(SPEC)
    src = r"\term{energy}{\frac{1}{\term{signal}{x_n}}} + \term {energy} {\{a\}}"
    assert ct.expand_math(src, terms) == (
        r"{\color{#0072B2}\frac{1}{{\color{#C24E00}x_n}}} + {\color{#0072B2}\{a\}}"
    )


def test_expand_leaves_termtext_alone():
    assert ct.expand_math(r"\termtext{energy}{x}", ct.resolve(SPEC)) == r"\termtext{energy}{x}"


def test_expand_errors():
    terms = ct.resolve(SPEC)
    with pytest.raises(KeyError):
        ct.expand_math(r"\term{nope}{x}", terms)
    with pytest.raises(ValueError, match="unbalanced"):
        ct.expand_math(r"\term{energy}{x", terms)


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("html", 'the <span style="color:#0072B2">energy</span>'),
        ("math", r"the $\textcolor{#0072B2}{\text{energy}}$"),
        ("plain", "the energy"),
    ],
)
def test_expand_prose(mode, expected):
    assert ct.expand_prose("the [energy]{term=energy}", ct.resolve(SPEC), mode) == expected


def test_strip_spec_keeps_other_front_matter():
    text = "---\ntitle: T\ncolorterms:\n  a: {color: blue}\n---\nbody\n"
    assert ct.strip_spec(text) == "---\ntitle: T\n---\nbody\n"
    assert ct.strip_spec("---\ncolorterms: {}\n---\nbody\n") == "body\n"


def test_cli_expand_example(capsys):
    assert ct.main(["expand", str(EXAMPLES / "dft.md")]) == 0
    out = capsys.readouterr().out
    assert r"{\color{#0072B2}X_k}" in out
    assert "colorterms" not in out
    assert r"\term" not in out


def test_latex_preamble():
    out = ct.latex_preamble(SPEC)
    assert r"\defterm{energy}{ct-blue}" in out
    assert r"\defterm[HTML]{signal}{C24E00}" in out


def test_install(tmp_path):
    assert ct.main(["install", "quarto", str(tmp_path)]) == 0
    assert (tmp_path / "_extensions" / "colorterms" / "palette.json").exists()
    assert ct.main(["install", "quarto", str(tmp_path)]) == 1  # refuses to overwrite
    assert ct.main(["install", "latex", str(tmp_path)]) == 0
    assert (tmp_path / "colorterms.sty").exists()


# ---------------------------------------------------------------- Lua filter

needs_pandoc = pytest.mark.skipif(shutil.which("pandoc") is None, reason="pandoc not installed")

DOC = r"""---
colorterms:
  energy: {color: blue, label: "energy at $k$"}
  signal: {color: "#C24E00", label: "the signal"}
MODE
---

$$\term{energy}{X_k} = \frac{1}{\term{signal}{x_{\{n\}}}}$$

The [energy]{term=energy} and [signal]{.keep term=signal}.

::: colorterms-legend
:::
"""


def pandoc(to, *args, mode=""):
    doc = DOC.replace("MODE", f"colorterms-mode: {mode}" if mode else "")
    return subprocess.run(
        ["pandoc", "-f", "markdown", "-t", to, "--wrap=none", "--lua-filter", str(FILTER), *args],
        input=doc,
        capture_output=True,
        text=True,
        check=False,
    )


@needs_pandoc
def test_filter_mathjax():
    out = pandoc("html", "-s", "--math-method=mathjax").stdout
    assert r"\texttip{\class{term term-energy}{X_k}}{energy at k}" in out
    assert r"\class{term term-signal}{x_{\{n\}}}" in out
    assert ".term-energy { color: #0072B2; color: light-dark(#0072B2, #56B4E9); }" in out
    assert "body.quarto-dark .term-energy { color: #56B4E9; }" in out
    assert '<span class="term term-energy" title="energy at k">energy</span>' in out
    assert 'class="keep"' in out  # author's own attributes survive on an outer span


@needs_pandoc
def test_filter_katex():
    out = pandoc("html", "--math-method=katex").stdout
    assert r"{\color{#0072B2}X_k}" in out
    assert r"\class" not in out


@needs_pandoc
def test_filter_latex():
    out = pandoc("latex", "-s").stdout
    assert r"\definecolor{term-energy}{HTML}{0072B2}" in out
    assert r"\providecommand{\term}[2]{{\color{term-#1}#2}}" in out
    assert r"\term{energy}{X_k}" in out  # math left for the macro
    assert r"\textcolor{term-energy}{energy}" in out
    assert r"\textcolor{term-signal}{\rule{0.7em}{0.7em}}" in out


@needs_pandoc
def test_filter_typst_colors_prose_only():
    out = pandoc("typst").stdout
    assert '#text(fill: rgb("#0072B2"))[energy]' in out
    assert "term" not in out.split("The")[0]  # math has no leftover \term


@needs_pandoc
def test_filter_monochrome():
    out = pandoc("html", "--math-method=mathjax", mode="monochrome").stdout
    assert r"\term" not in out
    assert r"\class" not in out
    assert "#0072B2" not in out
    assert "{X_k}" in out


@needs_pandoc
def test_filter_undefined_term_fails():
    r = subprocess.run(
        ["pandoc", "-f", "markdown", "-t", "html", "--lua-filter", str(FILTER)],
        input="---\ncolorterms:\n  a: {color: blue}\n---\n$\\term{b}{x}$\n",
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode != 0
    assert "'b' is used but not defined" in r.stderr


@pytest.mark.skipif(shutil.which("quarto") is None, reason="quarto not installed")
def test_quarto_renders_example(tmp_path):
    shutil.copy(EXAMPLES / "dft.qmd", tmp_path)
    ct.main(["install", "quarto", str(tmp_path)])
    r = subprocess.run(
        ["quarto", "render", "dft.qmd", "--to", "html"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stderr
    html = (tmp_path / "dft.html").read_text()
    assert r"\class{term term-energy}" in html
    assert ".term-energy" in html


# ---------------------------------------------------------------- LaTeX package


@pytest.mark.skipif(shutil.which("pdflatex") is None, reason="pdflatex not installed")
@pytest.mark.parametrize("option", ["", "[monochrome]"])
def test_sty_compiles(tmp_path, option):
    shutil.copy(TOOL / "latex" / "colorterms.sty", tmp_path)
    tex = (
        (EXAMPLES / "dft.tex")
        .read_text()
        .replace(r"\usepackage{colorterms}", rf"\usepackage{option}{{colorterms}}")
    )
    tex = tex.replace(r"\defterm{average}{ct-purple}", r"\defterm[HTML]{average}{A23F80}")
    (tmp_path / "doc.tex").write_text(tex)
    r = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "doc.tex"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stdout[-2000:]
