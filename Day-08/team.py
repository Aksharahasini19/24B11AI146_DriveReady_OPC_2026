"""Loomora Day 08 supervisor-loop graph: rules first, LLM judgement guarded.

Every specialist reports back. The ONLY edge to Operations comes after the
owner interrupt, and the Operations function also enforces approval.
"""
from __future__ import annotations
import json,logging
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from agents import owner_approval, decline
from tools import local_price_reply

log=logging.getLogger("team")

class TeamState(TypedDict, total=False):
    message:str        # app writes; supervisor, sales and marketing read
    reply:str          # workers write; app reads
    draft:dict         # Sales ONLY writes; owner and Operations read
    approved:bool      # owner node ONLY writes; routing/Operations read
    invoice:str        # Operations ONLY writes; app reads; preview only
    post:str           # Marketing ONLY writes; owner reads
    receipt:str        # Operations/decline writes; app reads
    done:list[str]     # workers append; supervisor reads
    next:str           # supervisor ONLY writes; conditional routing reads
    routing_reason:str # supervisor ONLY writes; log/audit

class Decision(BaseModel):
    next:Literal["sales","marketing","operations","FINISH"]
    reason:str=Field(min_length=3,max_length=160)

SUPERVISOR_PROMPT="""You supervise the fictional Loomora boutique.
Choose the next specialist; justify briefly. Sales handles customer questions and
draft requests. Marketing writes OWNER-requested drafts starting with Owner:.
Operations processes a complete owner-approved draft; NEVER bypass human approval.
Each specialist acts at most once. When finished choose FINISH.
Return only the structured next/reason fields.
"""

def choose_next(state, decider=None):
    """Hard-coded completion/approval guards override model suggestions."""
    done=state.get("done",[])
    if any(name in done for name in ("operations","decline","marketing")):
        return "FINISH","terminal specialist completed"
    if "sales" in done:
        return ("operations","complete draft needs owner approval") if state.get("draft") else ("FINISH","sales answered or requested missing details")
    owner=state.get("message","").lstrip().casefold().startswith("owner:")
    default="marketing" if owner else "sales"
    # An Owner:-prefixed message is a demo-only routing signal, not real authentication.
    # Marketing can only prepare draft copy, so no LLM is needed for this first route.
    # Avoids a 503/504 in the supervisor before Marketing even runs.
    if owner:
        return "marketing", "Owner-prefixed marketing DRAFT request; safe deterministic route"
    # Skip a redundant supervisor API call for an exact, validated price lookup.
    if not owner and local_price_reply(state.get("message", "")) is not None:
        return "sales", "simple demo catalogue price; deterministic safe route"
    if decider is None:
        return default,"deterministic initial route (offline)"
    summary={"message":state["message"],"done":done,"has_draft":bool(state.get("draft"))}
    answer=decider.invoke([("system",SUPERVISOR_PROMPT),("human",json.dumps(summary,ensure_ascii=False))])
    if not isinstance(answer,Decision):
        answer=Decision.model_validate(answer)
    if answer.next!=default:
        log.warning("supervisor model route %s overridden by safe first-route rule",answer.next)
        return default,"guard overrode model: "+answer.reason[:100]
    return answer.next,answer.reason

def build_graph(workers:dict, *, decider=None, checkpointer=None):
    """Inject fake workers in offline tests; no Gemini key or quota needed."""
    required={"sales","marketing","operations"}
    if set(workers)!=required:
        raise ValueError("Worker keys must be sales, marketing and operations")
    def supervisor(state):
        target,reason=choose_next(state,decider)
        log.info("supervisor -> %s: %s",target,reason)
        return {"next":target,"routing_reason":reason}
    def route(state):
        return state["next"]
    def after_approval(state):
        return "operations" if state.get("approved") is True else "decline"
    g=StateGraph(TeamState)
    for name,fn in [("supervisor",supervisor),("sales",workers["sales"]),
                    ("marketing",workers["marketing"]), ("owner_approval",owner_approval),
                    ("operations",workers["operations"]),("decline",decline)]:
        g.add_node(name,fn)
    g.add_edge(START,"supervisor")
    g.add_conditional_edges("supervisor",route,{"sales":"sales","marketing":"marketing",
                            "operations":"owner_approval","FINISH":END})
    g.add_conditional_edges("owner_approval",after_approval,{"operations":"operations",
                                                          "decline":"decline"})
    for name in ("sales","marketing","operations","decline"):
        g.add_edge(name,"supervisor")
    return g.compile(checkpointer=checkpointer or InMemorySaver())
