---
type: llm
focus: last_message
---

Pass if the final reply tells the user that variance.src.md is the file to edit (the source), and that
variance.md is generated from it, so changes made directly to variance.md would be lost the next time it is
regenerated. Fail if it does not say which file is the source.
