from apps.energy.schema_validator import validate_import_headers


def test_validate_import_headers():
    ok = validate_import_headers(["DateTime", "Consumption kWh", "Voltage"])
    assert ok["valid"] is True
    assert ok["mapped_columns"]["timestamp"] == "datetime"
    bad = validate_import_headers(["notes", "voltage"])
    assert bad["valid"] is False
    assert "kwh" in bad["missing_required"]
