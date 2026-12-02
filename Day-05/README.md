# Loomora AI — Day 05: Memory and RAG

**DriveReady OPC 2026 | Google Colab | Gemini 3.1 Flash-Lite | LangChain + LangGraph | ChromaDB**

Day 5 builds on **Day 4's exact implementation** (`day04_base.py`) for Loomora AI, a **fictional fashion-boutique learning prototype**. All sample names, prices and requests are synthetic. No live orders, payments, inventory, delivery, opening hours or real shopping service are connected.

## Day 05 faculty requirements

| Requirement | Loomora implementation |
|---|---|
| Short-term conversation memory | `InMemorySaver` checkpointer and independent `thread_id` values |
| Business knowledge | 20 Day 04 facts in `business_facts.txt`, one fact per chunk |
| Embeddings and vector DB | ChromaDB default **local** embedding model (normally MiniLM), upsert and semantic query |
| RAG tool | Typed `search_faq` LangChain tool with fact-source line numbers |
| Combined single agent | Gemini + `get_price` + `is_available` + `search_faq` + approval-gated `log_request` |
| Testing | `tests.csv` (14 independent cases) and `memory_tests.csv` (7 ordered turns), checkpointed actual outputs |
| Day 06 handoff | `WORKFLOW.md` outlines the decision graph |
| PDF tutorial | Optional standalone `PDF_RAG_Demo.ipynb` using PyMuPDF + Chroma; separate from the 20-fact core demo |

## Google Colab quick start

1. Open [Loomora AI Day 05 notebook](https://colab.research.google.com/github/Aksharahasini19/24B11AI146_DriveReady_OPC_2026/blob/main/Day-05/Loomora_AI_Day_05.ipynb).
2. Run **Section 0** (install). The notebook fetches the Day 05 Python files and CSVs automatically from this GitHub repository into Colab, so no companion-file manual upload is required.
3. Add `GEMINI_API_KEY` to **Colab → Secrets**, and enable notebook access. Never print or commit the key.
4. Run offline checks and index the 20 facts in Chroma. First-time embeddings may download ONNX/MiniLM assets. Chroma indexing uses **no Gemini requests**.
5. Initialize a Gemini agent with `task.build_agent()`. Execute the memory and tool/RAG trace samples; each agent turn may use multiple Gemini calls.
6. Run `task.run_agent_tests(agent, max_new=4)` repeatedly *only as needed*. It saves `day05_agent_results.csv` after each test, skips finished PASS/FAIL rows and retries ERROR cases on a later call. Start with 4 because Gemini may rate-limit multi-tool runs.
7. For isolation tests, create **a new agent** with a new checkpointer, then call `task.run_memory_tests(memory_agent)` once. The seven cases run in order; a restart resets RAM memory.
8. Download real CSV results from Colab, review false FAILs by reading the answer and tool trace, then commit your outputs. The project does **not** include fake results.

## Short practical explanations

- **Thread memory**: each `thread_id` keeps conversation context only in the current Colab runtime. Data is lost on runtime restart and is never shared across IDs.
- **RAG**: retrieve the closest facts, put them in the model's context, and answer only with facts supported by them. If a refund, discount, delivery or payment policy is **not** documented, say it is not confirmed. Vector similarity by itself does **not** prove relevance.
- **Chunking**: one Day 04 fact = one chunk. `task.split_text()` demonstrates overlapping chunks for longer texts; the optional PDF notebook uses that approach.
- **Google Sheets safety**: Day 04's `DraftRequest` Pydantic model and `DraftStore` approval gate remain in effect. The agent cannot approve a write on its own; the default store has no worksheet attached. Do not auto-retry uncertain writes.
- **API errors**: `429` and `503` are recorded as `ERROR`, not PASS. No automatic replay of an entire agent invocation after errors.

## Sources and provenance

- Faculty upload: *Day 5 · Memory and RAG: an agent that remembers and looks things up* (topics 1–8 and student 30% assignment).
- Faculty uploads: *RAG Working.html*, *RAG-2.ipynb* (embedding/chunking/PDF retrieval), and *Copy_of_Langgraph_Chatbot_With_Tools.ipynb* (LangGraph tools).
- Reference: [friend's Day 05 repository](https://github.com/SanthoshArigela/24B11AI019_DriveReady_OPC_2026/tree/main/Day-05). This Loomora implementation uses its **own** Gemini/boutique facts and code.
- Chroma and LangChain official docs: [Chroma collection guide](https://cookbook.chromadb.dev/core/collections/), [LangChain short-term memory](https://docs.langchain.com/oss/python/langchain/short-term-memory).

## Limitations

Gemini and Google Sheets **have not been executed from the artifact-generation environment**. Actual runs happen in your Colab session, which holds the API key and optional Google authorization. See `EXPERIMENT_RESULTS.md` for the accurate initial status.


## Execution status (2 December 2026)
The notebook in this folder was retrieved from the owner's connected Google Drive **after running it in Colab**; its saved code-cell outputs are included. The Chroma index contains 20 facts, offline checks passed and the memory-enabled agent and RAG demonstrations ran. The saved evaluation is **partial**: 2 PASS, 1 API ERROR, and 11 cases not yet attempted. Seven-turn memory evaluation is unrun; Google Sheets was not connected. See [EXPERIMENT_RESULTS.md](EXPERIMENT_RESULTS.md) for exact observations. Runtime evaluation CSV files have **not** been uploaded because they were not present in Google Drive; do not infer their presence from notebook output.
