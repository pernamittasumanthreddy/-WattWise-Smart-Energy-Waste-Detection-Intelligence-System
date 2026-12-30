from apps.common.sanitizers import is_safe_extension, sanitize_filename


def test_filename_sanitizer():
    assert sanitize_filename("../../etc/passwd.csv") == "passwd.csv"
    assert " " not in sanitize_filename("energy report (2026).xlsx")
    assert is_safe_extension("meter.CSV") is True
    assert is_safe_extension("script.sh") is False
