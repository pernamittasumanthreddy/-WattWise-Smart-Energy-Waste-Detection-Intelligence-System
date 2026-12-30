import base64
import json

from apps.accounts.session_utils import inspect_jwt_metadata


def _fake_jwt(payload: dict) -> str:
    h = base64.urlsafe_b64encode(b'{"alg":"HS256"}').decode().rstrip("=")
    p = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    return f"{h}.{p}.sig"


def test_inspect_jwt_metadata():
    tok = _fake_jwt({"role": "energy_analyst", "organization_id": 2, "exp": 2000})
    active = inspect_jwt_metadata(tok, now_ts=1500)
    assert active["valid_structure"] is True
    assert active["expired"] is False
    assert active["remaining_seconds"] == 500
    assert active["role"] == "energy_analyst"

    expired = inspect_jwt_metadata(tok, now_ts=2500)
    assert expired["expired"] is True
    assert expired["remaining_seconds"] == 0
    assert inspect_jwt_metadata("malformed")["valid_structure"] is False
