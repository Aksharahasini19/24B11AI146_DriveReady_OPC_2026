import pytest
from bot_security import (is_owner, normalize_user_message, make_callback,
                          parse_callback, owner_id_from_env)

def test_only_owner_id_can_request_marketing():
    assert normalize_user_message("Owner: post about silk scarf",100,200)=="post about silk scarf"
    assert normalize_user_message("Owner: post about silk scarf",200,200)=="Owner: post about silk scarf"
    assert is_owner(100,200) is False
    assert is_owner(200,200) is True

def test_repeated_owner_prefix_cannot_spoof():
    assert normalize_user_message(" Owner: Owner: write post",111,222)=="write post"

def test_invalid_telegram_user_id():
    for value in (None,"","0","-55","owner"):
        with pytest.raises(ValueError):owner_id_from_env(value)

def test_callback_roundtrip():
    tid="abcdef1234567890abcdef12"
    assert parse_callback(make_callback("yes",tid))==("yes",tid)

@pytest.mark.parametrize("payload", ["yes|abcd","no|bad;rm","yes|"+"a"*80,"admin|"+"a"*24,"yes|"+"a"*24+"|x"])
def test_malformed_callback_rejected(payload):
    with pytest.raises(ValueError):parse_callback(payload)

def test_message_length_limited():
    with pytest.raises(ValueError):normalize_user_message("x"*1201,100,200)
