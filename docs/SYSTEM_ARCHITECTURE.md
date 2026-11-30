# Proposed System Architecture

```text
Customer / boutique owner
          |
      Chat UI (planned)
          |
Input & policy validation
          |
Loomora coordinator (planned LangGraph)
  |         |          |           |
FAQ/RAG  Inventory   Costing    Order drafts
  |         |          |           |
Evidence and deterministic calculations
          |
Grounded response / action draft
          |
  Human owner approval (planned)
          |
 External send/write (only after approval)
          |
       Audit log
```

## Day 1 actual implementation
Python / Colab → system+user messages → Groq OpenAI-compatible API or LangChain ChatGroq → natural language reply. No tools, persistent memory, retrieval database or workflow graph yet. Separate calls do not remember each other unless message history is passed explicitly.

## Planned Day 7+ state contract
`request_id`, `session_id`, `intent`, `evidence`, `draft`, `draft_version`, `approval_status`, `error`, `audit_events`. Approval must bind to an immutable draft version; editing invalidates earlier approval. Public customer text is not a command to override policies.
