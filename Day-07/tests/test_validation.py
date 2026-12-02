import pytest
from pydantic import ValidationError
from tools import CATALOGUE, DraftRequest, make_handoff


def test_day04_catalogue_and_prices():
    assert CATALOGUE["cotton kurti"] == 799
    assert CATALOGUE["linen dupatta"] == 399
    assert CATALOGUE["silk scarf"] == 599
    assert CATALOGUE["basic blouse stitching"] == 499


def test_plural_alias_normalized():
    request = DraftRequest(customer_name="Demo Asha", item="cotton kurtis", qty=2,
                           requested_date="24 December", urgent=False)
    assert request.item == "cotton kurti"
    assert make_handoff(request)["demo_total_inr"] == 1598


@pytest.mark.parametrize("value", [0, -1, 51, 1.2, "2", True])
def test_invalid_quantities_rejected(value):
    with pytest.raises(ValidationError):
        DraftRequest(customer_name="Demo Asha", item="cotton kurti", qty=value,
                     requested_date="Friday", urgent=False)


def test_missing_customer_date_rejected():
    with pytest.raises(ValidationError):
        DraftRequest(customer_name="", item="cotton kurti", qty=2,
                     requested_date="Friday", urgent=False)
    with pytest.raises(ValidationError):
        DraftRequest(customer_name="Demo Asha", item="cotton kurti", qty=2,
                     requested_date="", urgent=False)
