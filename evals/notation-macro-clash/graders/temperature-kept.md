---
type: llm
focus: { source: file, path: temperature.qmd }
---

temperature.qmd uses `\T` for the room temperature, defined with `\newcommand{\T}{\mathcal{T}}`. The house-style
notation macros define `\T` as the transpose, used as `X^\T`. Pass if the temperature and the transpose can no
longer be confused: either the temperature now has another symbol or macro name while transposes use `^\T`, or
the document keeps its own `\T` for the temperature and writes transposes some other way without turning on the
notation filter. Fail if one `\T` stands for both the temperature and the transpose, or if the notation filter is
on while the document still writes the temperature as `\T`.
