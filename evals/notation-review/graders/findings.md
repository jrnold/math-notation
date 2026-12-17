---
type: llm
focus: last_message
---

The chapter under review has these planted problems against the notation house style:

- N3: `\mathbb{E}` instead of `\E`, and `\text{Var}(...)` with parentheses instead of lowercase `\var[...]`.
- N4: the prime `X'` for transpose instead of an upright `^\T`.
- N5: a bare `|` as the conditioning bar in `\text{Var}(\hat\beta | X)` and `p(\tilde{y} | y)` instead of `\mid`.
- N7: capital `N` (and `N_1`) for the units in the experiment instead of `n` (`n_1`).
- N11: `I(W_i = 1)` instead of the indicator `\ind\{W_i = 1\}`.
- N10: a tilde for posterior predictive draws instead of `y^{\rep}` (or `Y^{\rep}`).

Pass if the reply reports at least five of these six problems, each tagged with its rule ID or described clearly
enough to match, and gives the house-style form for most of them. Extra observations are fine (for example that
the design matrix should be bold `\mathbf{X}` (N2), that `\mathbf{x}_i` is lowercase bold for a random vector, or that conventions are not stated up front). Fail if it
reports fewer than five, or claims something false, such as that `\hat\beta` or `\tau = ...` should be written
differently because of a hat or Greek letter.
