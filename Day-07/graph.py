"""LangGraph Day 07: Sales -> owner interrupt -> Operations/decline.

ONLY the Operations node writes a local CSV, and ONLY after exact owner yes.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable
from typing_extensions import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, END, StateGraph
from langgraph.types import interrupt

from tools import DraftRequest, make_handoff, save_approved_demo_draft


class LoomoraState(TypedDict, total=False):
    message: str
    draft: dict
    approved: bool
    reply: str
    receipt: str


def build_graph(extractor: Any, save_path: str | Path = "data/approved_demo_drafts.csv",
                checkpointer=None, save_fn: Callable = save_approved_demo_draft):
    """Dependency injection permits no-API tests of the real graph topology."""

    def sales_support(state: LoomoraState) -> dict:
        """Sales extracts a checked hand-off. No side effects here."""
        extracted = extractor.invoke(state["message"])
        draft = extracted if isinstance(extracted, DraftRequest) else DraftRequest.model_validate(extracted)
        return {"draft": make_handoff(draft)}

    def owner_approval(state: LoomoraState) -> dict:
        """The interrupt node MUST be side-effect free; it re-runs on resume."""
        decision = interrupt({
            "question": "OWNER ONLY: record this fictional boutique draft?",
            "draft": state["draft"],
            "choices": ["yes", "no"],
            "warning": "This is a training draft, not a real order or booking.",
        })
        # Explicit, exact yes/y; all other replies decline. Customer text cannot authorize.
        approved = isinstance(decision, str) and decision.strip().casefold() in ("yes", "y")
        return {"approved": approved}

    def operations(state: LoomoraState) -> dict:
        """Operations records only an owner-approved demo draft."""
        if state.get("approved") is not True:
            raise PermissionError("Operations requires the owner's explicit approval")
        receipt = save_fn(state["draft"], path=save_path)
        if receipt.startswith("RECORDED_DEMO_DRAFT:") or receipt.startswith("ALREADY_RECORDED_DEMO:"):
            return {
                "receipt": receipt,
                "reply": "Owner-approved fictional draft recorded locally for training. "
                         "This is NOT a confirmed booking, real order, or payment.",
            }
        raise RuntimeError("Draft was not recorded: " + receipt)

    def decline(state: LoomoraState) -> dict:
        return {
            "receipt": "DECLINED_NOT_SAVED",
            "reply": "The owner declined this fictional draft request. Nothing was saved or booked.",
        }

    def decision_edge(state: LoomoraState) -> str:
        return "operations" if state.get("approved") is True else "decline"

    workflow = StateGraph(LoomoraState)
    workflow.add_node("sales_support", sales_support)
    workflow.add_node("owner_approval", owner_approval)
    workflow.add_node("operations", operations)
    workflow.add_node("decline", decline)
    workflow.add_edge(START, "sales_support")
    workflow.add_edge("sales_support", "owner_approval")
    workflow.add_conditional_edges("owner_approval", decision_edge, {
        "operations": "operations", "decline": "decline",
    })
    workflow.add_edge("operations", END)
    workflow.add_edge("decline", END)
    return workflow.compile(checkpointer=checkpointer if checkpointer is not None else InMemorySaver())
