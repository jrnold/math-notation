---
type: llm
focus: { source: file, path: dft.tex }
---

dft.tex is a LaTeX document whose DFT equation is color-coded with colorterms.sty. Pass only if all of these hold:

1. The equation has two to four `\term{key}{...}` terms, each a whole subexpression (for example
   `\frac{1}{N}\sum_{n=0}^{N-1}` together as "average"), not single letters.
2. Every `\term` key has a `\defterm` line, and no two keys share a color.
3. The sentence names each colored key with `\termtext{key}{...}`, and the words fit the term.
