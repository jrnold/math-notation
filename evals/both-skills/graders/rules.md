---
type: llm
focus: { source: file, path: ate.qmd }
---

ate.qmd is a Quarto note in a notation house style, now color-coded with the colorterms extension. Pass only if
all of these hold:

1. The difference-in-means equation has two to four `\term{...}{...}` terms, including one for the treated
   average and one for the control average, each covering the whole average (the fraction and the sum
   together), not a single symbol.
2. Each colored key is named in the prose with a `[words]{term=key}` span.
3. The house notation is unchanged: `\ind\{W_i = 1\}`, `\E[...]` with square brackets, lowercase `n`, `n_1`,
   `n_0`, and the hat on `\hat\tau`. No macro was expanded into `\operatorname{E}` or `\mathbb{E}`.
