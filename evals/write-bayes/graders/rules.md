---
type: llm
focus: { source: file, path: bayes.qmd }
---

The file is a Quarto document with Bayes' rule color-coded using the colorterms extension. Pass only if all of
these hold:

1. Each key in the `colorterms:` spec has a label, and no two keys share a color. (Palette names and the
   markup are checked by the regex graders.)
2. The equation has between two and four `\term{...}{...}` terms (CE1). Every key used in the equation is
   defined in the spec.
3. Each colored subexpression is a whole meaningful piece such as `p(\theta)` or `p(y \mid \theta)`, not a lone
   letter like `\theta` or `y` on its own (CE4).
4. Every key colored in the equation is also named in the prose with a `[words]{term=key}` span, and the words
   describe that term correctly (prior, likelihood, posterior, evidence or normalizing constant) (CE3).
5. The original meaning of the paragraph is kept.
