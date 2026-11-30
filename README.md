# Loomora AI 🧵

**Where creativity meets intelligence.**

**Loomora AI** is a proposed B2B FashionTech / RetailTech business that aims to make boutique operations easier through a human-supervised AI copilot. The initial target users are independent boutique owners, tailoring studios, fashion designers and small textile retailers in India.

> **Status:** Educational learning prototype for DriveReady OPC 2026, not an incorporated company, deployed product or commercially available service. The name has not been checked for trademark availability. All pricing, policy and inventory data below are fictional illustrations.

## The problem
Boutique teams commonly need to answer repetitive customer questions while tracking fabric stock, custom orders, measurements, due dates, quotations and production work. Scattered records can lead to duplicate work, delayed responses and inaccurate quotes. These are hypotheses that require customer interviews.

## Proposed product
**Loomora Copilot:** customer question → identify intention → retrieve approved boutique business facts or inventory evidence → prepare a helpful answer/quote/order draft → owner approval for any consequential action → audit record.

Initial use cases: fashion business FAQ assistant, inventory lookup, cost calculations, custom-order drafts, order status and owner-reviewed messaging. The first six days are incremental exercises, not yet a production agent.

## Day 1 — completed as source code (live API validation pending)
- [Day 01: How LLMs work and your first API call](Day-01/README.md)
- [Colab notebook](Day-01/Loomora_AI_Day_01.ipynb)
- [Python task](Day-01/task.py)
- [Unexecuted experiment record](Day-01/EXPERIMENT_RESULTS.md)
- [Offline tests](tests/test_day01.py)

The faculty's Sweet Crumbs bakery case study is used as a *teaching reference only*. Loomora AI uses its own original boutique-business prompts and illustrative facts.

## Official workshop schedule

| Day | Date (2026) | Faculty topic | Loomora AI deliverable |
|---|---|---|---|
| 01 | Nov 23 | How LLMs work and your first API call | Grounded boutique FAQ bot; token, temperature, hallucination and memory experiments |
| 02 | Nov 24 | Prompts that work, JSON and Python basics | Structured customer enquiry extraction and typed JSON |
| 03 | Nov 25 | Your first AI agent | Tool-using boutique FAQ / product assistant |
| 04 | Nov 26 | Tools, Pydantic and Google Sheets | Validated synthetic fabric-stock lookup and order drafts |
| 05 | Nov 27 | Memory and RAG | Per-thread memory and textile knowledge retrieval |
| 06 | Nov 28 | Workflows with LangGraph | Inventory/cost/order intent router |
| 07 | Nov 30 | Hand-offs and owner approval | Approval/resume workflow for drafts |
| 08 | Dec 01 | An AI workforce with a supervisor | Bounded supervisor and specialist workers |
| 09 | Dec 02 | Capstone: Telegram, Google Sheets and Gmail | Sandbox integrations with approval for writes/sends |
| 10 | Dec 03 | Reliable, safe and affordable agents | Errors, bounded retries, cost and safety checks |
| 11 | Dec 04 | Test it, prove it, show it | Evidence-backed regression tests and demo script |
| 12 | Dec 05 | Demo Day | Integrated, human-supervised demonstration |

Only Day 1 has been implemented in this package; later-day deliverables are plans subject to the respective faculty materials.

## Setup — GitHub + Colab (no local installation)
1. In GitHub, publish the repository files; do **not** commit secrets.
2. Visit [Google Colab](https://colab.research.google.com/), choose **GitHub**, enter this repository URL, and open `Day-01/Loomora_AI_Day_01.ipynb` after it is published. Or import the notebook directly from the ZIP if needed.
3. Create a Groq API key at https://console.groq.com/keys, add it under Colab **Secrets** as `GROQ_API_KEY`, and enable notebook access. Never share your key.
4. Run the notebook cells in order. It installs the two SDKs and makes the first API call using the Groq OpenAI-compatible endpoint.

Run offline tests with `python -m unittest discover -s tests -v` in a compatible Python environment or Colab. API tests were **not** executed while preparing this repository; actual responses and token usage must be collected during the student's run.

## Docs
- [Company profile](docs/COMPANY_PROFILE.md)
- [Product vision](docs/PRODUCT_VISION.md)
- [Business model](docs/BUSINESS_MODEL.md)
- [System architecture](docs/SYSTEM_ARCHITECTURE.md)
- [12-day roadmap](docs/DEVELOPMENT_ROADMAP.md)
- [MVP acceptance plan](docs/MVP_TEST_PLAN.md)
- [Security policy](SECURITY.md)

## Design rules
- Use LLMs for language tasks, not for calculating costs or changing orders directly.
- Do not fabricate inventory, service availability, delivery commitments or customer data.
- Treat all submitted customer text as untrusted; no automatic payment, order, stock update or customer message without explicit owner approval.
- Use synthetic test data until authorized customer consent and access controls exist.
# 24B11AI146_DriveReady_OPC_2026
# 24B11AI146_DriveReady_OPC_2026
