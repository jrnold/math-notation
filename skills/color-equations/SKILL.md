---
name: color-equations
description: Use when asked to color-code or colorize the terms of an equation so each term is explained, Riffle/BetterExplained style ("color-code this formula", "make the DFT colorful", "highlight the terms of this equation", "explain this equation with colors"), or to review colored equations in a Quarto document, LaTeX file, or Markdown note (Obsidian, GitHub). Applies rules for few terms, one meaning per color and never color alone, with a contrast- and colorblind-checked palette. Not for notation or symbol fixes (notation), code syntax highlighting, or chart and plot colors.
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
---

# Color-code an equation

Paths below are relative to this skill's folder. The rules (CE1 to CE6) and the review checklist are in
`references/color-equations.md`; read it first. The CLI is `scripts/colorterms.py`, a uv script: run it as
`<this skill's folder>/scripts/colorterms.py` with `uv` on the path. If `uv` is missing, tell the user; don't work
around the CLI.

The macros `\term`, `\termtext` and `\defterm` and the Quarto filter come from the files that
`colorterms.py install` copies. Never define them yourself (no `\newcommand{\term}`).

**Only reviewing?** Go to "Reviewing instead of writing" below.

## 1. Decide what to color

Before touching markup, write down, for each equation:

- The sentence that explains it, naming each part ("To find the energy at a frequency, spin the signal around a
  circle at that frequency and average the points"). If there is no such sentence, write one; color without
  it fails CE3.
- The terms that sentence names. These, and only these, get colors (CE1).
- The subexpression each term covers, operators included (CE4).

If the document already has colored terms, reuse their keys and colors (CE2). Reusing a color for something new
is the commonest mistake.

## 2. Write the spec

One key per term. Use palette names (CE5); keep the same key and color everywhere in the document. Use a hex code
(with an optional `dark:` variant) only when the user asks.

```yaml
colorterms:
  energy:  {color: blue,      label: "energy at frequency $k$"}
  spin:    {color: vermilion, label: "spin around the circle"}
  signal:  {color: green,     label: "the signal"}
  average: {color: purple,    label: "average over the points"}
```

## 3. Set up the target

Run the install step first; it puts the macros or the filter in the project.

  | Target                    | Setup                                                                                                                                                                                                                                                                                                                                                                 |
  | ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | Quarto (HTML, PDF, Typst) | `colorterms.py install quarto <project dir>`, then add `filters: [colorterms]` and the `colorterms:` spec to the front matter (or `_quarto.yml`). Optional `::: colorterms-legend` / `:::` block for a swatch legend. With `html-math-method: katex`, colors work but without dark-mode variants. Typst colors prose only; tell the user the equations will be plain. |
  | Plain Pandoc              | `pandoc doc.md --lua-filter <ext dir>/colorterms.lua ...`, where `<ext dir>` is the folder `install quarto` wrote.                                                                                                                                                                                                                                                    |
  | LaTeX                     | `colorterms.py install latex <dir of the .tex file>`, which copies `colorterms.sty`; `\usepackage{colorterms}`. Save the spec as a YAML file (`terms.yml`) and put the output of `colorterms.py latex terms.yml` in the preamble: one `\defterm{key}{ct-blue}` per key.                                                                                               |
  | Obsidian                  | Keep the source with the spec, and write a rendered copy: `colorterms.py expand note.src.md -o note.md` (prose becomes HTML spans).                                                                                                                                                                                                                                   |
  | GitHub Markdown           | `colorterms.py expand doc.src.md --prose math -o doc.md`. GitHub strips `style` attributes, so prose colors become inline math.                                                                                                                                                                                                                                       |

For Obsidian and GitHub, say which file is the source; edits to the expanded copy are lost on the next expand.
The expanded copy uses the light colors only, which fall below 4.5:1 contrast on a dark theme; say so when
the reader may use dark mode, and make sure the prose names each term (CE3).

Word (docx) and other formats whose equations Pandoc converts itself drop math color, and prose stays plain too.
Tell the user, and suggest PDF or HTML for a colored document.

## 4. Mark up the source

Math: `\term{key}{subexpression}`. Prose: `[words]{term=key}` in Markdown, `\termtext{key}{words}` in LaTeX. Terms
may nest.

```markdown
$$
\term{energy}{X_k} = \term{average}{\frac{1}{N}\sum_{n=0}^{N-1}} \term{signal}{x_n}\,\term{spin}{e^{-2\pi i k n/N}}
$$

To find the [energy]{term=energy} at a frequency, [spin]{term=spin} the [signal]{term=signal} around a circle
at that frequency and [average]{term=average} the points along the path.
```

In LaTeX, each color is also `term-<key>`, so `annotate-equations` can use it: `\eqnmarkbox[term-energy]{n1}{X_k}`.

## 5. Check

1. Run `colorterms.py check <spec>` and fix what it reports. The spec is the `.qmd` or `.md` file itself, or the
   YAML spec file for LaTeX. Always run it, palette names or not.
2. Render it if you can: `quarto render` to HTML and PDF, or compile the LaTeX. Look at the output, not just the
   source. If Quarto or TeX isn't installed, say the output wasn't rendered.
3. Render once with `colorterms-mode: monochrome` (Quarto/Pandoc) or `\usepackage[monochrome]{colorterms}`
   (LaTeX). Every colored term must still be identifiable from the text or labels (CE3).
4. Run the review checklist at the end of `references/color-equations.md`, and fix what fails.

## Reviewing instead of writing

Do not edit, install or render. For each file under review:

1. Run `colorterms.py check <spec>` (the `.qmd` or `.md` file, or the YAML spec next to a `.tex` file) and include
   its output in the report. Don't skip this. A `.tex` file with no spec file: check that every `\defterm` color is
   a palette name (`ct-blue`, `ct-vermilion`, `ct-green`, `ct-purple`), and report any other color under CE5.
2. Run the review checklist at the end of `references/color-equations.md` against every colored equation and
   its prose, judging monochrome readability (CE3) from the source.
3. Report findings with rule IDs, quoting the equation or sentence.

## Errors

- `'x' is used but not defined`: a `\term{x}` or `term=x` has no spec entry. Add it or fix the typo.
- `unbalanced braces after \term{x}`: the subexpression argument is missing a `}`.
- `unknown color`: use a palette name or a `#rrggbb` code.
