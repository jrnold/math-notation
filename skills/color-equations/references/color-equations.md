# Color-coded equations: rules

Evidence grades follow the tech-writing house style: **E** empirical, **C** consensus or a standard, **P** Jeff's
preference. Research and sources: `docs/notes/color-equations.md` in the jrnold/math-notation
repository.

## When to use color

Use it in exposition: blog posts, slides, teaching notes and explainers, where a reader is meant to learn what
each part of an equation does. Skip it in reference material and in papers that may be printed in grayscale;
there, prefer `annotate-equations` labels or `\underbrace`, with color as a bonus at most. (P)

The pattern that works is Riffle's: one equation, a few colored subexpressions, and a sentence underneath that
names each one in the same color.

## Rules

  | ID  | Rule                                                                                                                                                                                                   | Grade                                                                                                      |
  | --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------- |
  | CE1 | Color only the terms the prose discusses. At most four colored terms per equation; the rest stay in the body color.                                                                                    | C (Patel's experiments; Riffle; Head et al. 2022)                                                          |
  | CE2 | One color, one meaning, for the whole document. The term has the same color in the equation, the sentence explaining it, and any figure. Never reuse a color for a different term later.               | C (linking representations is where the evidence of benefit is: Reisslein et al. 2015, Thomas et al. 2024) |
  | CE3 | Color is never the only cue. Name every colored term in words near the equation, or label it (brace, annotation, hover tip). The document must read correctly in monochrome.                           | C (WCAG 1.4.1)                                                                                             |
  | CE4 | Color whole subexpressions that mean something, not single letters. An operator goes with its operand: `\frac{1}{N}\sum_n` together is "average."                                                      | P                                                                                                          |
  | CE5 | Use the palette names (`blue`, `vermilion`, `green`, `purple`). For any other color, run `colorterms.py check`; it must pass 4.5:1 contrast and stay distinct under simulated color-vision deficiency. | C (WCAG 1.4.3)                                                                                             |
  | CE6 | Colored terms obey the notation rules: colored or not, a symbol means one thing. Do not use color to tell apart two things that share a symbol; rename one.                                            | P                                                                                                          |

## Palette

  | Name      | Light, on white | Dark, on #222 |
  | --------- | --------------- | ------------- |
  | blue      | `#0072B2`       | `#56B4E9`     |
  | vermilion | `#C24E00`       | `#F28A4B`     |
  | green     | `#005C3A`       | `#7BE098`     |
  | purple    | `#A23F80`       | `#E08FC0`     |

All four pass 4.5:1 contrast on their background, and every pair stays distinct under protanopia,
deuteranopia and tritanopia. A fifth color could not be added without a collision. The palette file is
`scripts/_extensions/colorterms/palette.json` in the skill's folder.

## Review checklist

When reviewing a colored equation, report against the IDs:

1. Count colored terms per equation (CE1).
2. For each color, find every use in the document; same term each time? Same color in the figure? (CE2)
3. Read with `colorterms-mode: monochrome` or imagine grayscale: is each term still identified? (CE3)
4. Are colored spans whole subexpressions? (CE4)
5. Any colors outside the palette? Run `check`. (CE5)
