---
type: llm
focus: { source: file, path: ate.qmd }
---

The file is a Quarto note on the average treatment effect, meant to follow a notation house style. Pass only if
all of these hold:

1. Expectations use the `\E` macro with square brackets, such as `\E[Y_i(1) - Y_i(0)]`; no `\mathbb{E}`, `E(`
   or `\text{E}`. Any variance is lowercase `\var[...]`, not `Var` or `\mathrm{Var}`.
2. Potential outcomes are written `Y_i(1)`, `Y_i(0)` (or `Y_i(w)`), with the assignment as a capital `W_i`.
3. The number of units is lowercase `n`, with treated and control counts like `n_1` and `n_0`. Capital `N` is not
   used for the units in the experiment.
4. The treated count is a sum of indicators written with the `\ind` macro, such as `\sum_{i=1}^{n} \ind\{W_i = 1\}`;
   not `I(...)`, `\mathbf{1}`, or `\mathbb{1}`.
5. Any conditioning bar is `\mid`, not a bare `|`.
6. The estimator carries a hat (`\hat\tau`), and the estimand does not.

Minor wording choices do not matter; fail only on a broken rule above.
