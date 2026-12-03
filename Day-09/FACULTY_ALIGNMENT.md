# Mapping faculty-provided Day 09 materials to Loomora

| Faculty example | Loomora adaptation |
|---|---|
| Sweet Crumbs / Groq | Loomora / Gemini |
| `bot.py` Telegram polling | `bot.py` Telegram polling with real Telegram ID-based approval |
| `tools.py` Sheet and SMTP writes | `adapters.py` optional gated Google Sheets/Gmail integrations; original Day08 `tools.py` retained |
| `agents.py` invoice + send_email | Day08 `agents.py` unchanged; its Operations save_fn is injected with the safe adapters |
| `team.py` unchanged | Day08 `team.py` unchanged |
| Bakery menu/eggless | Boutique catalogue and validated fictional draft |
| Approved order | **Approved training draft**; no real order, payment or shipping |
| Faculty `.env` | **Not copied**. Includes tokens/password fields; use fresh individual credentials locally |

The faculty's source shows the technical pattern, not a secure production deployment. No original faculty credentials have been used. Separate Day 08 tested behavior is preserved.
