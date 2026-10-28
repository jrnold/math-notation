# Math notation survey: ML, econometrics, statistics

Status 2026-10-27. First pass. Each claim is tagged **[checked]** (read in a source this session) or
**[unchecked]** (background knowledge, verify before relying on it).

## 1. The conflicts that matter

Most notation fights reduce to a few collisions. A house style is mostly a set of decisions on these.

  | Collision                      | ML (Goodfellow et al.)                                                                                  | Econometrics (Hansen; Abadir-Magnus)                                                                                                                                                                                             | Statistics / Bayesian (Gelman)                                                                                            |
  | ------------------------------ | ------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
  | Vectors vs matrices            | Bold lowercase vector **a**, bold uppercase matrix **A**, bold sans uppercase tensor [checked]          | Hansen: vectors lowercase, italic or bold italic; matrices bold uppercase [checked]. Abadir-Magnus: both bold italic, lowercase vs uppercase [checked]                                                                           | Often plain italic, bold used loosely [unchecked]                                                                         |
  | Random variable vs realization | Sans-serif with an "r" prefix (`\rva`) in the DL-book macros [checked]; most papers use plain lowercase | Hansen: uppercase X for random variables is "proper" but not followed, because uppercase means matrix [checked]. Abadir-Magnus: no case distinction; use (x, y, z) for random variables and (u, v, w) for realizations [checked] | Gelman drops the distinction: one letter for both, `p(y \| θ)` with no subscripts [checked via Cook's blog, not the book] |
  | Distribution notation          | P(a) discrete, p(a) continuous or unspecified; `a ~ P` [checked]                                        | F for cdf, f for pdf, with subscripts `f_{x,y}(u,v)` [checked]                                                                                                                                                                   | `p(·)` for everything, density implied by arguments [checked via blog]                                                    |
  | Hat / tilde                    | not fixed in the DL notation page                                                                       | Hat = estimator θ̂, tilde = second estimator or predictor; the realization is the estimate [checked]                                                                                                                              | Tilde ỹ for posterior predictive draws [unchecked]                                                                        |
  | Prime                          | `A^T` transpose; prime for derivative                                                                   | Prime for transpose only; derivative is `D` or `f'(x)` vs `f(x)'` [checked]                                                                                                                                                      | mixed                                                                                                                     |
  | Indexing                       | Examples `x^(i)`, elements `a_i`, `A_{i,:}` [checked]                                                   | Tinbergen rule: index i runs to I [checked]                                                                                                                                                                                      | `y_i`, `i = 1..n` with `n` the sample size [unchecked]                                                                    |
  | Sample size                    | `m` examples, `n` features in the DL book [checked]                                                     | `n` observations, `k` regressors [unchecked for Hansen]                                                                                                                                                                          | `n` observations, `p` covariates [unchecked]                                                                              |
  | Reals, positives               | Avoids ℝ⁺ as ambiguous [checked]                                                                        | Uses `Z_+`, `R^n_+` [checked]                                                                                                                                                                                                    | mixed                                                                                                                     |
  | Expectation                    | `E`, `Var`, `Cov` [checked]                                                                             | `E(·)`, `var`, `cov`, `corr`, `plim`, `O_p`, `o_p`; "average" (sample) vs "expectation" (population) kept distinct [checked]                                                                                                     | `E[Y]`, `Var(Y)`; Stan uses `~` as a sampling statement [unchecked]                                                       |
  | Causal                         | n/a                                                                                                     | Potential outcomes `Y_i(w)`, `W_i` treatment (Rubin/Imbens style) [partly checked: `Y_i(w)` only; capitalization rules **not** confirmed]                                                                                        | Pearl's `do(X = x)` vs Rubin `Y(x)`: the frameworks use different symbols and sources disagree on equivalence [checked]   |

Hansen's own caveat is the key one for this user's work: econometrics wants uppercase for matrices, and
mathematical statistics wants uppercase for random variables. You cannot have both.

## 2. Typesetting rules (field-independent)

From ISO 80000-2 as summarized by Higham [checked]:

1. Variables and generic functions: italic.
2. Fixed constants (e, i, π): roman. Standard LaTeX has no upright lowercase Greek, so π stays italic.
3. Functions with fixed meaning (exp, sin, log) and operators (E, Var, diag, d in dx): roman. Define
   custom ones with `\DeclareMathOperator`.
4. Higham: rules 2 and 4 are not widely followed in practice. Abadir-Magnus recommend them anyway,
   with a good argument: `i` as the imaginary unit collides with `i` as an index [checked].
5. Use `\newcommand` rather than `\def` for macros so redefinition errors surface [checked].
6. `\Delta` is roman as an operator (forward difference), italic as part of a variable (ΔA) [checked].

Other points from Abadir-Magnus [checked]: distinguish transpose from derivative; write `1` not `I` for the
indicator; use `:=` for definitions; name the lag operator `L` or `B`, not the likelihood `L`; "mean" is
ambiguous, so say "expectation" or "average"; do not mix `A = (a_1..a_n)` and `A' = (a_1..a_m)` in one paper.

## 3. Existing skills and packages

Searched `~/.claude/skills`, `~/.claude/plugins`, `~/jrnold-plugin-marketplace` and the web.

- **Local: nothing relevant.** The only math-adjacent hits are `obsidian-markdown` (syntax only) and
  `math-olympiad` in the official plugins (proof problems). `tech-writing-plugin` has prose rules but,
  per its description, none for math. No existing house-style skill for notation.
- **Web (listings only, not read in full):**
  - `write-latex` from `cboone/agent-harness-plugins`: LaTeX style guide citing AMS, IEEE, ISO 80000-2 and
    Knuth, activates on `.tex` files. Closest match. The listing page returned only a stub, so I have not
    seen its actual rules or license. Worth reading the repo directly.
  - `latex-conventions` (majiayu000/claude-skill-registry): `\(...\)` inline, `\[...\]` display, introduce
    notation once, note deviations from the literature. Generic; no symbol conventions [checked].
  - `latex-writing` (dbosk): semantic markup and cleveref. Structure, not symbols.
  - None of these define symbol conventions (random variables, vectors, hats), which is the part this
    project needs. So a custom skill is justified.
- **Macro packages worth stealing from:** `goodfeli/dlbook_notation` (`math_commands.tex`, shipped in the
  ICLR template) [macros checked via notation.tex, ICLR inclusion from a secondary source]; the
  Abadir-Magnus macro set (`\va`, `\mA`, `\E`, `\var`, `\plim`, ...), linked from their paper.

## 3b. Murphy, Probabilistic Machine Learning (read Appendix A, 2025-04-18 draft) [checked]

- Vectors bold lowercase, matrices bold uppercase, scalars non-bold lowercase; vectors are columns by default.
- `p` is a pdf/pmf, `P` a cdf, `Pr` the probability of a binary event. `p_X(·)` only "where confusion may arise".
- Random variables: "In some cases" uppercase X with lowercase x, but "we often ignore this distinction."
- `E[·]`, `V[·]`, `Cov[·]`; mean written with an overline; hat for estimate or prediction, star for true value.
- `N` training cases, `D` features, `D = {(x_n, y_n)}`, design matrix `X` is `N x D`. Index `n` for examples,
  `t` for iteration. (The Deep Learning book uses `m` examples and `n` features: the two ML references differ.)
- Indicator is `I(x)`, uses `X_{i,:}` row notation, `X^T` transpose, `⊙` elementwise, `≜` for "defined as".
- Avoids nothing on `R+`: Murphy lists "R+ the positive reals," where the DL book avoids `R+` as ambiguous.

## 3b2. "Suggested Notation for Machine Learning" (mlmath, 2020-06-16, 7 pp.) [checked]

Xu, Luo, Ma and Zhang, published under the Beijing Academy of Artificial Intelligence name; CTAN package
`mlmath` ships macros. Covers datasets, losses, activations, networks, complexity, training. Free proposal.

- Dataset `S = {z_i} = {(x_i, y_i)}`, `n` samples, `d` input dimension, `d_o` output dimension.
- `\bm` bold for vectors; calligraphic for sets (`\mathcal{X}`, `\mathcal{Y}`, `\mathcal{H}`, `\mathcal{D}`).
  Parameters `θ` are bold even though called "a set of parameters".
- Hypothesis `f_θ(x)` or `f(x; θ)`; target `f^*`; loss `ℓ`; empirical risk `L_S(θ)` or `R_n(θ)`; population
  risk `L_D(θ) = E_D ℓ(f_θ(x), y)`; deliberately lists several aliases for the same quantity.
- Layers in square-bracket superscripts, `W^[l]`, `b^[l]`; `η` learning rate; `B` batch, `|B|` batch size.

So the three ML references disagree on sample size and dimension: DL book `m` examples and `n` features,
Murphy `N` and `D`, mlmath `n` and `d`. A house style must pick one; none of the three is "the" ML convention.

## 3b3. Causal and statistics textbooks, read from PDFs [checked]

Decision 2026-10-27 (Jeff, revised): BDA notation may be used where it aligns with the other notation (see 3c,
Carpenter). Default is uppercase random variables, lowercase values, subscripted densities; the BDA
shorthand `p(y | θ)` is allowed as an abbreviation when no ambiguity arises.

- Hernán and Robins, *Causal Inference: What If* (19 Aug 2026 draft): "Capital letters represent random
  variables. Lower case letters denote particular values of a random variable." Counterfactuals are
  `Y^{a=1}` (superscript) or `Y_i^a`; they note `Y_i^a` is not strictly random for a named individual.
  Probability and expectation use square brackets, `Pr[Y^{a=1} = 1]`, `E[Y | A = a]`. Densities are
  `f_{A|L}[a | l]`, or `f[A | L]` evaluated at the random arguments, used to define the IP weight
  `W^A = 1/f[A | L]`; they explain `Pr[A = A | L = L]` is "tautologically equal to 1." Variables not needing
  identifying assumptions are `V`, not `E`. In the DAG chapter the support of a random variable is written
  with the same letter in a script face (the text extraction drops the font).
- Wasserman, *All of Statistics* (2004 PDF): `P_θ(X ∈ A)`, `E_θ(r(X))`, `V_θ`, where the subscript is the
  parameter value and "does not mean we are averaging over θ." Hat marks a point estimate, `θ̂_n` an
  estimator with `n` iid points `X_1, ..., X_n`; "θ is a fixed, unknown quantity, the estimate θ̂ depends
  on the data so θ̂ is a random variable." Note `V` for variance, `E(·)` with parentheses.
- Still to read: Imbens and Rubin (in Zotero as `DE7JUMQZ`, not in this collection), Magnus-Neudecker and
  Abadir-Magnus *Matrix Algebra* (PDFs now in Downloads).

## 3b4. Potential-outcome notation: four styles in use

Jeff flagged that causal notation has several incompatible styles. Compared on one idea (the outcome of unit
`i` had it received treatment `w`):

  | Style                  | Writing                                               | Observed outcome                                           | Source                                                                | Status                                                            |
  | ---------------------- | ----------------------------------------------------- | ---------------------------------------------------------- | --------------------------------------------------------------------- | ----------------------------------------------------------------- |
  | Function-of-treatment  | `Y_i(w)`, `Y_i(0)`, `Y_i(1)`                          | `Y_i^{obs} = Y_i(W_i)`; missing `Y_i^{mis} = Y_i(1 − W_i)` | Imbens and Rubin (2015), §1.7                                         | checked in the book                                               |
  | Superscript            | `Y^{a}`, `Y^{a=1}`, `Y_i^{a}`                         | `Y` (consistency: `Y = Y^{A}`)                             | Hernán and Robins                                                     | checked in the book                                               |
  | Subscript on treatment | `Y_{1i}`, `Y_{0i}` (or `Y_{x}(u)` in Pearl)           | `Y_i = Y_{0i} + (Y_{1i} − Y_{0i}) D_i`                     | Angrist and Pischke (unit/treatment order), Pearl (`Y_x(u)`, `do(x)`) | Pearl seen secondhand; Angrist-Pischke from memory, **unchecked** |
  | Panel / SCM            | `Y_{it}^{N}`, `Y_{it}^{I}` (never treated vs treated) | `Y_{it}`                                                   | Abadie et al.                                                         | from memory, **unchecked**                                        |

Differences that matter for a house style:

- Imbens-Rubin warn against "observed-value" notation, keeping only `(W_i, Y_i^{obs})`, because it "confuses the
  objects of inference and the assignment mechanism." Their `E_sp[·]` marks the super-population.
- Hernán-Robins use a superscript, which collides with other superscript uses in this house style: ML layer
  indices `W^{[l]}`, draws `θ^{(n)}`, transpose and powers.
- Subscripting the treatment (`Y_{1i}`) puts the treatment before the unit and collides with the unit index.
- The function form `Y_i(w)` has no such collisions, extends to time (`Y_{it}(w)`) and to multiple treatments
  (`Y_i(w, m)`), and reads as a function of the treatment, which is what a potential outcome is. Its cost is
  that `Y_i(w)` looks like a random function of `w`, and `Y_i(0)` can be mistaken for a function evaluated at a
  value, so say so once.
- Pearl's `do(x)` and Rubin's `Y(x)` are not interchangeable symbols: sources disagree on equivalence, and a
  clarification paper (arXiv 2309.05997) warns that mixing them can give contradictory results with
  post-treatment covariates. Do not mix them in one document.

**Decided 2026-10-27 (Jeff):** `Y_i(w)` with `W_i` for the realized assignment and `Y_i = Y_i(W_i)` for the
observed outcome (drop the `obs` superscript unless both versions appear). State the choice once per
document, say that `Y_i(w)` is a potential outcome indexed by the treatment level and not a function the
analyst chooses, and do not write `do(·)` in the same document.

## 3b5. Lambert, *RLHF Book* (rlhfbook.com; source `natolambert/rlhf-book`) [checked]

Read Appendix A ("Definitions") and the course Q&A 2 and Q&A 1 notation sections. Licence: CC BY-NC-SA 4.0
(chapters). The book has no separate notation chapter; its precision is in what the readers caught.

- Conventions: LM `P_θ(x_t | x_{<t})`, policy `π_θ(a | s)`, prompt `x`, completion `y`, chosen/rejected
  `y_c`, `y_r`, preference `y_c ≻ y_r`, `D_KL(P ‖ Q)`, reference model `π_ref`, loss `L_LM(θ)`.
  Policy-conditioned values are `V^π, A^π, Q^π`; sampling from the policy-induced state distribution is
  `s ∼ d_π, a ∼ π(· | s)`. Trajectory distribution `P(τ | π) = p(s_0) ∏ π(a_t | s_t) p(s_{t+1} | s_t, a_t)`.
- Looseness the author's own appendix still has: `P_θ` for the LM but `π_θ` for the policy (both are
  distributions over text); `ρ_π` and `d_π` for the same state distribution.
