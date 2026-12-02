# Loomora AI Day 08 — role cards and shared state contract

| Role | Job | Tools | Reads | Writes | Approval | Never |
|---|---|---|---|---|---|---|
| Marketing | Draft short social posts for owner review | Gemini text model | `message` | `post`, `reply`, `done` | Human before public posting (no posting tool provided) | Invent offers or publish |
| Sales & Support | Answer demo questions; collect complete fictional draft requests | `get_price`, `is_available`, `search_faq` | `message` | `reply`, `draft`, `done` | No saving permissions | Promise stock/shipping, save drafts |
| Operations | Record a validated owner-approved fictional draft and produce invoice *preview* | `save_approved_demo_draft` | `draft`, `approved` | `receipt`, `invoice`, `reply`, `done` | Exact `yes` via terminal `interrupt` | Write unapproved/changed draft, confirm real order/payment |
| Supervisor | Choose next specialist, apply hard safety rules first | Structured Gemini decision | `message`, `done`, presence of `draft` | `next`, `routing_reason` | Operations route always enters owner gate | Direct write or skip gate |

**State contract:** `TeamState` in `team.py` marks each field's writer/reader.
Sales is sole writer of `draft`; Operations only writes `invoice` and a saved-draft receipt.
`reply` and `done` have multiple sequential writers by design.

**Security:** A literal prefix `Owner:` is only a training/demo classification, **not authenticated proof of ownership**. It can only request unposted marketing text. The actual save gate requires separate local terminal input; do not deploy this app publicly without real authentication and persistent checkpoints.
