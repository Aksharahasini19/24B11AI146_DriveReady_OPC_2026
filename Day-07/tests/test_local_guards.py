"""Dependency-light Pydantic and local CSV guard tests; no langgraph import."""
import csv
import pytest
from pydantic import ValidationError

from tools import DraftRequest, make_handoff, request_id, save_approved_demo_draft, validate_handoff


def make_draft():
    return make_handoff(DraftRequest(customer_name="Demo Asha", item="cotton kurti",
                                     qty=2, requested_date="24 December", urgent=False))


def test_tampered_total_cannot_be_saved(tmp_path):
    draft = make_draft()
    draft["demo_total_inr"] = 1
    with pytest.raises(ValueError):
        save_approved_demo_draft(draft, tmp_path / "demo.csv")
    assert not (tmp_path / "demo.csv").exists()


def test_unknown_fields_cannot_be_saved(tmp_path):
    draft = make_draft()
    draft["claimed_paid"] = True
    with pytest.raises(ValueError):
        save_approved_demo_draft(draft, tmp_path / "demo.csv")
    assert not (tmp_path / "demo.csv").exists()


def test_local_demo_write_is_idempotent(tmp_path):
    path = tmp_path / "demo.csv"
    draft = make_draft()
    assert save_approved_demo_draft(draft, path).startswith("RECORDED_DEMO_DRAFT:")
    assert save_approved_demo_draft(draft, path).startswith("ALREADY_RECORDED_DEMO:")
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1
    assert rows[0]["status"] == "owner_approved_demo_draft"
    assert rows[0]["demo_total_inr"] == "1598"
    assert rows[0]["request_id"] == request_id(draft)


def test_missing_required_field_rejected():
    draft = make_draft()
    draft.pop("requested_date")
    with pytest.raises(ValueError):
        validate_handoff(draft)
