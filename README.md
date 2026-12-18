# math-notation

[![lint](https://github.com/jrnold/math-notation/actions/workflows/lint.yml/badge.svg)](https://github.com/jrnold/math-notation/actions/workflows/lint.yml)
[![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fjrnold%2Fmath-notation%2Fmain%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version)](.claude-plugin/plugin.json)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Status: active.** Maintained and changing.

Jeff's math notation house style for statistics, ML and econometrics: the research behind it, and a Claude Code
plugin with macro preambles for the house style and its ML profile, and color-coded equations (one equation, a few
colored terms, and a sentence that names each term in the same color). The repo is its own plugin marketplace.

Moved here 2026-10-28 from two earlier private repos; both histories are merged in.

## Install

```text
/plugin marketplace add jrnold/math-notation
/plugin install math-notation-plugin@math-notation
```

For development, load it from a checkout: `claude --plugin-dir ~/code/math-notation`.

### Other agents

The two skills don't depend on Claude Code. Each skill folder is self-contained: its `SKILL.md`, its rules in
`references/`, and its tools in `scripts/`, with paths relative to the folder. Copy `skills/notation` or
`skills/color-equations` into any agent's skills folder that reads the Agent Skills format. The scripts need
Python 3.10+; `colorterms.py` also needs `uv`.

The copies in `skills/*/references` and `skills/*/scripts` are generated: edit `references/` and `tools/`, then run
`python3 tools/sync_skills.py`. A prek hook (`sync_skills.py --check`) fails on a stale copy.

  | Component                                         | What it does                                                                                                                                                                                    |
  | ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | `docs/notes/`                                     | Research and decisions: `notation-survey.md` (sources), `candidate-styles.md` (the styles and every decision), `color-equations.md` (color-coding research).                                    |
  | `references/notation.md`                          | The notation rules (N1 to N14), a common-fixes table, and a review checklist.                                                                                                                   |
  | `skills/notation`                                 | Writes, converts or reviews math in the house notation, and sets up the macros for Quarto, LaTeX or Obsidian.                                                                                   |
  | `references/color-equations.md`                   | The rules (CE1 to CE6), the palette, and a review checklist.                                                                                                                                    |
  | `skills/color-equations`                          | Plans, marks up, renders and checks colored equations; or reviews them.                                                                                                                         |
  | `tools/colorterms/_extensions/colorterms/`        | Quarto extension and Pandoc Lua filter: `\term{key}{...}` in math and `[text]{term=key}` in prose, for HTML (MathJax or KaTeX), PDF and Typst. `palette.json` is the palette's source of truth. |
  | `tools/colorterms/latex/colorterms.sty`           | The same macros for plain LaTeX, with a `monochrome` option.                                                                                                                                    |
  | `tools/colorterms/colorterms.py`                  | `check` (contrast and color-vision report), `expand` (for Obsidian and GitHub), `latex` (preamble lines), `install` (copy the extension or .sty into a project).                                |
  | `tools/colorterms/examples/`                      | The DFT in Quarto, LaTeX and Markdown.                                                                                                                                                          |
  | `tools/notation/_extensions/notation/macros.json` | House-style macros (`\E`, `\var`, `\cov`, `\T`, `\dd`, `\indep`, `\Normal`, ...) for the `house` profile and the `ml` profile. Source of truth.                                                 |
  | `tools/notation/_extensions/notation/`            | Quarto extension and Pandoc Lua filter that defines the macros for HTML (MathJax, KaTeX), PDF, and expands them in place for Typst, Word and GitHub Markdown.                                   |
  | `tools/notation/latex/jrnotation.sty`             | Generated LaTeX package: `\usepackage{jrnotation}`, or `[ml]` for the ML profile.                                                                                                               |
  | `tools/notation/obsidian/`                        | Generated preambles for Obsidian's Extended MathJax plugin (`preamble.sty`, `preamble-ml.sty`).                                                                                                 |
  | `tools/notation/build.py`                         | Regenerates the `.sty` and Obsidian preambles from `macros.json` (`--check` to test).                                                                                                           |

Research behind the color rules is in `docs/notes/color-equations.md`.

## Quick start

```bash
CT=tools/colorterms
$CT/colorterms.py install quarto ~/myproject      # or: install latex ~/paper
$CT/colorterms.py check $CT/examples/dft.md        # palette check for a spec
$CT/colorterms.py expand $CT/examples/dft.md       # KaTeX/MathJax-only Markdown on stdout
quarto render $CT/examples/dft.qmd                 # after installing the extension next to it
```

`colorterms.py` is a uv script (`pyyaml` is its only dependency).

## Notation macros

Styles have names, not letters: the **house style** is the default; the **ML profile** adds Murphy's `N`, `D` and
`\D` for ML-only documents; the **Bayesian shorthand** (BDA's `p(y | θ)`) is allowed inside the house style and
needs no macros. The **ML textbook** and **econometrics textbook** styles were rejected candidates and have no
preamble. Rationale: `docs/notes/candidate-styles.md`.

`tools/notation/install.py` copies the files into a project (`--force` replaces an existing install):

  | Target   | Setup                                                                                                                                                 |
  | -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
  | Quarto   | `python3 tools/notation/install.py quarto <project>`, then `filters: [notation]` and optionally `notation-profile: ml` in the front matter.           |
  | LaTeX    | `python3 tools/notation/install.py latex <dir>`, then `\usepackage{jrnotation}` or `\usepackage[ml]{jrnotation}`, after `unicode-math` if you use it. |
  | Obsidian | Install Extended MathJax, then `python3 tools/notation/install.py obsidian <vault> [--ml]`, which writes `preamble.sty` at the vault root.            |

To add or change a macro, edit `macros.json` (body must work in LaTeX, MathJax and KaTeX; add a `use` example),
run `python3 tools/notation/build.py`, and run the tests.

## Tests

```bash
uv run pytest -q
```

The filter tests need `pandoc`, the render test needs `quarto`, and the package tests need `pdflatex`; each is
skipped if missing. The pre-push hooks run the suite, and CI installs pandoc so the filter tests run there too; the quarto
and pdflatex tests run only locally. A pre-commit hook runs `build.py --check` when `tools/notation/` changes.

## Evals

`evals/` holds a `claude plugin eval` suite.

  | Skill           | Cases                                                                                                                                                                                                                                                                                                                                                                                                             |
  | --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | color-equations | writing (`write-bayes`), the four-term cap (`cap-terms`), reusing colors (`reuse-colors`), review without edits (`review-only`), the GitHub and Obsidian expand paths (`github-expand`, `obsidian-expand`), LaTeX (`latex-color`), and a plain LaTeX request that should not load the skill (`no-trigger`)                                                                                                        |
  | notation        | writing (`notation-write`), converting Imbens–Rubin and BDA notation (`notation-convert`), the ML profile and a causal note that stays in the house style (`notation-ml-profile`, `notation-mixed-stays-house`), review without edits (`notation-review`), LaTeX setup (`latex-notation-setup`), a clashing `\T` (`notation-macro-clash`), and a plot label that should not load the skill (`notation-near-miss`) |
  | both            | a colored equation in a house-notation document (`both-skills`)                                                                                                                                                                                                                                                                                                                                                   |

```bash
claude plugin eval . --scaffold --keep-temp --allow-tools Bash Write Edit --model claude-sonnet-5-5 \
  --judge-model sonnet
```

`--scaffold` is required: each case's `scaffold.sh` copies its `fixtures/` into the run's workspace and warms
uv's cache with `colorterms.py`'s dependencies, because the run's sandbox has no network. Add `--runs 1` for a
quick pass, or `--ablation none` to skip the no-plugin baseline arm. Results go to `evals/results/` (ignored).
`--judge-model sonnet` grades the rubrics with Sonnet: Haiku, the default, failed correct answers on the
multi-item rubrics. `--keep-temp` keeps each run's workspace and `trace.jsonl` (under the system temp folder, read-only); without
it the traces are deleted when the run ends, and a failing grader can't be traced back to what the agent did.

## Lint

The repo follows Jeff's lint baseline (prek hooks: ruff, ty, deptry, StyLua, luacheck, panache,
`claude plugin validate`, typos, gitleaks). Commits to `main` are blocked, so work on a branch.

```bash
just setup   # install the git hooks (once per clone)
just lint    # every hook, including the pre-push ones
just fix     # formatters and safe fixes
```

`luacheck` comes from Homebrew. CI skips it and `claude plugin validate`.

## Gotchas

- Notation: Quarto's PDF engine (LuaLaTeX with unicode-math) ignores `\boldsymbol`; the preamble maps it to
  `\symbfit`. `amssymb` clashes with unicode-math, so the `.sty` loads it only without unicode-math.

- Notation: symbol macros (`\R`, `\T`, `\e`, ...) have braced bodies so `\int_\R` and `X^\T` work.

- Notation: `\ind` (indicator, blackboard 1) has a different body per target: the character `𝟙` for MathJax,
  KaTeX and expansion (`\mathbb{1}` draws a plain 1 in KaTeX and MathJax 2, which have no blackboard digits),
  `\symbb{1}` under unicode-math and dsfont's `\mathds{1}` otherwise. `macros.json` entries may carry
  `bodies: {latex, katex}` for cases like this.

- Notation: KaTeX needs `\gdef` to share macros across formulas; the filter picks `\def` or `\gdef` by math method.

- KaTeX ignores `\class` unless `trust` is set, so KaTeX output uses `\color` with the light colors only: no
  dark-mode variant, no hover tip.

- Typst math has no `\color`, so Typst output colors prose and the legend but leaves math black. The same
  holds for HTML with MathML, webtex or plain math (prose is still colored by CSS), and for Word and other
  formats whose equations Pandoc converts itself: it drops `\color`, so the filter leaves math uncolored
  there rather than break the equation. Markdown output keeps `{\color{#hex}...}` for the renderer.

- Hover tips are plain text: math in a label shows as its source text without the `$`.

- `colorterms.py expand` uses the light colors only (one file can't follow the reader's theme). On a dark
  background such as GitHub's dark mode they fall below 4.5:1 contrast, so expanded notes are for light
  themes; the words naming each term (CE3) carry the meaning in dark mode.

- `expand` leaves code spans and fenced code alone, and leaves `\termtext` (the LaTeX macro) as is with a
  warning; in Markdown, colored prose is `[words]{term=key}`.

- `colorterms-mode: color` forces inline `{\color{#hex}...}` on HTML even with MathJax: no CSS class, hover
  tip or dark variant. Use it only where the page's stylesheet is dropped.

- Pandoc's own HTML template follows the OS dark mode (`color-scheme: light dark`). The CSS uses
  `light-dark()` so term colors follow it; Quarto's dark theme is covered by `body.quarto-dark`.

- Latin Modern has no `■`, so the PDF legend draws a `\rule` swatch.

- The legend lists terms in alphabetical key order; Pandoc metadata maps do not keep their order.

## Changing the palette

Edit `palette.json` and the `\definecolor{ct-...}` lines in `colorterms.sty` together (a test checks they
match), run `colorterms.py check`, and bump `version` in `.claude-plugin/plugin.json`.

## License

MIT, see [LICENSE](LICENSE).
