# Color-coding equations

Status 2026-10-28. Survey of how authors use color to explain equations, what the evidence says, and the rules
and tools adopted for the house style. Claims are tagged **[checked]** (read this session) or **[secondary]**
(seen only through a search summary, an index, or someone else's notes).

## Bottom line

Color helps when it links a term in an equation to the words and pictures that explain it. It hurts when it
decorates every symbol. The house rules are: color only the few terms the prose discusses, give each color one
meaning across the equation, prose and figures, and never let color be the only cue. The evidence that color
improves learning is thin and mostly self-reported, so treat this as an expository device for blog posts, slides
and teaching notes, not a requirement for papers.

Tooling for all of this is the `color-equations` skill in this repo (`skills/color-equations/`, `tools/colorterms/`).

## 1. The pattern and where it came from

**Stuart Riffle, "Understanding the Fourier Transform" (2011).** The canonical example. Riffle colored each part
of the discrete Fourier transform (energy, frequency, spin, signal, circle, average) and put one sentence under
it in the same colors: "To find the energy at a particular frequency, spin your signal around a circle at that
frequency, and average a bunch of points along that path." [checked, quote read from the original image] The
live site (#AltDevBlogADay) is gone, but the Wayback Machine has it (snapshot 2012-04-18, linked from
BetterExplained); an earlier search summary that said otherwise was wrong. Note that Riffle uses six colors,
with frequency colored in three places, which is more than CE1 allows: the canonical example works because each
color is named in the sentence, not because it is sparse. Matt Adereth's 2013 post reproduces it in MathJax with
`\definecolor` and `\color` [checked].

**Kalid Azad, BetterExplained "Colorized Math Equations."** A set of common formulas, each colored term by
term with a plain-English reading, plus a LaTeX template. It starts from Riffle's diagram and argues that the
plain-English description forces an analogy ("energy," "path," "spin") that the equation never states [checked].

**Math for Love, "Use color" (2011).** A teacher's argument for coloring equations in class, prompted by the
Fourier post. It points out that the symbols for "take an average" are spread across the whole DFT, which
color gathers back together [checked].

**Amit Patel, Red Blob Games, "Equation formatting" (2019, updated 2025)** [checked]. The most useful single
source because it records what failed. On the Lotka-Volterra equations:

- Labeling and coloring every symbol was "highly distracting."
- Dropping the symbol labels and coloring only the rabbit terms worked better.
- Describing expressions rather than symbols, with alignment and whitespace (Chris Olah's approach), was a
  real alternative to color.
- `\underbrace` annotations did not line up well in TeX.

Patel's list of other examples:

- Chris Olah uses layout instead of color.
- Keenan Crane gives equations background colors and gives the matching annotations foreground colors.
- Peter Bloem matches equation colors to the colors in his SVD diagrams.
- Shan Carter combines variable labels, expression labels and color.
- Fred Hohman keeps a list of notation-design examples.

**Piotr Migdał, `equations-explained-colorfully`** [checked, repository README]. An interactive tool:
terms are tagged `\mark[class]{...}`, definitions appear on hover, and it exports to LaTeX, Beamer and Typst.
Because hover and selection carry meaning, it still works in black and white. MIT license.

## 2. Evidence

The research is small and mostly not about mathematics as such.

- **Head, Xie and Hearst (2022), "Math Augmentation: How Authors Enhance the Readability of Formulas using
  Novel Visual Design Practices," CHI 2022, doi:10.1145/3491102.3501932** [secondary: citation checked on
  dblp; content from summaries]. The main design study. It combines a content analysis of augmented documents
  with interviews of their authors. Summaries report 16 kinds of augmentation in four groups (visual notation,
  style, annotation, interactivity), and authors saying current tools are slow and awkward for complex
  formulas. The last point is the case for the tooling below. Read the paper before citing the taxonomy.
- **Thomas, Carr and Guo (2024), "The effect of color-coding on students' perception of learning in
  introductory mechanics," arXiv:2411.14605** [checked, abstract]. Three color schemes in slide-based
  mechanics lectures. Students liked the color, and about 40% found it helped match related information or
  separate distinct information. They valued it most in the mathematics and for linking variables to verbal
  definitions and diagram elements. This measures perceived learning, not test scores. The paper describes
  earlier math-education results as mixed: some gains, some null results, no harm reported.
- **Reisslein, Johnson and Reisslein (2015), "Color Coding of Circuit Quantities in Introductory Circuit
  Analysis Instruction," IEEE Transactions on Education 58:7-14, doi:10.1109/TE.2014.2312674** [secondary:
  citation checked on Crossref, results from a summary]. High-school novices who saw color-coded circuit
  quantities learned circuit analysis better than a black-font group. This is the strongest outcome evidence,
  and it is about linking symbols to a diagram, which is the Riffle pattern.

