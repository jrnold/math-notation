---
type: llm
focus: { source: file, path: dft.qmd }
---

The file is a Quarto document with two DFT equations. The first was already color-coded with keys energy (blue),
spin (vermilion), signal (green) and average (purple); the task was to color-code the second, the inverse
transform. Pass only if all of these hold:

1. The original four keys keep their original colors, and the first equation and its sentence are unchanged.
2. In the inverse transform, `X_k` is marked as `energy` and `x_n` as `signal`: the same quantity keeps the same
   key and color (CE2).
3. No color is given to two different meanings. All four palette colors are already taken, so any new key (for
   example for the plain sum, or for spinning the other way) must not reuse blue, vermilion, green or purple for
   something new. Reusing `spin` for the inverse exponential is acceptable; so is leaving a part uncolored.
4. The inverse transform has at most four colored terms (CE1), and the sentence below it names each of them with
   a `[words]{term=key}` span (CE3).
