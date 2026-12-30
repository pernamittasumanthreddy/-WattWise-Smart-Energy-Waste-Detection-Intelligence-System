from apps.common.security_checks import validate_security_config


def test_validate_security_config():
    bad = validate_security_config("wattwise-dev-only", True, ["*"], ["*"])
    assert bad["passed"] is False
    assert bad["issue_count"] == 4

    good = validate_security_config("x" * 48, False, ["wattwise.example.com"], ["https://wattwise.example.com"])
    assert good["passed"] is True
    assert good["issue_count"] == 0
