import os
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def make_handler(reply="ok", prompt_tokens=5, **kwargs):
    from prompthandler import PromptHandler
    with patch("prompthandler.models.OpenAI"):
        handler = PromptHandler(api_key="test", **kwargs)
    completion = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=reply))],
        usage=SimpleNamespace(prompt_tokens=prompt_tokens),
    )
    handler.client.chat.completions.create.return_value = completion
    return handler


def test_token_counting_works_for_modern_models():
    handler = make_handler(model="gpt-4o-mini")
    tokens = handler.get_token_for_message([{"role": "user", "content": "hello world"}])
    assert isinstance(tokens, int) and tokens > 0


def test_completion_updates_history_and_uses_new_api():
    handler = make_handler(reply="Hi there")
    assert handler.get_completion("Hello") == "Hi there"
    assert handler.messages[-1] == {"role": "assistant", "content": "Hi there"}
    handler.client.chat.completions.create.assert_called()


def test_head_prompt_stays_and_body_truncates_over_limit():
    handler = make_handler(calibration_type="truncate", MAX_TOKEN=60)
    handler.add_system("SYSTEM RULES", to_head=True)
    for i in range(20):
        handler.add_user(f"message number {i}")
    handler.calibrate()
    assert handler.headers[0]["content"] == "SYSTEM RULES"
    assert handler.tokens < handler.MAX_TOKEN


def test_summary_calibration_replaces_body():
    handler = make_handler(reply="SUMMARY", calibration_type="summary", MAX_TOKEN=60)
    for i in range(20):
        handler.add_user(f"a fairly long message number {i} with words")
    handler.calibrate()
    assert any(m["content"] == "SUMMARY" for m in handler.body)
    assert handler.tokens < handler.MAX_TOKEN


def test_dump_and_load_roundtrip():
    handler = make_handler()
    handler.add_system("sys", to_head=True)
    handler.add_user("hi")
    data = handler.dump()
    restored = make_handler()
    restored.load(data)
    assert restored.headers == handler.headers and restored.body == handler.body
