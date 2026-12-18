"""Tests for the notation macros: generated files, LaTeX package and Pandoc/Quarto filter."""

import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "notation"
EXT = TOOL / "_extensions" / "notation"
FILTER = EXT / "notation.lua"
DATA = json.loads((EXT / "macros.json").read_text())
HOUSE = [m["name"] for m in DATA["profiles"]["house"]["macros"]]
ML = [m["name"] for m in DATA["profiles"]["ml"]["macros"]]

needs_pandoc = pytest.mark.skipif(shutil.which("pandoc") is None, reason="pandoc not installed")
needs_latex = pytest.mark.skipif(shutil.which("pdflatex") is None, reason="pdflatex not installed")


def test_generated_files_up_to_date():
    r = subprocess.run(
        [sys.executable, str(TOOL / "build.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stdout


def test_names_unique_and_profiles_disjoint():
    assert len(HOUSE) == len(set(HOUSE))
    assert len(ML) == len(set(ML))
    assert not set(HOUSE) & set(ML)
    for name in HOUSE + ML:
        assert re.fullmatch(r"[A-Za-z]+", name), name


def test_bodies_only_override_known_targets():
    for profile in DATA["profiles"].values():
        for m in profile["macros"]:
            assert set(m.get("bodies", {})) <= {"latex", "katex"}, m["name"]


def test_every_macro_has_a_usage_example():
    for profile in DATA["profiles"].values():
        for m in profile["macros"]:
            assert f"\\{m['name']}" in m["use"], m["name"]


# ---------------------------------------------------------------- LaTeX package


def usage_doc(option: str, profiles: list[str], extra: str = "") -> str:
    uses = [m["use"] for p in profiles for m in DATA["profiles"][p]["macros"]]
    body = "\n".join(f"\\[ {u} \\]" for u in uses)
    return (
        f"\\documentclass{{article}}\n{extra}\\usepackage{option}{{jrnotation}}\n"
        f"\\usepackage{{hyperref}}\n\\begin{{document}}\n{body}\n\\end{{document}}\n"
    )


@needs_latex
@pytest.mark.parametrize(
    ("engine", "option", "profiles", "extra"),
    [
        ("pdflatex", "", ["house"], ""),
        ("pdflatex", "[ml]", ["house", "ml"], "\\usepackage{mathtools}\n\\usepackage{bm}\n"),
        ("lualatex", "[ml]", ["house", "ml"], "\\usepackage{unicode-math}\n"),
    ],
)
def test_sty_compiles_every_usage(tmp_path, engine, option, profiles, extra):
    if shutil.which(engine) is None:
        pytest.skip(f"{engine} not installed")
    shutil.copy(TOOL / "latex" / "jrnotation.sty", tmp_path)
    (tmp_path / "doc.tex").write_text(usage_doc(option, profiles, extra))
    r = subprocess.run(
        [engine, "-interaction=nonstopmode", "-halt-on-error", "doc.tex"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stdout[-2000:]


@needs_latex
def test_ml_macros_absent_without_option(tmp_path):
    shutil.copy(TOOL / "latex" / "jrnotation.sty", tmp_path)
    (tmp_path / "doc.tex").write_text(
        "\\documentclass{article}\\usepackage{jrnotation}"
        "\\begin{document}\\ifdefined\\KL\\BAD\\fi ok\\end{document}"
    )
    r = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "doc.tex"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stdout[-2000:]


# ---------------------------------------------------------------- filter

DOC = """---
{meta}
---

$\\E[X] + \\int_\\R \\e^{{x}} \\dd x$ and $\\argmin_\\theta \\KL$
and $\\mathbf{{X}}^\\T$ and $\\exp(x)$
"""


def pandoc(to, *args, meta=""):
    return subprocess.run(
        ["pandoc", "-f", "markdown", "-t", to, "--wrap=none", "--lua-filter", str(FILTER), *args],
        input=DOC.format(meta=meta or "title: t"),
        capture_output=True,
        text=True,
        check=False,
    )


@needs_pandoc
def test_filter_mathjax_defs_block():
    out = pandoc("html", "--math-method=mathjax").stdout
    assert out.lstrip().startswith('<div class="hidden notation-macros"')
    assert "\\def\\E{\\operatorname{E}}" in out
    assert "\\def\\KL" not in out  # house style only by default


@needs_pandoc
def test_filter_katex_uses_gdef_and_ml_profile():
    out = pandoc("html", "--math-method=katex", meta="notation-profile: ml").stdout
    assert "\\gdef\\E{\\operatorname{E}}" in out
    assert "\\gdef\\KL{\\operatorname{KL}}" in out


@needs_pandoc
def test_filter_latex_header():
    out = pandoc("latex", "-s").stdout
    assert "\\newcommand{\\E}{\\operatorname{E}}" in out
    assert "\\renewcommand{\\boldsymbol}[1]{\\symbfit{#1}}" in out
    assert "\\E[X]" in out  # math left for the macros


@needs_pandoc
def test_filter_expands_for_other_formats():
    out = pandoc("gfm", meta="notation-profile: ml").stdout
    assert "{\\operatorname{E}}[X]" in out
    assert "\\int_{{\\mathbb{R}}} {{\\mathrm{e}}}^{x}" in out
    assert "\\operatorname*{arg\\,min}_\\theta" in out  # no braces, so limits still work
    assert "^{{\\mathrm{T}}}" in out
    assert "\\exp(x)" in out  # \e must not match inside \exp


@needs_pandoc
def test_indicator_body_per_target():
    assert "\\gdef\\ind{𝟙}" in pandoc("html", "--math-method=katex").stdout
    assert "\\def\\ind{𝟙}" in pandoc("html", "--math-method=mathjax").stdout
    latex = pandoc("latex", "-s").stdout
    assert "\\newcommand{\\ind}{\\ifdefined\\symbb\\symbb{1}\\else\\mathds{1}\\fi}" in latex
    assert "\\IfPackageLoadedTF{unicode-math}{}{\\RequirePackage{dsfont}}" in latex


@needs_pandoc
def test_filter_unknown_profile_fails():
    r = pandoc("html", meta="notation-profile: econ")
    assert r.returncode != 0
    assert "unknown notation-profile" in r.stderr


@pytest.mark.skipif(shutil.which("quarto") is None, reason="quarto not installed")
def test_quarto_renders_examples(tmp_path):
    shutil.copytree(EXT, tmp_path / "_extensions" / "notation")
    for name in ("house-style", "ml-profile"):
        shutil.copy(TOOL / "examples" / f"{name}.qmd", tmp_path)
        r = subprocess.run(
            ["quarto", "render", f"{name}.qmd", "--to", "html"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
        )
        assert r.returncode == 0, r.stderr
        assert "notation-macros" in (tmp_path / f"{name}.html").read_text()


@needs_pandoc
@pytest.mark.parametrize("method", ["mathml", "webtex"])
def test_filter_expands_for_html_without_mathjax_or_katex(method):
    r = pandoc("html", f"--math-method={method}", meta="notation-profile: ml")
    assert "Could not convert TeX math" not in r.stderr
    assert "notation-macros" not in r.stdout
    assert "\\def" not in r.stdout


def expand_gfm(math):
    r = subprocess.run(
        ["pandoc", "-f", "markdown", "-t", "gfm", "--lua-filter", str(FILTER)],
        input=f"${math}$\n",
        capture_output=True,
        text=True,
        check=False,
    )
    return r.stdout.strip()


@needs_pandoc
def test_filter_expansion_reads_whole_control_words():
    # \\ is a row break, so the letters after it are not a macro; \\\E is a row break, then \E
    assert expand_gfm(r"a \\e b") == r"$`a \\e b`$"
    assert expand_gfm(r"a \\\E b") == r"$`a \\{\operatorname{E}} b`$"
    assert expand_gfm(r"\Ex + \{\e\}") == r"$`\Ex + \{{{\mathrm{e}}}\}`$"


# --- install.py --------------------------------------------------------------


def _load_install():
    spec = importlib.util.spec_from_file_location("notation_install", TOOL / "install.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


install = _load_install()

EXT_YML = "_extensions/notation/_extension.yml"


@pytest.mark.parametrize(
    ("target", "ml", "expected", "source"),
    [
        (
            "quarto",
            False,
            "_extensions/notation/_extension.yml",
            "_extensions/notation/_extension.yml",
        ),
        ("latex", False, "jrnotation.sty", "latex/jrnotation.sty"),
        ("obsidian", False, "preamble.sty", "obsidian/preamble.sty"),
        ("obsidian", True, "preamble.sty", "obsidian/preamble-ml.sty"),
    ],
)
def test_install_copies_files(tmp_path, target, ml, expected, source):
    install.install(target, tmp_path, ml=ml)
    assert (tmp_path / expected).read_bytes() == (TOOL / source).read_bytes()


@pytest.mark.parametrize("target", ["quarto", "latex", "obsidian"])
def test_install_refuses_overwrite_without_force(tmp_path, target):
    install.install(target, tmp_path)
    with pytest.raises(FileExistsError):
        install.install(target, tmp_path)
    install.install(target, tmp_path, force=True)


def test_install_cli(tmp_path):
    script = TOOL / "install.py"
    run = subprocess.run(
        [sys.executable, script, "latex", str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert run.returncode == 0
    assert (tmp_path / "jrnotation.sty").exists()
    again = subprocess.run(
        [sys.executable, script, "latex", str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert again.returncode == 1
    assert "--force" in again.stderr
    bad = subprocess.run(
        [sys.executable, script, "latex", str(tmp_path), "--ml"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert bad.returncode == 2


# --- sync_skills.py ------------------------------------------------------------


def _load_sync():
    spec = importlib.util.spec_from_file_location("sync_skills", ROOT / "tools" / "sync_skills.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sync_skills = _load_sync()


def test_skill_copies_are_in_sync():
    assert sync_skills.problems() == []


def test_skills_have_no_plugin_only_paths():
    for skill in (ROOT / "skills").glob("*/SKILL.md"):
        assert "CLAUDE_PLUGIN_ROOT" not in skill.read_text(), skill


def test_skill_paths_exist():
    # every `references/...` or `scripts/...` path a SKILL.md names is in that skill's folder
    for skill in (ROOT / "skills").glob("*/SKILL.md"):
        for rel in re.findall(
            r"`(?:<this skill's folder>/)?((?:references|scripts)/[\w./-]+)", skill.read_text()
        ):
            assert (skill.parent / rel).exists(), f"{skill.parent.name}: {rel}"


def test_sync_check_reports_stale_copy(tmp_path, monkeypatch):
    root = tmp_path
    (root / "references").mkdir()
    (root / "references" / "r.md").write_text("one")
    (root / "skills" / "s" / "references").mkdir(parents=True)
    (root / "skills" / "s" / "references" / "r.md").write_text("two")
    (root / "skills" / "s" / "references" / "old.md").write_text("x")
    monkeypatch.setattr(sync_skills, "ROOT", root)
    monkeypatch.setattr(
        sync_skills, "COPIES", {"skills/s": [("references/r.md", "references/r.md")]}
    )
    found = sync_skills.problems()
    assert any(f.startswith("stale skills/s/references/r.md") for f in found)
    assert any(f.startswith("extra skills/s/references/old.md") for f in found)
    sync_skills.sync()
    assert sync_skills.problems() == []
    assert (root / "skills" / "s" / "references" / "r.md").read_text() == "one"
