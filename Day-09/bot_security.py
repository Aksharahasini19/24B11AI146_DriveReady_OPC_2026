"""Pure input/auth checks, testable without Telegram or Gemini dependencies."""
from __future__ import annotations
import re

def owner_id_from_env(value: str | None) -> int:
    if not value or not value.strip().isdigit() or int(value) <= 0:
        raise ValueError("OWNER_CHAT_ID must be a positive Telegram user ID from /myid")
    return int(value)

def is_owner(user_id: int | None, owner_id: int) -> bool:
    return isinstance(user_id, int) and user_id == owner_id and owner_id > 0

def normalize_user_message(text: str, user_id: int | None, owner_id: int) -> str:
    """Only verified Telegram owner ID grants marketing route; text prefix alone cannot."""
    text = (text or "").strip()
    if len(text) > 1200:
        raise ValueError("Message is too long for this training demo")
    text = re.sub(r"^(?:owner\s*:\s*)+", "", text, flags=re.IGNORECASE).strip()
    if not text:
        raise ValueError("Please send a message")
    return "Owner: "+text if is_owner(user_id,owner_id) else text

def make_callback(action: str, thread_id: str) -> str:
    if action not in ("yes", "no") or not re.fullmatch(r"[a-f0-9]{24}", thread_id):
        raise ValueError("Invalid approval callback")
    return action+"|"+thread_id

def parse_callback(data: str) -> tuple[str,str]:
    parts=(data or "").split("|")
    if len(parts)!=2:
        raise ValueError("Malformed callback")
    make_callback(parts[0],parts[1])
    return parts[0],parts[1]
