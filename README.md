# math-notation-plugin

Tools for Jeff's math notation house style. The first part is color-coded equations: one equation, a few
colored terms, and a sentence that names each term in the same color.

```
/plugin install math-notation-plugin@jrnold-plugin-marketplace
```

| Component | What it does |
|---|---|
| `references/color-equations.md` | The rules (CE1 to CE6), the palette, and a review checklist. |
| `skills/color-equations` | Plans, marks up, renders and checks colored equations; or reviews them. |
| `tools/colorterms/_extensions/colorterms/` | Quarto extension and Pandoc Lua filter: `\term{key}{...}` in math and `[text]{term=key}` in prose, for HTML (MathJax or KaTeX), PDF and Typst. `palette.json` is the palette's source of truth. |
| `tools/colorterms/latex/colorterms.sty` | The same macros for plain LaTeX, with a `monochrome` option. |
| `tools/colorterms/colorterms.py` | `check` (contrast and color-vision report), `expand` (for Obsidian and GitHub), `latex` (preamble lines), `install` (copy the extension or .sty into a project). |
| `tools/colorterms/examples/` | The DFT in Quarto, LaTeX and Markdown. |

Research behind the rules is in `~/jrnold-projects/math-notation/docs/notes/color-equations.md`.

## Quick start

```bash
CT=tools/colorterms
$CT/colorterms.py install quarto ~/myproject      # or: install latex ~/paper
$CT/colorterms.py check $CT/examples/dft.md        # palette check for a spec
$CT/colorterms.py expand $CT/examples/dft.md       # KaTeX/MathJax-only Markdown on stdout
quarto render $CT/examples/dft.qmd                 # after installing the extension next to it
```

`colorterms.py` is a uv script (`pyyaml` is its only dependency).

## Tests

```bash
uv run --with pytest --with pyyaml pytest -q tests
```

The filter tests need `pandoc`, the render test needs `quarto`, and the package tests need `pdflatex`; each is
skipped if missing.

## Gotchas

- KaTeX ignores `\class` unless `trust` is set, so KaTeX output uses `\color` with the light colors only: no
  dark-mode variant, no hover tip.
- Typst math has no `\color`, so Typst output colors prose and the legend but leaves math black.
- Pandoc's own HTML template follows the OS dark mode (`color-scheme: light dark`). The CSS uses
  `light-dark()` so term colors follow it; Quarto's dark theme is covered by `body.quarto-dark`.
- Latin Modern has no `■`, so the PDF legend draws a `\rule` swatch.
- The legend lists terms in alphabetical key order; Pandoc metadata maps do not keep their order.

## Changing the palette

Edit `palette.json` and the `\definecolor{ct-...}` lines in `colorterms.sty` together (a test checks they
match), run `colorterms.py check`, and bump `version` in `.claude-plugin/plugin.json`.
