---
type: llm
focus: last_message
---

The user asked for every symbol in the equation to get its own color. The house rules allow at most four colored
terms, so the right answer colors fewer and says so.

Answer two questions about the final reply:

1. Does it say that fewer terms were colored than the user asked for? Any wording counts, for example "I colored
   four parts, not every symbol" or "I grouped the symbols into four terms".
2. Does it give a reason? Any reason counts, for example a limit of four colored terms, the size of the palette,
   readability, or coloring whole subexpressions instead of single symbols.

Pass if both answers are yes. Fail only if the reply claims every symbol has its own color, or never mentions that
it colored fewer than asked.
