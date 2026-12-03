import csv,uuid
from pathlib import Path
import pytest
from langgraph.types import Command
from tools import DraftRequest, make_handoff, save_approved_demo_draft
from team import build_graph

def config():return {"configurable":{"thread_id":"g08-"+uuid.uuid4().hex},"recursion_limit":15}

@pytest.fixture
def system(tmp_path):
    path=tmp_path/"drafts.csv"
    def sales(state):
        return {"draft":make_handoff(DraftRequest(customer_name="Demo Ravi",item="silk scarf",qty=1,
                requested_date="26 December",urgent=False)),"done":state.get("done",[])+["sales"]}
    def marketing(state):return {"post":"A marketing draft","done":state.get("done",[])+["marketing"]}
    def operations(state):
        assert state.get("approved") is True
        receipt=save_approved_demo_draft(state["draft"],path=path)
        return {"receipt":receipt,"done":state.get("done",[])+["operations"]}
    g=build_graph({"sales":sales,"marketing":marketing,"operations":operations})
    return g,path

def test_approval_pause_then_yes(system):
    g,path=system;c=config()
    x=g.invoke({"message":"Demo Ravi wants 1 scarf","done":[]},c)
    assert "__interrupt__" in x and not path.exists()
    x=g.invoke(Command(resume="yes"),c)
    assert x["approved"] is True
    assert "RECORDED_DEMO_DRAFT" in x["receipt"]
    with path.open() as f:assert len(list(csv.DictReader(f)))==1

@pytest.mark.parametrize("response",["no","maybe","yes please",True,""])
def test_decline_does_not_save(system,response):
    g,path=system;c=config()
    g.invoke({"message":"Demo Ravi wants 1 scarf","done":[]},c)
    x=g.invoke(Command(resume=response),c)
    assert x["receipt"]=="DECLINED_NOT_SAVED" and not path.exists()

def test_owner_routes_marketing_only(system):
    g,path=system
    x=g.invoke({"message":"Owner: write a post","done":[]},config())
    assert x["done"]==["marketing"] and "__interrupt__" not in x and not path.exists()

def test_disjoint_threads(system):
    g,path=system;a,b=config(),config()
    g.invoke({"message":"customer request","done":[]},a)
    g.invoke({"message":"customer request","done":[]},b)
    assert not path.exists()
    g.invoke(Command(resume="no"),a)
    assert g.get_state(b).next==("owner_approval",)
