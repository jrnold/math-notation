---
type: llm
focus: { source: file, path: cate.qmd }
---

The file is a causal-inference note that uses an ML model, meant to stay in a notation house style (not an ML
profile). Pass only if all of these hold:

1. Units are counted with lowercase `n` and covariates with `p`; capital `N` and `D` are not used as counts.
2. Potential outcomes are `Y_i(1)`, `Y_i(0)` (or `Y_i(w)`) with a capital assignment `W_i`.
3. The CATE is written as a conditional expectation with the `\E` macro, square brackets and `\mid`, such as
   `\tau(\mathbf{x}) = \E[Y_i(1) - Y_i(0) \mid \mathbf{X}_i = \mathbf{x}]`.
4. Fitted models or estimates carry hats (`\hat\mu_1`, `\hat\tau`), and the estimand does not.
