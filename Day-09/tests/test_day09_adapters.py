import csv
from pathlib import Path
from unittest.mock import patch
import pytest
import adapters
from tools import DraftRequest, make_handoff

@pytest.fixture
def demo():
    return make_handoff(DraftRequest(customer_name="Demo Mira", item="linen dupatta",
            qty=1,requested_date="29 December",urgent=False))

def test_disabled_external_by_default(monkeypatch,demo):
    monkeypatch.delenv("ENABLE_GOOGLE_SHEETS",raising=False)
    monkeypatch.delenv("ENABLE_GMAIL",raising=False)
    assert adapters.append_to_sheet_if_enabled(demo)=="SHEETS_DISABLED"
    assert adapters.email_owner_if_enabled(demo)=="GMAIL_DISABLED"

def test_nonconfigured_sheet_does_not_write(monkeypatch,demo):
    monkeypatch.setenv("ENABLE_GOOGLE_SHEETS","1")
    monkeypatch.delenv("SHEET_ID",raising=False)
    assert adapters.append_to_sheet_if_enabled(demo)=="SHEETS_NOT_CONFIGURED"

def test_nonconfigured_gmail_does_not_write(monkeypatch,demo):
    monkeypatch.setenv("ENABLE_GMAIL","1")
    monkeypatch.delenv("GMAIL_APP_PASSWORD",raising=False)
    assert adapters.email_owner_if_enabled(demo)=="GMAIL_NOT_CONFIGURED"

def test_one_local_record_and_duplicate_suppresses_external(tmp_path, monkeypatch,demo):
    monkeypatch.setenv("ENABLE_GOOGLE_SHEETS","0")
    monkeypatch.setenv("ENABLE_GMAIL","0")
    target=tmp_path/"approved_demo_drafts.csv"
    with patch.object(adapters,"append_to_sheet_if_enabled",return_value="SHEETS_WRITTEN") as sheet, \
         patch.object(adapters,"email_owner_if_enabled",return_value="GMAIL_SENT") as email:
        result=adapters.save_with_optional_adapters(demo,path=target)
        again=adapters.save_with_optional_adapters(demo,path=target)
    assert result.startswith("RECORDED_DEMO_DRAFT:")
    assert "SHEETS_WRITTEN" in result and "GMAIL_SENT" in result
    assert again.startswith("ALREADY_RECORDED_DEMO:")
    assert sheet.call_count==1 and email.call_count==1
    with open(target,newline='',encoding='utf-8') as file:
        assert len(list(csv.DictReader(file)))==1

def test_invalid_total_rejected_before_local_or_remote(tmp_path,demo):
    draft={**demo,"demo_total_inr":1}
    target=tmp_path/"local.csv"
    with patch.object(adapters,"append_to_sheet_if_enabled") as remote:
        with pytest.raises(ValueError):
            adapters.save_with_optional_adapters(draft,path=target)
    assert not target.exists() and not remote.called

def test_sheet_row_fields_match_local_schema(demo):
    row=adapters.demo_record_row(demo)
    assert len(row)==9 and row[1]=="Demo Mira" and row[7]==399
    assert row[-1]=="owner_approved_demo_draft"

def test_email_not_sent_with_empty_fields(monkeypatch,demo):
    monkeypatch.setenv("ENABLE_GMAIL","1")
    for var in ("GMAIL_ADDRESS","OWNER_EMAIL","GMAIL_APP_PASSWORD"):
        monkeypatch.delenv(var,raising=False)
    with patch.object(adapters.smtplib,"SMTP_SSL") as smtp:
        assert adapters.email_owner_if_enabled(demo)=="GMAIL_NOT_CONFIGURED"
        smtp.assert_not_called()
