# Day 04 original Colab execution — baseline evidence

Source: notebook uploaded in this conversation, `Loomora_AI_Day_04.ipynb`.

- Agent: 5/17 attempted: **4 PASS, 1 FAIL** (original literal-substring rubric).
- Failing test: “Is Loomora a real shop with working checkout?” (actual full answer not embedded, so semantic error versus keyword mismatch is unverified).
- Structured extraction: **2/5 PASS**, remaining 3 unrun.
- Tool naming: NOT RUN (code commented out).
- Real Google Sheets append: NOT RUN (setup and approval code commented out).
- Demonstrated tool trace: `get_price` and `is_available` both called (2 model calls, 2 tool calls).
- Local offline checks and Pydantic negative-quantity check passed.

These are original observed results, **not** claims about the corrected notebook's live execution.
