import json

from apps.audit.exporter import audit_rows_to_csv, audit_rows_to_json, sanitize_cell


def test_audit_export_formatting():
    assert sanitize_cell("=CMD|' /C calc'!A0").startswith("'=CMD")
    rows = [{"created_at": "2026-12-01", "action": "auth.login", "user_email": "a@b.com", "entity_type": "User", "entity_id": "1", "ip_address": "127.0.0.1"}]
    csv_out = audit_rows_to_csv(rows)
    assert "auth.login" in csv_out
    assert json.loads(audit_rows_to_json(rows))[0]["entity_id"] == "1"