- Reader-reported corrections (Q&A 2, issue #464) that bear on a house style:
  1. **Index convention drift.** The chapter opened in Sutton-Barto indexing (`R_{t+1}`, reward after
     `(S_t, A_t)`), then switched to zero-indexed lowercase `r_t`. Fix: pick one and use it throughout.
  2. **Scalar placement.** Write the advantage first, `A^π(s_t,a_t) ∇_θ log π_θ(a_t | s_t)`, so `∇_θ` visibly
     acts only on `log π_θ`; the advantage is a detached scalar weight.
  3. **Name the distribution you sample from.** `E_τ[·]` hides the source and `E_{τ∼π_θ}[·]` is wrong because
     `π_θ` is a per-step action distribution, not a trajectory distribution. Use `E_{τ∼p_θ}[·]` with
     `p_θ(τ) = d_0(s_0) ∏ π_θ(a_t | s_t) P(s_{t+1} | s_t, a_t)`.
  4. **KL is a divergence, not a distance** (asymmetric, no triangle inequality); `D_KL(P‖Q) = H(P,Q) − H(P)`.
  5. **Objective vs gradient** are written differently on purpose (REINFORCE as `∇_θ J`, PPO as `J(θ)`).
  6. **State tensor shapes.** `π(· | s_t)` is vocab-shaped `[B,T,V]`, `π(a_t | s_t)` is `[B,T]`, and the
     importance ratio `ρ_t` is a scalar per token. Worth adding a shapes line to any ML notation table.
- These bear on the house style as rules: a symbol keeps one index base for a whole document; scalars that are
  not differentiated go outside the derivative; subscript an expectation by the true distribution of the
  object inside it; do not call a divergence a distance.

## 3b6. Wikipedia [checked, read 2026-10-27; tertiary source, so weaker evidence than the books]

Three pages: Manual of Style/Mathematics (MOS:MATH, a typesetting rulebook for editors), "Notation in
probability and statistics," and "Mathematical notation."

**MOS:MATH rules that match decisions already made**

- Italic for variables; upright for standard functions and multi-letter function names ("always in an upright
  font"); descriptive subscripts upright, variable subscripts italic (`x_{\text{ref}}` vs `x_i`).
- Use `\operatorname` for operator names with no predefined macro (correct spacing; `\rm` is not).
- "Sentences should not begin with a symbol" (Bertsekas: "don't start a sentence with mathspeak").
- Prefer words to ∀, ∃, ∈ in prose (Halmos, Bertsekas). "Use standard notation when possible"; define
  non-standard notation; "when in doubt, define the notation."
- Say that a symbol is being defined, and what kind of entity it is. In definitions prefer `=` to `≡` or `:=`
  (the books differ: Abadir-Magnus `:=`, Murphy `≜`).
- Algebraic juxtaposition in formulas (`qd`, not `q × d`); vectors' dot product needs `⋅`, never juxtaposition.
- One style per article: change styles only to make the article consistent with itself; diagrams use the
  text's conventions. Sets are uppercase italic; capital Greek upright, lowercase Greek italic.
- Number sets bold or blackboard bold, consistent within an article; use `\mathbb{R}`, not the Unicode ℝ.

**Where MOS:MATH disagrees with the house style so far**

- **Transpose.** MOS:MATH: superscript non-italic capital **T** (`X^{\mathrm{T}}`), "not italic T or ⊤." The
  house draft says `^\top` (which prints ⊤). Murphy writes `X^T`, the Deep Learning book `A^⊤`, Abadir-Magnus
  a prime. ISO 80000-2 is also upright. Decision for Jeff: `^\top` or `^{\mathsf{T}}`.
- Definitions: `=` (MOS) vs `:=`/`≜` (Murphy, Abadir-Magnus). **Decided: `=`** (Jeff, 2026-10-27).
- Transpose rationale: MOS:MATH states the upright-T rule with no reason; the Transpose article and the MOS talk
  page contain nothing on it (checked). The reason offered in discussion with Jeff is inference only: T abbreviates
  "transpose," so it is not a variable. Wikipedia is now the base style (see `candidate-styles.md`), so the
  default is upright T unless Jeff overrides.
- Wikipedia is HTML/TeX-mixed web typography; rules about Unicode characters, `{{math}}` templates and U+2212
  minus do not apply to LaTeX.

**"Notation in probability and statistics"** (sections on statistics, critical values, linear algebra and
abbreviations are flagged on the page as uncited) shows the common conventions with no authoritative choice:
uppercase random variable and lowercase realization ("X is an idea, x is a value"); `P` or `ℙ` or `Pr`;
`E[X]`, `var[X]`, `cov[X,Y]`; `f` pdf/pmf and `F` cdf with subscripts `f_X`, `F_X`; `X ⊥ Y | W`; Greek for
population parameters, hat for an estimator, overbar for the mean; `x_{(k)}` order statistics; bold uppercase
matrices, bold lowercase column vectors, transpose `T` or prime. It has no Bayesian notation and no discussion
of where authors disagree, so it adds no new decisions.

**"Mathematical notation"** says upright roman is not used for symbols except standard functions, cites
ISO 80000-2, and notes that `r, R, ℝ, ℛ, 𝔯, 𝔑` could mean six things in one text. It states no design
principles (checked), so Halmos, Knuth and Bertsekas remain the better guidance.

Net: Wikipedia is a useful typesetting checklist for the macro preamble and checker, a weak source for
convention choices. The one actionable disagreement is the transpose symbol.

## 3c. Writing advice on notation

Halmos, "How to write mathematics" (L'Enseignement Mathématique 16, 1970; read in full from a PDF) [checked]:

- §5 "Think about the alphabet": design the notation before drafting, in tables of alphabets and fonts for
  every object (spaces, groups, vectors, functions, measures). "Ad hoc decisions about notation, made
  mid-sentence in the heat of composition, are almost certain to result in bad notation."
- Aim for "alphabetical harmony": `ax + by` or `a_1x_1 + a_2x_2`, not `ax + bx_2`. Avoid near-dissonance such
  as writing one symbol at the top of a page and a look-alike at the bottom (the OCR of his example is garbled).
  Reserve ∈ for membership and ε for ad hoc use.
- Do not "freeze" letters (the "xyz-space" habit) and do not break frozen ones: e, i, π, and 0, 1, 2, 3 are
  taken; avoid `z` for a topological space, `n` for a real, a sequence indexed by `s` tending to 0 as `n` grows.
- §15 "Resist symbols": "The best notation is no notation." Pretend the text is spoken to a friend on a walk.
  Do not name an object you refer to once (the `f` in "every continuous function on a compact space is bounded").
  Do not label displays you never cite. Replace a chain of equalities with a sentence of what was done.

These bear directly on the house style: a notation table up front (Halmos §5), no one-use symbols (§15), and
no letter reused for a different role within a document. Knuth, "Two notes on notation" (arXiv math/9205211)
[checked] argues for Iverson's bracket `[P]` as the indicator, replacing `δ_{jk}`, `1_K` and `I(·)`; this is a
third option beside Murphy's `I(x)` and Abadir-Magnus's `1_K`.

Notation discussions in statistics [partly checked]:

- Oh, *An Introduction to Modern Statistical Learning* (arXiv 2207.10185), §1.1 [checked]: argues `p_X(x)` mixes
  function and value, rejects the dotted `p_X(·)` as noise that fails for variables outside the argument list,
  and proposes coloring universally quantified function arguments. Capitals for random variables, bold italic
  vectors, bold roman matrices; Θ marks a Bayesian random parameter.
- Carpenter, "Abuse of expectation notation" (Statistical Modeling, Causal Inference, and Social Science blog,
  2020-02-05) [checked, via a Wayback snapshot; the live site returns 403, and the vault clipping holds only
  front matter]. Author is Bob Carpenter (Stan), not Gelman; an earlier version of this note misattributed it.
  His argument: expectation is an operator on random variables, so `E_{p(x)}[f(x)]`-style decoration is
  "super confusing." He uses capital letters for random variables, lowercase for their bound variables, and
  subscripts densities by their random variable, `p_A`. He says BDA overloads lowercase `a` for both `A` and
  `a`, which "requires the reader to do a lot of sleuthing," acceptable in applied modeling but awkward when
  both must be discussed together (BDA3 p. 20, covariance definition). He also sets the differential `d` in roman.
  This is the Stan-side counterpart to Gelman's own convention and supports the house style over the Bayesian shorthand.
- Stan documentation, read from the PDF (Reference Manual 2.40) and from source in `stan-dev/docs`
  (`src/functions-reference/conventions_for_probability_functions.qmd`) [checked]. There is no notation
  chapter; the conventions show up in the prose. Distribution statement `y ~ normal(mu, sigma)` is read "is
  distributed as" and equals `p(y | μ, σ) = normal(y | μ, σ)`. The Functions Reference writes the density as
  `\text{Normal}(y \mid \mu, \sigma)`, a random variable `Y` with density `p_Y(y | θ)` and cdf `F_Y`,
  `\text{Pr}[Y \le y]` with square brackets, roman `\text{d}y`, and a spaced vertical bar. So the Stan
  *docs* follow Carpenter's capital/subscript convention even though Stan *models* and BDA overload `p(·)`.
  Reference Manual 16.3 uses `M` chains and `N` draws with `θ_m^{(n)}`, `p(θ | y)`, and `R̂`; this reuses `N`
  for something other than sample size, a collision with Murphy's `N` examples.
- Bertsekas, "Ten Simple Rules for Mathematical Writing" (28 slides, 2002, PDF titled "Updated 2019") [checked].
  Rule 4, "Use consistent notation": choose a style and stick with it; "capitals for random variables, lower
  case for values; subscripts for sequences, superscripts for components"; use suggestive notation (S for set,
  f for function, B for ball); avoid parenthesized indexes (`x_{mn}` over `x(m,n)`); avoid unnecessary notation.
  Rule 8: remind the reader of unusual notation instead of making them flip back. Rule 3 suggests a special
  segment for notation. Also: don't use "likelihood" or "chance" for "probability," or "random values" for
  "random variables."
- Edinburgh MLPR notes [partly checked via search snippet; page itself timed out]: reserved-letter list
  (D features, N points, K components), indices run to their capital, column vectors, semicolon separates
  inputs from learned parameters in `f(x; w)`, and they say openly that this will not match every textbook.

## 4. Gaps in this survey

Not read yet; do these before finalizing:

- Wasserman, *All of Statistics* and Imbens and Rubin's notation chapter: the book text was not reachable
  (excerpt and lecture-note PDFs came back unreadable or were not the book). Needs a library copy or the PDF.
- Stan: the manual index pages have no notation section; the relevant page is "Conventions for Probability
  Functions" in the Functions Reference, which I did not fetch.
- Hansen's 2022 edition table directly; common ML paper practice (n vs N, `x^(i)` vs `x_i`).
- Journal/venue requirements (ICLR, NeurIPS, Econometrica, JASA) for any mandatory macros.
- The `write-latex` skill's real contents.

## 5. Proposed house-style decisions (draft, for review)

Aimed at mixed stats / ML / econ / causal / experimentation work.

1. **Vectors and matrices.** Lowercase bold vector `\mathbf{x}`, uppercase bold matrix `\mathbf{X}`
   (Goodfellow and Hansen agree here). Scalars plain italic.
2. **Random variables.** This is the real decision. Recommendation: keep uppercase for random variables
   in scalar settings (the experimentation and causal work uses `Y_i`, `W_i`, `X_i`), and write random
   vectors and matrices as bold `\mathbf{X}` anyway, with realizations in lowercase `x`. State once that
   boldface marks dimension, not randomness, and accept Hansen's caveat that a random matrix and a fixed
   matrix look alike. The alternative is Abadir-Magnus's (x,y,z) vs (u,v,w), which is consistent but
   unfamiliar to ML readers.
3. **Probability.** (Superseded by the Wikipedia base, see `candidate-styles.md`: `\Pr[·]`, `\E[·]`, `\var[·]`,
   `\cov[·,·]`; `f`/`F` for sampling distributions, `p` for Bayesian joint, prior and posterior; upright-T
   transpose; `=` for definitions.) Original draft: `\Pr`, `\E`, `\Var`, `\Cov` as roman operators; `\mathcal{N}` for the normal. Write
   `p_X(x)` when the variable is ambiguous and `p(x)` otherwise.
4. **Estimators.** Hat for estimator or estimate, tilde only for a second estimator or draw; population
   quantities Greek or unmarked. Sample size `n`, regressors `p` (decided 2026-10-28; ML profile `N`, `D`), indices run to their
   capital letter.
5. **Operators and constants.** Roman `\mathrm{d}`, `\mathrm{e}`, `\mathrm{i}` via macros; `\DeclareMathOperator`
   for everything else. Transpose `^\top`, never prime. Derivative `f'(x)` allowed only when no transposes appear.
6. **Sets.** Calligraphic for sets, blackboard for number systems; avoid `\mathbb{R}^+`.
7. **Process.** One preamble file of macros, notation table at the front, define once, flag deviations
   from the source literature.

## 6. Sources

- Abadir and Magnus (2002), "Notation in econometrics: a proposal for a standard," Econometrics Journal 5,
  76-90. https://www.principlesofeconometrics.com/poe5/writing/abadir_magnus.pdf
- Goodfellow et al., Deep Learning notation. https://github.com/goodfeli/dlbook_notation
- Higham, "Typesetting mathematics according to the ISO standard."
  https://nhigham.com/2016/01/28/typesetting-mathematics-according-to-the-iso-standard/
- Hansen, *Econometrics* (notation sections, via search excerpts of the 2021 edition).
  https://home.huhuaping.com/seminar-econometrics/material/Text-Hansen-2021-econometrics.pdf
- Cook, on Gelman and Hogg on notation. https://www.johndcook.com/blog/?p=14346
- latex-conventions skill. https://github.com/majiayu000/claude-skill-registry
