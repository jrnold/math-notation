# Candidate house styles

Status 2026-10-27. Draft for review. Each style is a coherent set of choices drawn from a source
tradition, shown on the same four formulas so the differences are visible. Sources and the claim-level
evidence are in `notation-survey.md`.

Names (2026-10-28): the styles were lettered A to D; they now have names. The house style is the default, the ML
profile is a variant of it for ML-only documents, the Bayesian shorthand is an abbreviation allowed inside it, and the
ML textbook and econometrics textbook styles are rejected candidates kept for reference. In code the profiles are
`house` and `ml`.

Test formulas: (1) OLS estimator, (2) logistic regression log-likelihood, (3) average treatment effect with
potential outcomes, (4) Bayesian posterior.

## Structure decided 2026-10-27: Wikipedia base plus overrides

Jeff's instruction: the core conventions start from Wikipedia's notation (MOS:MATH for typesetting, "Notation in
probability and statistics" for symbols), then layer the project's decisions on top. Definitions use `=`, not
`:=` or `≜` (Jeff's preference, matches MOS:MATH).

**Taken from Wikipedia as is:** italic variables, upright standard and multi-letter functions, upright
descriptive subscripts, `\operatorname` for new operators, uppercase italic sets, upright capital Greek,
uppercase random variable with lowercase realization, `E[X]`, `var[X]`, `cov[X,Y]` with square brackets,
`f` pdf/pmf and `F` cdf with subscripts (`f_X`, `F_X`), `X ⊥ Y | W`, Greek for population parameters, hat for an
estimator, overbar for a sample mean, bold uppercase matrices, bold lowercase column vectors, **transpose as an
upright capital T, `X^{\mathrm{T}}`** (MOS:MATH says "not italic T or ⊤"; no rationale given on the page or the
talk page), `=` for definitions, no sentence starting with a symbol, words over ∀ ∃ ∈ in prose.

**Overrides decided so far:** potential outcomes `Y_i(w)` with `W_i` and `Y_i = Y_i(W_i)`; Bayesian rules (below);
MCMC letters `n`, `S`, `C`; Bertsekas, Halmos and Knuth process rules (notation table up front, no one-use
symbols, one index base per document).

**Conflicts between the Wikipedia base and earlier decisions: resolved by Jeff, 2026-10-27**

- Density letter: `f_X` (pdf/pmf) and `F_X` (cdf) for sampling distributions, as in the Wikipedia base; `p` for
  the Bayesian joint, prior and posterior (`p_Θ(θ)`, `p_{Θ|Y}(θ | y)`, `p_{Y,Θ}(y, θ)`). So the likelihood, a
  sampling distribution of `Y` given `θ`, is `f_{Y|Θ}(y | θ)` when treated as a sampling model and `p` when it
  is a factor in the Bayesian joint; say which in a sentence if both appear in one document.
- Probability operator: `\Pr[·]` with square brackets (Wikipedia lists `P`, `ℙ`, `Pr` without choosing).
- Variance and covariance: lowercase `var[X]`, `cov[X, Y]` as in Wikipedia (macros `\var`, `\cov`; `\E`
  for expectation). The draft's `\Var` and `\Cov` are replaced.
- The Wikipedia "statistics" and "critical values" sections are flagged on the page as uncited; accepted as
  the base anyway.

## ML textbook style (Goodfellow, Murphy); formerly Style A, not adopted

Bold lowercase vectors, bold uppercase matrices, plain lowercase for random variables (Murphy: uppercase
"sometimes," but "we often ignore this distinction"). `N` examples and `D` features (Murphy); the
Deep Learning book uses `m` and `n` instead. `^T` for transpose, hats for estimates, `p` for densities.

1. $\hat{\mathbf{w}} = (\mathbf{X}^\top\mathbf{X})^{-1}\mathbf{X}^\top\mathbf{y}$
2. $\ell(\mathbf{w}) = \sum_{n=1}^{N} \big[y_n \log \sigma(\mathbf{w}^\top\mathbf{x}_n) + (1-y_n)\log(1-\sigma(\mathbf{w}^\top\mathbf{x}_n))\big]$
3. ATE: awkward. Potential outcomes want capital `Y`, so this style borrows from the house style.
4. $p(\boldsymbol{\theta}\mid\mathcal{D}) \propto p(\mathcal{D}\mid\boldsymbol{\theta})\,p(\boldsymbol{\theta})$

Strengths: matches what ML readers expect; clean with minibatches and gradients.
Weaknesses: no good place for random vs fixed; `D` collides with dimension and dataset; `I(x)` indicator
(Murphy) clashes with identity and information.

## Econometrics textbook style (Hansen, Abadir-Magnus); formerly Style B, not adopted

Matrices bold uppercase, vectors lowercase (italic or bold italic). Greek for parameters, `E`, `var`, `plim`
as roman operators. Prime for transpose in Abadir-Magnus; most textbooks also use `'`. `n` observations,
`k` regressors. Uppercase for random variables is explicitly given up (matrices win).

1. $\hat{\boldsymbol\beta} = (\mathbf{X}'\mathbf{X})^{-1}\mathbf{X}'\mathbf{y}$
2. $\ell(\boldsymbol\beta) = \sum_{i=1}^{n}\big[y_i\log\Lambda(\mathbf{x}_i'\boldsymbol\beta) + (1-y_i)\log(1-\Lambda(\mathbf{x}_i'\boldsymbol\beta))\big]$
3. $\tau = \mathrm{E}[y_i(1) - y_i(0)]$, observed $y_i = w_i y_i(1) + (1-w_i)y_i(0)$
4. $\pi(\boldsymbol\beta\mid\mathbf{y}) \propto L(\boldsymbol\beta;\mathbf{y})\,\pi(\boldsymbol\beta)$

Strengths: precise about estimator vs estimate, sample vs population (`var` vs `\widehat{var}`),
asymptotics (`O_p`, `\to_d`). Weaknesses: lowercase random variables confuse statisticians; the prime for
transpose clashes with derivatives.

## House style (causal / experimentation hybrid; formerly Style C): the default

Chosen for work that mixes potential outcomes, estimation theory and ML models.

- Scalar random variables uppercase (`Y_i`, `W_i`, `X_i`), realizations lowercase (`y`, `w`, `x`).
- Bold marks dimension, not randomness: bold lowercase vector, bold uppercase matrix. A random vector is
  bold uppercase `\mathbf{X}_i` only when it is a vector; say "random" in words if it matters.
- Roman operators `\E[·]`, `\var[·]`, `\cov[·,·]`, `\Pr[·]`; upright `^{\mathrm{T}}` for transpose (Wikipedia base);
  `'` reserved for derivatives.
- Hat = estimator or estimate, tilde = second estimator or a draw; population quantity is unmarked.
- `n` units, `p` covariates (decided 2026-10-28); `i` indexes units, `t` time, `j` covariates. `k` stays free for
  indices and cluster counts. The ML profile uses Murphy's `N` examples and `D` features instead.
- Conditioning bar is `\mid`, never `|`: $p(y \mid \theta)$, $\E[Y_i \mid \mathbf{X}_i]$, $Y_i(w) \indep W_i \mid \mathbf{X}_i$.
  `\mid` is a relation with space on both sides; `|` has none and is kept for absolute values and norms
  (decided 2026-12-17). Plain-text shorthand such as `p(y | θ)` in these notes is fine; TeX source uses `\mid`.

1. $\hat{\boldsymbol\beta} = (\mathbf{X}^{\mathrm{T}}\mathbf{X})^{-1}\mathbf{X}^{\mathrm{T}}\mathbf{Y}$
2. $\ell(\boldsymbol\beta) = \sum_{i=1}^{n}\big[Y_i\log\sigma(\mathbf{X}_i^{\mathrm{T}}\boldsymbol\beta) + (1-Y_i)\log(1-\sigma(\mathbf{X}_i^{\mathrm{T}}\boldsymbol\beta))\big]$
3. $\tau = \E[Y_i(1) - Y_i(0)]$, observed $Y_i = Y_i(W_i) = W_i\,Y_i(1) + (1-W_i)\,Y_i(0)$ (decided: Imbens-Rubin
   function form `Y_i(w)`, `W_i` the realized assignment; no `do(·)` in the same document)
4. $p(\boldsymbol\theta\mid\mathbf{y}) \propto p(\mathbf{y}\mid\boldsymbol\theta)\,p(\boldsymbol\theta)$

Strengths: potential outcomes and estimators read naturally; no transpose/derivative clash.
Weaknesses: a random matrix and a fixed matrix look alike (Hansen's complaint); needs a one-line
statement at the top of each document.

### Bayesian rules within the house style (agreed with Jeff, 2026-10-27)

- Parameter: lowercase `θ`, with one sentence saying it is treated as random in a Bayesian model. Capital `Θ`
  only where a random parameter must be told from its value (an expectation, `p_Θ(θ)`).
- Data: `y`, with `Y` when the sampling distribution matters. Dataset letter `𝒟` only in ML-profile
  documents; otherwise `y`.
- Densities: `p_{Y|Θ}(y | θ)`, `p_Θ(θ)`, `p_{Θ|Y}(θ | y)`; the shorthand `p(y | θ)`, `p(θ)`, `p(θ | y)` is allowed
  when nothing needs a random variable told from its value.
- Distribution statements and names: `Y ∼ Normal(μ, σ)` read "is distributed as"; distribution names in roman.
- Predictive draws: `Y^{rep}` (replicated data) or `Y_{new}`; do not use a tilde, which stays for `∼`.
- MCMC: `n` observations, `S` draws, `C` chains, draw `s` of chain `c` written `θ_c^{(s)}`; never reuse `N`
  for draws. When quoting Stan's own `M`/`N`, say so.

## Bayesian shorthand (Gelman's BDA; formerly Style D): allowed where it agrees with the house style

Decision from Jeff (2026-10-27, revised): BDA notation is acceptable when it aligns with the other notation in
the house style; it is not a standalone style and not banned. Concretely: the `p(y | θ)` shorthand and `y ~
normal(μ, σ)` are fine in applied modeling where nothing else in the document needs a random variable and its
value told apart. Where both appear in one formula (expectations, covariance definitions, change of
variables), use the house style's capitals and subscripted densities, `p_Y(y | θ)`, as Carpenter and the Stan
Functions Reference do. Rule of thumb: BDA shorthand is an abbreviation of the house style, never a different system.

One letter for a variable and its random version, `p(·)` for every density with arguments identifying it
(Gelman, via Cook's summary; not read in the book). Tilde for posterior predictive draws.

1. $\hat{\boldsymbol\beta}$ is rarely used; the posterior is the answer.
4. $p(\theta\mid y) \propto p(y\mid\theta)\,p(\theta)$, predictive $p(\tilde y\mid y)=\int p(\tilde y\mid\theta)p(\theta\mid y)\,d\theta$

Strengths: least clutter, matches Stan code (`y ~ normal(mu, sigma)`). Weaknesses: cdfs and
transformations need subscripts; clashes with the house style's use of tilde for a second estimator.

## Choosing

The choice is the house style as the default plus an ML profile (the ML textbook style's `N`/`D` and Murphy's `\mathcal{D}` in ML-only
documents). **Decided 2026-10-28 (Jeff): keep the ML profile.** The Bayesian shorthand survives as permitted shorthand inside the house style, not as a separate profile. Capitals for random
variables are supported by Hernán-Robins, Bertsekas, Carpenter, the Stan Functions Reference and Murphy's
appendix. **Decided 2026-10-28 (Jeff): sample-size letters.** House style: `n` observations or units, `p` covariates. ML
profile: `N` examples, `D` features, with calligraphic `\mathcal{D}` for the dataset. MCMC (unchanged): `n`, `S`
draws, `C` chains. **Decided 2026-10-28 (Jeff): capital `N`.** Use `N` only when a document has both a finite population and a
sample drawn from it (survey sampling, finite-population causal estimands with a sampled subset), with `n` the
units analyzed. Otherwise always `n`, including design-based experiments where every unit is in the experiment.
This keeps capital `N` free for a random sample size, such as a stopping time in a sequential test.

Checked 2026-10-28 in Imbens and Rubin (2015), Zotero `DE7JUMQZ`, chapter 6: they use the opposite
convention. The experiment has "a finite population of size *N*", with `N_t` treated and `N_c` control units,
and the finite-sample estimand is `τ_fs`. In section 6.7 the superpopulation has size `N_sp`, the experiment is a
"finite sample of size *N*" drawn from it, and the superpopulation estimand is `τ_sp`. So Imbens and Rubin always
use `N` for the units analyzed and mark the larger population with a subscript. The house rule follows survey
sampling instead (Cochran: `N` population, `n` sample).

**Confirmed 2026-10-28 (Jeff): keep the house rule despite Imbens and Rubin.** Reasons: fixed counts are lowercase and
capitals mean random variables, so a fixed experiment size `N` would be the one non-random capital; sequential tests
need capital `N` for a random sample size; the ML profile already uses `N` for examples; the survey convention is the
more widely recognized one and keeps the finite population correction `(1 - n/N)` readable.

When quoting or adapting Imbens and Rubin, translate:

  | Imbens and Rubin | House style | Meaning                                                |
  | ---------------- | ----------- | ------------------------------------------------------ |
  | `N`              | `n`         | units in the experiment                                |
  | `N_t`            | `n_1`       | treated units (`W_i = 1`)                              |
  | `N_c`            | `n_0`       | control units (`W_i = 0`)                              |
  | `N_sp`           | `N`         | finite (super)population size, when a document has one |

Flag the difference once in any document that cites them: "Unlike Imbens and Rubin, `n` is the number of units and
`N` a finite population size."

Refinement: `N` may mean a finite population size or a random sample size, never both in one document. If a
document needs both, the population keeps `N` and the random sample size gets another symbol, for example `T` for
a stopping time.

**Decided 2026-12-17 (Jeff): Normal parameterization.** No house default. A document that uses `\Normal`
states once whether its second argument is the standard deviation, `\Normal(\mu, \sigma)` as in Stan, or the
variance, `\Normal(\mu, \sigma^2)`. Conversions keep the source's meaning.

**Decided 2026-10-28 (Jeff): indicator.** Blackboard 1 via the macro `\ind`, written `\ind\{W_i = 1\}`. Rejected:
`\mathbf{1}` (clashes with the vector of ones), `I(·)` (Fisher information, identity), the Iverson bracket `[A]`
(clashes with the square brackets of `\E[·]` and `\Pr[·]`), `\chi_A` (chi-square). The glyph differs by renderer
and the macro hides that: the character `𝟙` in MathJax and KaTeX, `\symbb{1}` under unicode-math,
dsfont's `\mathds{1}` under pdfLaTeX. (2026-12-17: MathJax moved from `\mathbb{1}` to `𝟙`, since MathJax 2 drew
`\mathbb{1}` as a plain 1.) The potential-outcome notation was decided 2026-10-27 (house style, item 3).

## Plan for a skill

One notation table per style as data, a shared macro preamble (`\E`, `\var`, `\cov`, `\Pr`, upright-T transpose, `\mathrm{d}`),
and a checker for the common failures: `i` used as both imaginary unit and index, prime used for both
transpose and derivative, undefined symbols, mixed `X'` and `X^{\mathrm{T}}`.

Built 2026-10-28: macro preambles for the house style and the ML profile, from one `macros.json`, as a Quarto
extension (`filters: [notation]`, `notation-profile: ml`), `jrnotation.sty` (`[ml]` option) and Obsidian Extended
MathJax preambles. `\ind` was added the same day.

Built 2026-12-17: the decided rules as `references/notation.md` (N1 to N14) and a `notation` skill that writes and
reviews math against them. Still to build: the per-document notation table and an automatic checker.

The skill lives in this repo's plugin (`skills/`, `tools/`). Its
first part, color-coded equations, is built: see `color-equations.md`.
