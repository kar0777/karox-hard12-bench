import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("HARNESS_RACE_PROFILE", str(ROOT / "config" / "inference_profile_hard12_anthropic.json"))
os.environ.setdefault("HARNESS_RACE_AUDIT_DIR", tempfile.mkdtemp())
sys.path.insert(0, str(ROOT / "gateway"))
from race_audit import responses_request_for_chat_upstream  # noqa: E402


def test_assistant_text_moves_before_its_calls():
    items = [
        {"type": "message", "role": "user", "content": "x"},
        {"type": "function_call", "call_id": "a"},
        {"type": "function_call", "call_id": "b"},
        {"type": "message", "role": "assistant", "content": "t"},
        {"type": "function_call_output", "call_id": "a"},
        {"type": "function_call_output", "call_id": "b"},
    ]
    data = {"input": items}
    changed = responses_request_for_chat_upstream(data)
    order = [i.get("call_id") or i.get("role") for i in data["input"]]
    assert order == ["user", "assistant", "a", "b", "a", "b"]
    assert "assistant text before its calls x1" in changed


def test_plain_conversation_unchanged():
    items = [
        {"type": "message", "role": "user", "content": "x"},
        {"type": "message", "role": "assistant", "content": "t"},
        {"type": "function_call", "call_id": "a"},
        {"type": "function_call_output", "call_id": "a"},
    ]
    data = {"input": [dict(i) for i in items]}
    assert responses_request_for_chat_upstream(data) == []
    assert data["input"] == items
