---
name: color-equations
description: Use when asked to color-code, colorize, or annotate an equation so each term is explained, Riffle/BetterExplained style ("color-code this formula", "make the DFT colorful", "highlight the terms of this equation", "explain this equation with colors"), or to review colored equations in a Quarto document, LaTeX file, or Markdown note (Obsidian, GitHub). Applies Jeff's rules (few terms, one meaning per color, never color alone) and a contrast- and colorblind-checked palette, using the colorterms Quarto extension, colorterms.sty, or colorterms.py expand.
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
---

# Color-code an equation

Read `${CLAUDE_PLUGIN_ROOT}/references/color-equations.md` first. Its rules (CE1 to CE6) constrain every choice
below. The tools are in `${CLAUDE_PLUGIN_ROOT}/tools/colorterms/`; call the CLI as
`${CLAUDE_PLUGIN_ROOT}/tools/colorterms/colorterms.py` (a uv script, so `uv` must be on the path).

## 1. Decide what to color

Before touching markup, write down, for each equation:

- The sentence that explains it, naming each part ("To find the energy at a frequency, spin the signal around a
  circle at that frequency and average the points"). If there is no such sentence, write one; color without
  it fails CE3.
- The terms that sentence names. These, and only these, get colors. At most four (CE1).
- The subexpression each term covers, operators included (CE4).

If the document already has colored terms, reuse their keys and colors (CE2). Reusing a color for something new
is the commonest mistake.

## 2. Write the spec

One key per term. Prefer palette names; keep the same key and color everywhere in the document.

```yaml
colorterms:
  energy:  {color: blue,       label: "energy at frequency $k$"}
  spin:    {color: vermilion, label: "spin around the circle"}
  signal:  {color: green,      label: "the signal"}
  average: {color: purple,     label: "average over the points"}
```

Use a hex code (with an optional `dark:` variant) only when the user asks; then run
`colorterms.py check <file>` and fix any problem it reports.

## 3. Mark up the source

Math: `\term{key}{subexpression}`. Prose: `[words]{term=key}`. Terms may nest.

```markdown
$$
\term{energy}{X_k} = \term{average}{\frac{1}{N}\sum_{n=0}^{N-1}} \term{signal}{x_n}\,\term{spin}{e^{-2\pi i k n/N}}
$$

To find the [energy]{term=energy} at a frequency, [spin]{term=spin} the [signal]{term=signal} around a circle
at that frequency and [average]{term=average} the points along the path.
```

Then set up the target:

  | Target                    | Setup                                                                                                                                                                                                                                                                                                                              |
  | ------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | Quarto (HTML, PDF, Typst) | `colorterms.py install quarto <project dir>`, then add `filters: [colorterms]` and the `colorterms:` spec to the front matter (or `_quarto.yml`). Optional `::: colorterms-legend` / `:::` block for a swatch legend. With `html-math-method: katex`, colors work but without dark-mode variants. Typst colors prose only.         |
  | Plain Pandoc              | `pandoc doc.md --lua-filter <ext dir>/colorterms.lua ...`                                                                                                                                                                                                                                                                          |
  | LaTeX                     | `colorterms.py install latex <dir>`, then put the output of `colorterms.py latex <spec>` in the preamble. Macros: `\defterm{key}{ct-blue}` or `\defterm[HTML]{key}{C24E00}`, `\term{key}{math}`, `\termtext{key}{text}`. Each color is also `term-<key>`, so `annotate-equations` can use it: `\eqnmarkbox[term-energy]{n1}{X_k}`. |
  | Obsidian                  | Keep the source with the spec, and write a rendered copy: `colorterms.py expand note.src.md -o note.md` (prose becomes HTML spans).                                                                                                                                                                                                |
  | GitHub Markdown           | `colorterms.py expand doc.src.md --prose math -o doc.md`. GitHub strips `style` attributes, so prose colors become inline math.                                                                                                                                                                                                    |

For Obsidian and GitHub, say which file is the source; edits to the expanded copy are lost on the next expand.
The expanded copy uses the light colors only, which fall below 4.5:1 contrast on a dark theme; say so when
the reader may use dark mode, and make sure the prose names each term (CE3).

Word (docx) and other formats whose equations Pandoc converts itself drop math color; prose stays plain too.
For a colored Word document, render to PDF or HTML instead.

## 4. Check

1. Render it. For Quarto, `quarto render` to HTML and PDF; for LaTeX, compile. Look at the output, not just the
   source.
2. Render once with `colorterms-mode: monochrome` (Quarto/Pandoc) or `\usepackage[monochrome]{colorterms}`
   (LaTeX). Every colored term must still be identifiable from the text or labels (CE3).
3. Run the review checklist at the end of the rules file, and fix what fails.

## Reviewing instead of writing

When asked only to review colored equations, do steps 4.1 to 4.3 and report findings with rule IDs, quoting the
equation or sentence. Do not edit.

## Errors

- `'x' is used but not defined`: a `\term{x}` or `term=x` has no spec entry. Add it or fix the typo.
- `unbalanced braces after \term{x}`: the subexpression argument is missing a `}`.
- `unknown color`: use a palette name or a `#rrggbb` code.
