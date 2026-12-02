# Day 05 to Day 06 — Loomora Single-Agent Workflow

The faculty requests a diagram of a customer request to prepare for Day 06 LangGraph.

```mermaid
flowchart TD
    A[New customer message] --> B[Resolve thread_id / load checkpoint]
    B --> C{Question type?}
    C -->|Price / quantity| D[get_price tool]
    C -->|Demo catalogue membership| E[is_available tool]
    C -->|Boutique policy / FAQ| F[search_faq tool]
    F --> G[Chroma retrieves business facts]
    C -->|Draft request| H[Pydantic validate request]
    H --> I{Human approves exact draft via Python?}
    I -->|No| J[Do not save]
    I -->|Yes, demo worksheet connected| K[log_request: Google Sheets draft]
    D --> L[Grounded response]
    E --> L
    G --> L
    J --> L
    K --> L
    L --> M[Store thread messages in InMemorySaver]
    M --> N[Reply to customer]
```

**Safety**: No real payments/orders, delivery promises or stock confirmations. No automated writes without external Python approval. `InMemorySaver` is only session memory, not customer-profile storage. The diagram is a conceptual Day 06 handoff, not a production workflow.