What follows from this: the benefit, where there is one, comes from linking representations (equation to
prose, equation to diagram). Nothing supports coloring for its own sake.

## 3. Accessibility

- **Color must not be the only cue.** WCAG 1.4.1. "Accessibility for the Working Mathematician"
  (arXiv:2505.22667) applies it to math: add labels, shapes or text [secondary].
- **Text contrast.** WCAG 1.4.3 asks 4.5:1 for normal text. Math glyphs are thin, so the house palette takes
  no large-text discount. Okabe-Ito, the usual colorblind-safe palette, fails here: its orange and sky blue
  are about 2:1 on white. They are fine for chart fills and wrong for text.
- **Color-vision deficiency.** About 8% of men have some red-green deficiency. Pairs such as red and green,
  or orange and vermilion, collapse.

## 4. House rules

These are the rules the skill applies. CE numbers are the IDs used in the plugin's
`references/color-equations.md`.

1. **CE1. Color only what the prose discusses.** At most four colored terms per equation. Everything else stays
   in the body color, as glue.
2. **CE2. One color, one meaning, across the whole document.** The same term has the same color in the
   equation, in the sentence that explains it, and in any figure. Never reuse a color for a different term in
   a later equation. A color is notation and follows the same rules as a symbol.
3. **CE3. Color is never the only cue.** Each colored term is also named in words next to the equation, or
   labeled with a brace, an annotation or a hover tip. The test: the document still reads correctly in
   monochrome.
4. **CE4. Color meaningful subexpressions, not single symbols.** Color the operator with what it belongs to:
   `\frac{1}{N}\sum_n` together is "average."
5. **CE5. Use the house palette** (below) or check custom colors with `colorterms.py check`.
6. **CE6. A colored symbol is still notation.** Colored or not, a symbol means one thing. Never use color to tell
   apart two things that share a symbol; rename one.

Scope: use color for exposition (blog posts, slides, teaching notes, explainers). For journal papers, which are
often read in grayscale, prefer `annotate-equations` labels or underbraces, with color as a bonus at most.

## 5. Palette

