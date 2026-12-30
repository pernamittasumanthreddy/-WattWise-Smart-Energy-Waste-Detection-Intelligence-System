import json

from apps.common.logging_utils import format_json_event


def test_json_log_redaction():
    raw = format_json_event("auth.login", "INFO", {"email": "a@b.com", "password": "secret"})
    parsed = json.loads(raw)
    assert parsed["data"]["password"] == "[REDACTED]"
    assert parsed["data"]["email"] == "a@b.com"
