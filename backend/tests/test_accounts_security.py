from apps.accounts.security import evaluate_password_strength


def test_password_strength_evaluator():
    weak = evaluate_password_strength("password")
    assert weak["level"] == "weak"
    assert weak["is_acceptable"] is False

    strong = evaluate_password_strength("Gr3en!Volt#2026")
    assert strong["level"] == "strong"
    assert strong["is_acceptable"] is True
    assert strong["entropy_bits"] > 80
