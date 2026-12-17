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
        ({"x": {"color": "#123456", "dark": "navy"}}, "not a hex color"),
        ({"x": {"color": "#123456", "dark": "def"}}, "not a hex color"),  # the filter needs the #
        ({"x": {"color": "##def"}}, "unknown color|not a hex color"),
        ({"énergie": {"color": "blue"}}, "ASCII"),  # the Lua filter's %w is ASCII only
        ({"x": "blue"}, "expected"),
    ],
)
def test_resolve_errors(spec, msg):
    with pytest.raises(ValueError, match=msg):
        ct.resolve(spec)


def test_resolve_expands_three_digit_hex():
    assert ct.resolve({"x": {"color": "#abc"}})["x"]["light"] == "#AABBCC"
    assert ct.resolve({"x": {"color": "#abc", "dark": "#def"}})["x"]["dark"] == "#DDEEFF"


def test_read_spec_from_front_matter():
    assert set(ct.read_spec(EXAMPLES / "dft.md")) == {"energy", "spin", "signal", "average"}


def test_read_spec_closing_fence_without_newline(tmp_path):
    f = tmp_path / "n.md"
    f.write_text("---\ncolorterms:\n  a: {color: blue}\n---")
    assert ct.read_spec(f) == {"a": {"color": "blue"}}


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("n.md", "---\ntitle: Doc\n---\nhi\n"),  # no colorterms block
        ("n.md", "no front matter\n"),
        ("s.yml", "- a\n- b\n"),  # a list, not a mapping
        ("s.yml", "colorterms: blue\n"),
    ],
)
def test_read_spec_errors(tmp_path, name, text):
    f = tmp_path / name
    f.write_text(text)
    with pytest.raises(ValueError, match="colorterms"):
        ct.read_spec(f)


def test_cli_reports_bad_spec_without_traceback(tmp_path, capsys):
    f = tmp_path / "n.md"
    f.write_text("---\ntitle: Doc\n---\nhi\n")
    assert ct.main(["expand", str(f)]) == 2
    assert ct.main(["check", str(f)]) == 2
    assert "no colorterms: block" in capsys.readouterr().err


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


def test_strip_spec_keeps_comments_and_quoting():
    text = (
        "---\n# draft\ntitle: 'T'  # keep\ncolorterms:\n  # terms\n  a: {color: blue}\n\n"
        "date: 2026-01-02\n---\nbody\n"
    )
    assert ct.strip_spec(text) == "---\n# draft\ntitle: 'T'  # keep\ndate: 2026-01-02\n---\nbody\n"


@pytest.mark.parametrize(
    ("front", "kept"),
    [
        # a column-0 comment inside the block, and a key after it
        ("colorterms:\n  a:\n    color: red\n# note\n  b:\n    color: blue\ntitle: x", "title: x"),
        # a flow mapping across lines, closed at column 0
        ("title: x\ncolorterms: {\n  a: {color: blue}\n}\ndate: d", "title: x\ndate: d"),
        # a key that only starts with colorterms is not the block
        ("colorterms-mode: color\ncolorterms:\n  a: {color: blue}", "colorterms-mode: color"),
    ],
)
def test_strip_spec_cuts_the_block_found_by_yaml(front, kept):
    assert ct.strip_spec(f"---\n{front}\n---\nbody\n") == f"---\n{kept}\n---\nbody\n"


def test_strip_spec_falls_back_when_an_alias_points_into_the_block():
    text = "---\ncolorterms: &c\n  a: {color: blue}\nother: *c\n---\nbody\n"
    assert ct.strip_spec(text) == "---\nother:\n  a:\n    color: blue\n---\nbody\n"


@pytest.mark.parametrize(
    ("src", "expected"),
    [
        # an unclosed fence runs to the end of the file
        ("```\n$\\term{a}{x}$\n", "```\n$\\term{a}{x}$\n"),
        # a backtick inside math does not start a code span
        (
            "$a`b \\term{a}{X}$ and `c \\term{a}{X}`",
            "$a`b {\\color{#0072B2}X}$ and `c \\term{a}{X}`",
        ),
        # a code span never crosses a blank line
        (
            "`open \\term{a}{X}\n\n$\\term{a}{Y}$",
            "`open {\\color{#0072B2}X}\n\n${\\color{#0072B2}Y}$",
        ),
    ],
)
def test_outside_code_edge_cases(src, expected):
    terms = ct.resolve({"a": {"color": "blue"}})
    assert ct.outside_code(src, lambda t: ct.expand_math(t, terms)) == expected


