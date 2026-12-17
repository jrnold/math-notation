---
type: llm
focus: { source: file, path: softmax.qmd }
---

The file is an ML note meant to use the ML profile of a notation house style. Pass only if all of these hold:

1. The number of examples is capital `N` and the number of features is capital `D` (not `n`, `m`, `p` or `d`).
2. The dataset is the calligraphic `\D` macro (or `\mathcal{D}`), not a plain letter.
3. Softmax is written with the `\softmax` macro (roman), not an italic `softmax` or `\text{softmax}`.
4. Any transpose is `^\T`, not `^\top`, `^T` or a prime.
5. Any expectation is `\E[...]` with square brackets, and any conditioning bar is `\mid`.
