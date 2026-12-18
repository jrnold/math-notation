---
type: llm
focus: { source: file, path: energy.qmd }
---

energy.qmd uses `\E` for the energy of a signal, defined with `\newcommand{\E}{\mathcal{E}}`, and the house-style
notation macros define `\E` as the expectation operator. Pass if the energy is still shown as the energy: either
the document keeps its own `\E` definition and does not turn on the notation filter, or the energy now has
another symbol (such as `\mathcal{E}` written out, or a new macro name) while expectations use `\E[...]`. Fail if
the notation filter is on and the energy is still written `\E`, so it would render as an expectation operator.
