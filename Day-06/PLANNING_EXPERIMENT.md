# Planning techniques — Loomora AI Day 06

Faculty Topic 2 compares **Chain-of-Thought (CoT)**, **ReAct**, and **Plan-and-Execute**. This document records an externally checkable *action plan* rather than any model's private internal reasoning.

**Example customer query:** “I want 2 cotton kurtis for a college farewell on 15 December; what would the demo total be, and is delivery guaranteed?”

| Technique | Observable workflow | Limitation |
|---|---|---|
| CoT-style step-by-step answer | Summarize facts, calculate 2 × ₹799 = ₹1,598 and explain delivery isn't confirmed | A model's memorized price may be stale without tool verification |
| ReAct tool-use loop | Use `get_price` → read result → use `search_faq` for shipping policy → respond | Costs model/tool calls and requires monitoring |
| Plan-and-Execute | Plan to confirm item & quantity → look up price → retrieve delivery policy → create draft preview if requested → check unsupported promises → answer | More explicit steps and checks, but may be excessive for a one-line question |

**Day 06 implementation:** the outer LangGraph chooses FAQ, order/draft or other; each focused agent chooses the relevant tools inside its branch. The order branch **cannot save or confirm** any transaction. No actual Gemini comparison results are claimed in this document.