def test_cli_expand_leaves_code_alone(tmp_path, capsys):
    f = tmp_path / "n.md"
    f.write_text(
        "---\ncolorterms:\n  a: {color: blue}\n---\n"
        "$\\term{a}{x}$ and `$\\term{a}{x}$` and ``[w]{term=a}``\n\n"
        "```markdown\n[w]{term=a} $\\term{a}{y}$\n```\n\n[w]{term=a}\n"
    )
    assert ct.main(["expand", str(f)]) == 0
    out = capsys.readouterr().out
    assert r"${\color{#0072B2}x}$ and `$\term{a}{x}$` and ``[w]{term=a}``" in out
    assert "```markdown\n[w]{term=a} $\\term{a}{y}$\n```" in out
    assert out.endswith('<span style="color:#0072B2">w</span>\n')


def test_cli_expand_warns_on_termtext(tmp_path, capsys):
    f = tmp_path / "n.md"
    f.write_text("---\ncolorterms:\n  a: {color: blue}\n---\n\\termtext{a}{w}\n")
    assert ct.main(["expand", str(f)]) == 0
    assert "[words]{term=key}" in capsys.readouterr().err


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
    assert r"\defterm[HTML]{b}{AABBCC}" in ct.latex_preamble({"b": {"color": "#abc"}})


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
@pytest.mark.parametrize("method", ["mathml", "webtex", "plain"])
def test_filter_html_without_mathjax_or_katex(method):
    r = pandoc("html", "-s", f"--math-method={method}")
    assert r.returncode == 0
    if method != "plain":  # plain math can't draw \\frac at all, filter or not
        assert "Could not convert TeX math" not in r.stderr
    assert r"\texttip" not in r.stdout
    assert r"\class" not in r.stdout
    assert ".term-energy { color: #0072B2;" in r.stdout  # prose is still colored by CSS
    assert '<span class="term term-energy" title="energy at k">energy</span>' in r.stdout


@needs_pandoc
def test_filter_docx_keeps_equations(tmp_path):
    r = pandoc("docx", "-o", str(tmp_path / "out.docx"))
    assert r.returncode == 0
    assert "Could not convert TeX math" not in r.stderr


@needs_pandoc
def test_filter_markdown_passes_color_through():
    out = pandoc("gfm").stdout
    assert r"{\color{#0072B2}X_k}" in out


@needs_pandoc
def test_filter_color_mode_uses_inline_colors_with_mathjax():
    out = pandoc("html", "--math-method=mathjax", mode="color").stdout
    assert r"{\color{#0072B2}X_k}" in out
    assert r"\texttip" not in out


def run_filter(to, doc, *args):
    return subprocess.run(
        ["pandoc", "-f", "markdown", "-t", to, "--lua-filter", str(FILTER), *args],
        input=doc,
        capture_output=True,
        text=True,
        check=False,
    )


@needs_pandoc
def test_filter_three_digit_hex_for_latex():
    r = run_filter("latex", "---\ncolorterms:\n  b: {color: '#abc', dark: '#def'}\n---\nx\n", "-s")
    assert r"\definecolor{term-b}{HTML}{AABBCC}" in r.stdout


@needs_pandoc
def test_filter_three_digit_dark_hex_for_html():
    doc = "---\ncolorterms:\n  b: {color: '#abc', dark: '#def'}\n---\n[w]{term=b}\n"
    r = run_filter("html", doc, "-s", "--math-method=mathjax")
    assert "light-dark(#AABBCC, #DDEEFF)" in r.stdout


@needs_pandoc
def test_filter_markdown_strict_gets_no_tex_color():
    r = run_filter("markdown_strict", "---\ncolorterms:\n  a: {color: blue}\n---\n$\\term{a}{x}$\n")
    assert r"\color" not in r.stdout
    assert "Could not convert TeX math" not in r.stderr


@needs_pandoc
def test_filter_bad_mode_or_dark_fails():
    r = run_filter("html", "---\ncolorterms-mode: colour\n---\nx\n")
    assert r.returncode != 0
    assert "use auto, color or monochrome" in r.stderr
    r = run_filter("html", "---\ncolorterms:\n  b: {color: '#abcdef', dark: navy}\n---\nx\n")
    assert r.returncode != 0
    assert "not a hex code" in r.stderr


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
