# Day 09 — Capstone adapter flow

```mermaid
flowchart TD
  TG[Telegram customer] --> B[bot.py adapter]
  B --> S[Day08 supervisor]
  S --> SA[Sales & Support]
  S --> MK[Marketing draft only]
  SA --> S
  MK --> S
  S -->|complete fictional draft| OA{Owner approval via Telegram ID + buttons}
  OA -->|Decline| D[No record]
  OA -->|Approve| OP[Operations: validation + local CSV]
  OP -->|optional opt-in| GS[Google Sheets mirror]
  OP -->|optional opt-in| GM[Gmail owner-only demo notification]
  OP --> S
  D --> S
```

- Only the verified `OWNER_CHAT_ID` Telegram user ID can approve.
- Customer text `Owner:` is stripped; it cannot spoof the owner.
- Owner approval still occurs through LangGraph `interrupt()` and `Command(resume=...)`.
- External adapters default to disabled.
- Telegram pending approvals and LangGraph `InMemorySaver` are **process-local**: restarting the bot invalidates buttons. No persistent queue or production durability.
- Any uncertain external write needs manual reconciliation; avoid reapproving or resubmitting after errors.
