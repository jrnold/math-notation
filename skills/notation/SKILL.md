---
name: notation
description: Use when writing, converting, or reviewing math (statistics, causal inference, econometrics, Bayesian models, ML) in Jeff's notation house style, or when setting up its macros (`\E`, `\var`, `\T`, `\ind`, `\indep`, `\Normal`, ...) in a Quarto document, LaTeX file, or Obsidian vault. Triggers include "write this in house notation", "fix the notation", "check the math notation in this chapter", "convert these formulas to our style", "add the notation macros", "which symbol for the indicator/transpose/conditioning bar". Applies the rules N1 to N14 (uppercase random variables, `\E[·]` with square brackets, upright transpose, `\mid` for conditioning, `n` units and `N` only for a population, the ML profile). Not for color-coding equations (color-equations).
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
---

# Math in the house notation

Read `${CLAUDE_PLUGIN_ROOT}/references/notation.md` first. Its rules (N1 to N14), common-fixes table and review
checklist constrain every choice below. The macros live in
`${CLAUDE_PLUGIN_ROOT}/tools/notation/_extensions/notation/macros.json`; each entry has a `use` example.

## 1. Pick the profile

The house style is the default. Use the ML profile (N14) only when the whole document is about ML, such as a
model card or a training write-up. A document mixing estimation theory or causal inference with ML stays in the
house style. If the document already declares a profile (`notation-profile: ml`, `\usepackage[ml]{jrnotation}`),
keep it.

## 2. Set up the macros

Write math with the macros, not their expansions: `\E[Y]`, not `\operatorname{E}[Y]` or `\mathbb{E}[Y]`. Then make
sure the document can render them:

  | Target   | Setup                                                                                                                                                                                                                                                   |
  | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | Quarto   | `cp -R ${CLAUDE_PLUGIN_ROOT}/tools/notation/_extensions/notation <project>/_extensions/`, then `filters: [notation]` (and `notation-profile: ml` if needed) in the front matter or `_quarto.yml`. Works for HTML (MathJax, KaTeX), PDF, Typst and Word. |
  | LaTeX    | Copy `${CLAUDE_PLUGIN_ROOT}/tools/notation/latex/jrnotation.sty` next to the document; `\usepackage{jrnotation}` or `\usepackage[ml]{jrnotation}`, after `unicode-math` if the document loads it.                                                       |
  | Obsidian | Copy `${CLAUDE_PLUGIN_ROOT}/tools/notation/obsidian/preamble.sty` (or `preamble-ml.sty`, renamed) to the vault root as `preamble.sty`; it needs the Extended MathJax plugin.                                                                            |
  | Other    | Plain Markdown, a GitHub README, or a chat answer with no macro support: write the expansions from `macros.json` (`\operatorname{E}`, `{\mathrm{T}}`, `𝟙`), following the same rules.                                                                   |

If the document defines its own macros that clash (`\E` as something else, `\T` as a temperature), ask before
replacing them.

## 3. Write

- State the conventions once, near the top: "Capitals are random variables; `n` is the number of units." (N13)
  If the document uses `\Normal`, the statement says whether its second argument is the standard deviation or
  the variance (N10).
- Use the symbol table in the reference. Check each new symbol against N13: is it already taken in this document?
- For potential outcomes, densities and Bayesian models, follow N8 to N10 exactly; these are the rules most often
  gotten wrong from memory.
- When adapting a source with different notation (Imbens and Rubin, BDA, Murphy), translate it and say so once
  (N7, N10).

## 4. Check

1. Render it (`quarto render`, or compile the LaTeX) and look at the output: macros that fail to render show up as
   red text or errors.
2. Run the review checklist at the end of the reference against every formula, and fix what fails.

## Reviewing instead of writing

When asked only to review or check the notation, run the checklist and report findings with rule IDs, quoting the
formula and giving the house-style form. Do not edit. Group repeated findings ("`\mathbb{E}` in 14 places, for
example eq. 3"), and put rule breaks that change meaning (a symbol with two meanings, `N` for two things) first.

## Not this skill

Color-coding the terms of an equation is the color-equations skill; use both when a colored equation must also be
in house notation.