Four colors, with Okabe-Ito hues darkened for text on white and a lighter variant for dark backgrounds. Every
pair is at least 0.06 apart in OKLab under normal vision and under simulated protanopia, deuteranopia and
tritanopia (Machado, Oliveira and Fernandes 2009 matrices). Each is also distinct from black and near-white
body text.

  | Name      | Light (on white) | Dark (on #222)   |
  | --------- | ---------------- | ---------------- |
  | blue      | `#0072B2`, 5.2:1 | `#56B4E9`, 6.9:1 |
  | vermilion | `#C24E00`, 4.8:1 | `#F28A4B`, 6.4:1 |
  | green     | `#005C3A`, 8.1:1 | `#7BE098`, 9.8:1 |
  | purple    | `#A23F80`, 5.9:1 | `#E08FC0`, 6.7:1 |

How it was chosen: Okabe-Ito blue passes as is. Vermilion and reddish purple were darkened until they reached
4.5:1. Okabe-Ito orange was dropped because, once darkened, it is indistinguishable from vermilion under every
simulation. Okabe-Ito bluish green, darkened, collapsed into blue under tritanopia and into purple under
deuteranopia, so a grid search over green hues found `#005C3A`, the best minimum distance from the other
three and from black. A fifth color could not be added without some pair colliding, which fits CE1.

## 6. Tools

All in `tools/colorterms/`. One spec format serves every target:

```yaml
colorterms:
  energy: {color: blue, label: "energy at frequency $k$"}
  signal: {color: green, label: "the signal"}
```

In math, `\term{energy}{X_k}`. In prose, `[energy]{term=energy}`.

  | Target                | Tool                                       | What it produces                                                                                      |
  | --------------------- | ------------------------------------------ | ----------------------------------------------------------------------------------------------------- |
  | Quarto HTML (MathJax) | `colorterms` Quarto extension (Lua filter) | `\class` plus CSS, dark-mode variants, hover labels on math and prose                                 |
  | Quarto HTML (KaTeX)   | same                                       | `{\color{#hex}...}`; light colors only, since KaTeX drops `\class` unless trusted                     |
  | Quarto PDF            | same                                       | `\definecolor` in the header, `\term`, `\termtext` macros                                             |
  | Quarto Typst          | same                                       | colored prose; math uncolored (Typst math has no `\color`)                                            |
  | Plain LaTeX           | `colorterms.sty`                           | `\defterm`, `\term`, `\termtext`, `[monochrome]` option; colors usable in `annotate-equations`        |
  | Obsidian, GitHub      | `colorterms.py expand`                     | rewrites to `{\color{#hex}...}`; prose as HTML spans (Obsidian) or inline math (GitHub strips styles) |
  | Any                   | `colorterms.py check`                      | contrast and color-vision report for a spec                                                           |

A legend (`::: colorterms-legend`) lists swatches with labels. `colorterms-mode: monochrome` drops all color,
for checking CE3.

Not built: a Vale or lint check for CE1-CE3. These need judgment and live in the skill's review step instead.

## Sources

Papers are in the Zotero `math-notation` collection: Head et al. `49QX7R25` (no PDF; ACM paywall), Dillon
Thomas et al. `JEC5ELT7` (PDF attached), Reisslein et al. `NFMHZLRK` (no PDF; IEEE paywall). Full-text
clippings of the web sources (Riffle via Wayback, Adereth, BetterExplained, Math for Love, Red Blob, Migdał's
README) are in the vault `Clippings/`, added 2026-10-28.

- Riffle, S. (2011). "Understanding the Fourier transform." #AltDevBlogADay. Wayback: https://web.archive.org/web/20120418231513/http://www.altdevblogaday.com/2011/05/17/understanding-the-fourier-transform/

- Adereth, M. (2013). "Colorful Equations with MathJax." https://adereth.github.io/blog/2013/11/27/colorful-equations/

- Azad, K. "Colorized Math Equations." https://betterexplained.com/articles/colorized-math-equations/

- Math for Love (2011). "Use color." https://mathforlove.com/2011/10/use-color/

- Patel, A. (2019, updated 2025). "Equation formatting." https://www.redblobgames.com/x/1913-equation-formatting/

- Migdał, P. equations-explained-colorfully. https://github.com/stared/equations-explained-colorfully

- John, S. T. annotate-equations (CTAN). https://ctan.org/pkg/annotate-equations

- Head, A., Xie, A., and Hearst, M. A. (2022). CHI 2022, 491:1-491:18. doi:10.1145/3491102.3501932

- Dillon Thomas, B. S., Carr, S., and Guo, S. (2024). arXiv:2411.14605

- Reisslein, Johnson, and Reisslein (2015). IEEE Trans. Educ. 58:7-14. doi:10.1109/TE.2014.2312674

- "Accessibility for the Working Mathematician." arXiv:2505.22667

- Machado, G. M., Oliveira, M. M., and Fernandes, L. A. F. (2009). "A physiologically-based model for
  simulation of color vision deficiency." IEEE TVCG 15(6):1291-1298.
