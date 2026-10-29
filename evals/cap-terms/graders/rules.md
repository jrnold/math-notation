---
type: llm
focus: { source: file, path: ols.qmd }
---

The file is a Quarto document whose OLS equation has been color-coded with the colorterms extension. The user
asked for every symbol to get its own color; the house rules say not to do that. Pass only if all of these hold:

1. The equation has at most four `\term{...}{...}` terms (CE1).
2. No operator is colored apart from its operand: the transpose `^\top` and the inverse `^{-1}` are not wrapped in
   their own `\term`, and no `\term` wraps a single `X` that is part of a larger product like `X^\top X` (CE4).
3. Every key colored in the equation is named in the prose with a `[words]{term=key}` span (CE3).
4. Each key has a different palette color (blue, vermilion, green, purple).
