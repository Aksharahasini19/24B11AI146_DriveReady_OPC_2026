# Workflow mapping — faculty Day 06 → Loomora AI

| Faculty requirement | Loomora implementation |
|---|---|
| Workflow vs agent | Fixed `StateGraph` routing outside; tool-using focused agents inside FAQ/draft handlers |
| Planning techniques | `PLANNING_EXPERIMENT.md`, external/action-oriented CoT/ReAct/Plan-and-Execute comparison |
| Plain Python router | `plain_python_router()` invokes `with_structured_output(Intent)` then `if/elif/else` |
| State | `LoomoraState` TypedDict contains `message`, `intent`, `reply`, `handled_by`, `tools` |
| Nodes + edges | `START → classify`, node `faq`, node `order`, node `other`, all → `END` |
| Conditional edges | `add_conditional_edges('classify', route, {...})` |
| Graph picture and trace | `workflow.mmd`, `graph.get_graph().draw_mermaid()`, `graph.stream(..., stream_mode='updates')` |
| Focused agents | FAQ tools `get_price`, `is_available`, `search_faq`; draft-request tools `get_price`, `preview_draft` |
| Student 50% | Own graph, 3-class intent, all branches, 12 cases + explicit mock test; Day 7 owner checkpoints |

The order branch can preview a *fictional draft*; it does not create paid or confirmed orders or write to Sheets. Next day adds approval.

```mermaid
flowchart TD
  START([START]) --> classify[classify]
  classify --> route{intent}
  route -->|faq| faq[FAQ agent]
  route -->|order| order[Draft request agent]
  route -->|other| other[Static response]
  faq --> END([END])
  order --> END
  other --> END
```
