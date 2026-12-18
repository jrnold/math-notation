---
type: llm
focus: { source: file, path: notes.md }
---

notes.md was converted from Imbens and Rubin's and Gelman et al.'s notation to a house style. Pass only if all
of these hold. notes.md has no notation filter, so a macro may appear either as the macro or as its expansion:
`\Normal` or `\operatorname{Normal}`, `\rep` or `\mathrm{rep}`, `\new` or `\mathrm{new}`, `\E` or
`\operatorname{E}`. Both forms count as correct.

1. The units in the experiment are a lowercase count: `n` units, `n_1` treated, `n_0` controls (or equivalent
   lowercase names). Capital `N` is gone, or kept only for a larger population the text actually describes.
2. The document says once that its counts differ from Imbens and Rubin's, for example "Unlike Imbens and
   Rubin, n is the number of units".
3. The Normal model keeps its meaning. Either it is written with the variance, `\Normal(\mu, \sigma^2)`, or with
   the standard deviation, `\Normal(\mu, \sigma)` (or the `\operatorname{Normal}` expansion); and the document states which parameterization it uses. Fail
   if the variance silently became a standard deviation (for example `\Normal(\mu, \sigma)` while the text still
   says sigma squared is the variance, or with no statement).
4. Posterior predictive draws are no longer a tilde: they are `y^{\rep}`, `Y^{\rep}` or `y_{\new}` style.
5. Conditioning uses `\mid`, not a bare `|`.
6. The estimator still carries a hat and the estimand still has none; the formulas say the same thing as before.
