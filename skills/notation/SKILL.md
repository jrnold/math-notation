---
name: notation
description: Use when writing, converting, or reviewing math notation in the house style for statistics, causal inference, econometrics, Bayesian models and ML, or when installing its macros (`\E`, `\var`, `\T`, `\ind`, `\Normal`, ...) in a Quarto document, LaTeX file, or Obsidian vault. Triggers include "write this in house notation", "fix the notation", "check the math notation in this chapter", "convert these formulas to our style", "add the notation macros", "which symbol for the indicator/transpose/conditioning bar". Not for color-coding the terms of an equation (color-equations), plot or axis labels, or general LaTeX help.
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
---

# Math in the house notation

Paths below are relative to this skill's folder. The rules are in `references/notation.md`: rules N1 to N14, a
common-fixes table, and the review checklist at the end. The macros are in
`scripts/_extensions/notation/macros.json`; each entry has a `use` example and its expansion.

**Only reviewing?** If asked to review or check notation without changing it, go to "Reviewing instead of
writing" below and skip the setup.

## 1. Pick the profile and how to write the macros

The house style is the default. Use the ML profile (N14) only when the whole document is about ML, such as a
model card or a training write-up. A document mixing estimation theory or causal inference with ML stays in the
house style. If the document already declares a profile (`notation-profile: ml`, `\usepackage[ml]{jrnotation}`),
keep it.

Then decide from the target whether to write macros or their expansions:

- **The target renders the macros** (a Quarto document with the notation filter, LaTeX with `jrnotation`, an
  Obsidian vault with the preamble, or one you are about to set up in step 2): write the macros, `\E[Y]`, not
  `\operatorname{E}[Y]` or `\mathbb{E}[Y]`.
- **It doesn't** (a plain `.md` file with no notation filter, a GitHub README, a chat answer): write the
  expansions from `macros.json`, such as `\operatorname{E}`, `{\mathrm{T}}`, `\operatorname{Normal}`,
  `\mathrm{rep}` and `𝟙`, following the same rules. Never put a macro in a file that can't render it. When
  converting such a file, keep it that way unless the user asks for the macros to be set up.

## 2. Set up the macros (files that will be rendered)

Skip this for chat answers and for files that stay without macro support. First check whether the document is
already set up: `_extensions/notation/` and `filters: [notation]` for Quarto, `jrnotation.sty` next to the file
and `\usepackage{jrnotation}` for LaTeX, `preamble.sty` at the vault root for Obsidian. If not, run the
installer; setup is not done until it has run, because a filter or package that isn't installed doesn't render.
Don't copy or retype the files by hand.

```bash
python3 <this skill's folder>/scripts/install.py quarto|latex|obsidian <dir> [--ml] [--force]
```

  | Target   | Setup                                                                                                                                                                                            |
  | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
  | Quarto   | `install.py quarto <project dir>`, then `filters: [notation]` (and `notation-profile: ml` if needed) in the front matter or `_quarto.yml`. Works for HTML (MathJax, KaTeX), PDF, Typst and Word. |
  | LaTeX    | `install.py latex <dir of the .tex file>`, then `\usepackage{jrnotation}` or `\usepackage[ml]{jrnotation}`, after `unicode-math` if the document loads it.                                       |
  | Obsidian | `install.py obsidian <vault root>` (add `--ml` for the ML profile) writes `preamble.sty`; it needs the Extended MathJax plugin.                                                                  |

If the document defines its own macro with a house macro's name (`\E` as an energy, `\T` as a temperature), ask
the user before changing it. If you can't ask, don't turn on the house macros: leave the document's definition,
write the house symbols as expansions, and say in your reply which name clashed and why you left it.

## 3. Write

- State the conventions once, near the top (N13): "Capitals are random variables; `n` is the number of units."
  If the document uses the Normal distribution, the statement says whether its second argument is the standard
  deviation or the variance (N10).
- Take symbols from the rules and the common-fixes table. Check each new symbol against N13: is it already taken
  in this document?
- Follow N8 to N10 exactly for potential outcomes, densities and Bayesian models.
- When adapting a source with different notation (Imbens and Rubin, BDA, Murphy), translate it and say so once
  (N7, N10).

## 4. Check

1. Render it if you can (`quarto render`, or compile the LaTeX) and look at the output. In HTML, a macro that
   doesn't render shows as red text; in PDF and Typst the build fails with an undefined control sequence. If
   Quarto or TeX isn't installed, say in your reply that the output wasn't rendered.
2. Run the review checklist at the end of `references/notation.md` against every formula, and fix what fails.

## Reviewing instead of writing

Read `references/notation.md`, then run its review checklist against every formula. Report findings with rule
IDs, quoting the formula and giving the house-style form. Do not edit, install or render. Group repeated findings
("`\mathbb{E}` in 14 places, for example eq. 3"), and put rule breaks that change meaning (a symbol with two
meanings, `N` for two things) first.

## With color-equations

When a colored equation must also be in house notation, write and check the notation with this skill first, then
color it with the color-equations skill. Its `\term{key}{...}` wraps the house-style subexpressions unchanged.
