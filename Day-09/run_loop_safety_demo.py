"""Day 08 faculty loop experiment, isolated from real owner approval and local CSV writes.

This separate intentionally broken workflow has NO Gemini calls and NO operations
node. It demonstrates why the code-level finish rules and recursion limit matter.
"""
from langgraph.graph import StateGraph, START
from langgraph.errors import GraphRecursionError
from typing_extensions import TypedDict

class S(TypedDict, total=False):
    steps: int

def supervisor(state: S) -> dict:
    print("supervisor -> sales (deliberately forgot done/FINISH rule)")
    return {"steps": state.get("steps", 0) + 1}

def sales(state: S) -> dict:
    print("sales -> supervisor")
    return {"steps": state.get("steps", 0) + 1}

builder = StateGraph(S)
builder.add_node("supervisor", supervisor)
builder.add_node("sales", sales)
builder.add_edge(START, "supervisor")
builder.add_edge("supervisor", "sales")
builder.add_edge("sales", "supervisor")
graph = builder.compile()

if __name__ == "__main__":
    try:
        graph.invoke({"steps": 0}, config={"recursion_limit": 6})
    except GraphRecursionError:
        print("PASS: GraphRecursionError safely stopped the intentionally broken loop.")
        print("Production graph is unchanged; no invoice, order or CSV was written.")
    else:
        raise SystemExit("FAIL: expected the recursion limit to stop this loop")
