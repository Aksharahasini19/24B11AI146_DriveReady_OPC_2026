# Day 07 — Alignment with the faculty `code.zip` reference

The faculty ZIP has the source example under `code/` and uses **Sweet Crumbs bakery + Groq**. Loomora AI is the independent **fictional fashion-boutique + Gemini** adaptation. The design matches the essential exercise: Sales hand-off → owner approval pause → Operations/decline.

| Faculty source | Loomora version | Purpose |
|---|---|---|
| `code/app.py` | `app.py` | CLI, one new `thread_id` per demo request, `Command(resume=...)` |
| `code/graph.py` | `graph.py` | Pydantic extraction → `interrupt()` → approval conditional edge |
| `code/tools.py` | `tools.py` | Synthetic catalogue, Gemini extractor, owner-gated local CSV |
| `code/requirements.txt` | `requirements.txt` | Install project dependencies; Loomora uses `langchain-google-genai`, not `langchain-groq` |
| `code/data/orders.csv` | `data/.gitkeep` | **No pre-existing customer order data** bundled; only local synthetic approved drafts generated at runtime |
| `code/tests/test.csv` | `tests/demo_cases.csv` plus Python tests | Boutique-specific checks including yes/no approval and duplicate protection |
| no separate setup readme | `VS_CODE_SETUP.md` | Windows VS Code commands and private `.env` setup |

## Important differences by design

- Faculty example menu: plum cake, chocolate cake, cupcake. Loomora demo catalogue: cotton kurti, linen dupatta, silk scarf, basic blouse stitching. Don't mix prices or menu items.
- Faculty example calls `ChatGroq`; Loomora retains **Gemini 3.1 Flash-Lite**, consistent with Days 1–6.
- Faculty example's `save_order()` appends approved orders to `data/orders.csv`. Loomora's `save_approved_demo_draft()` validates a structured hand-off, computes the amount in Python, checks duplicate request IDs, and labels it a **fictional approved draft**, not a confirmed booking.
- Faculty example demonstrates only an order-approval subgraph (not the Day 6 FAQ router). Loomora Day 7 deliberately follows that scope; Day 6 remains in its folder.
- Run `python -m pytest -q` and `python run_offline_demo.py` first; no LLM quota is needed for deterministic graph tests. Then run `python app.py` for Gemini extraction.

## Security finding in the supplied archive

The instructor-provided `code.zip` includes a Windows `agenticai/` virtual environment and **nonempty** `.env` files and a `credentials.json` file under a directory named `.gitignore/`. These are not required for your own project, must **not** be published to GitHub, and must not be reused as your own credentials. An actual `.gitignore` is a **file** at the project root, not a directory holding sensitive files. If those credentials belong to your instructor, the instructor should check whether they were inadvertently shared and rotate any live secrets.

The Loomora package intentionally contains only `.env.example` with placeholder values, a genuine `.gitignore` file, and **no** instructor credentials or copied Windows virtual environment. Create your own `.venv` and private `.env` locally following `VS_CODE_SETUP.md`.
