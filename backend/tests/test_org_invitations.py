from apps.organizations.invitations import create_invite_token, verify_invite_token


def test_invite_token_roundtrip_and_tamper():
    tok = create_invite_token("User@Corp.com", 7, "energy_analyst", "dev-secret", ttl_seconds=3600, now_ts=1000)
    ok = verify_invite_token(tok, "dev-secret", now_ts=2000)
    assert ok is not None
    assert ok["email"] == "user@corp.com"
    assert ok["org_id"] == 7
    assert verify_invite_token(tok, "wrong-secret", now_ts=2000) is None
    assert verify_invite_token(tok, "dev-secret", now_ts=5000) is None
