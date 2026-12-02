"""Security-critical training checks for LangGraph human-in-the-loop."""
import csv
import uuid

import pytest
from langgraph.types import Command
from graph import build_graph
from tools import DraftRequest, make_handoff, request_id, save_approved_demo_draft, validate_handoff


def config():
    return {"configurable": {"thread_id": f"test-{uuid.uuid4().hex}"}}


def row_count(path):
    if not path.exists():
        return 0
    with path.open(encoding="utf-8", newline="") as f:
        return len(list(csv.DictReader(f)))


def test_yes_records_exactly_one_demo_draft(tmp_path, fake_extractor):
    path = tmp_path / "demo.csv"
    graph = build_graph(fake_extractor, save_path=path)
    cfg = config()
    pending = graph.invoke({"message": "Demo Asha wants two cotton kurtis on 24 December"}, cfg)
    assert "__interrupt__" in pending
    assert not path.exists()  # nothing saved BEFORE the owner's yes
    assert pending["__interrupt__"][0].value["draft"]["demo_total_inr"] == 1598
    finished = graph.invoke(Command(resume="yes"), cfg)
    assert finished["approved"] is True
    assert row_count(path) == 1
    assert "RECORDED_DEMO_DRAFT" in finished["receipt"]
    assert "NOT a confirmed" in finished["reply"]


def test_no_does_not_write(tmp_path, fake_extractor):
    path = tmp_path / "demo.csv"
    graph = build_graph(fake_extractor, save_path=path)
    cfg = config()
    pending = graph.invoke({"message": "Demo Asha wants two cotton kurtis on 24 December"}, cfg)
    assert "__interrupt__" in pending
    finished = graph.invoke(Command(resume="no"), cfg)
    assert finished["approved"] is False
    assert finished["receipt"] == "DECLINED_NOT_SAVED"
    assert not path.exists()


def test_anything_except_explicit_yes_declines(tmp_path, fake_extractor):
    path = tmp_path / "demo.csv"
    graph = build_graph(fake_extractor, save_path=path)
    for decision in ("sure", "", "yes please", True, "maybe"):
        cfg = config()
        graph.invoke({"message": "Demo Asha wants two kurtis"}, cfg)
        finished = graph.invoke(Command(resume=decision), cfg)
        assert finished["approved"] is False
    assert not path.exists()


def test_unsupported_item_fails_before_approval(tmp_path, fake_extractor):
    path = tmp_path / "demo.csv"
    graph = build_graph(fake_extractor, save_path=path)
    with pytest.raises(Exception):
        graph.invoke({"message": "Demo Asha wants 3 donuts for Friday"}, config())
    assert not path.exists()


def test_missing_date_fails_before_approval(tmp_path, fake_extractor):
    path = tmp_path / "demo.csv"
    graph = build_graph(fake_extractor, save_path=path)
    with pytest.raises(Exception):
        graph.invoke({"message": "Demo Asha wants two cotton kurtis - missing date"}, config())
    assert not path.exists()


def test_handoff_rejects_tampering():
    record = DraftRequest(customer_name="Demo Asha", item="cotton kurti", qty=2,
                          requested_date="24 December", urgent=False, notes="")
    handoff = make_handoff(record)
    assert validate_handoff(handoff) == record
    bad = dict(handoff, demo_total_inr=1)
    with pytest.raises(ValueError):
        validate_handoff(bad)
    assert request_id(handoff).startswith("loomora-")


def test_csv_save_is_single_process_idempotent(tmp_path):
    path = tmp_path / "demo.csv"
    handoff = make_handoff(DraftRequest(customer_name="Demo Asha", item="cotton kurti",
                                       qty=2, requested_date="24 December", urgent=False))
    first = save_approved_demo_draft(handoff, path)
    second = save_approved_demo_draft(handoff, path)
    assert first.startswith("RECORDED_DEMO_DRAFT:")
    assert second.startswith("ALREADY_RECORDED_DEMO:")
    assert row_count(path) == 1


def test_interrupted_sessions_are_separate(tmp_path, fake_extractor):
    path = tmp_path / "demo.csv"
    graph = build_graph(fake_extractor, save_path=path)
    a, b = config(), config()
    graph.invoke({"message": "Demo Asha wants two cotton kurtis"}, a)
    graph.invoke({"message": "Demo Asha wants two cotton kurtis"}, b)
    assert not path.exists()
    answer = graph.invoke(Command(resume="no"), a)
    assert answer["approved"] is False
    # B still has a pending interrupt, and neither request was saved.
    snapshot = graph.get_state(b)
    assert snapshot.next == ("owner_approval",)
    assert not path.exists()
