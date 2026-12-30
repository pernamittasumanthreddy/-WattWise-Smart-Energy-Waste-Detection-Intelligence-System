import pytest

from apps.energy.units import convert_energy


def test_energy_unit_conversions():
    assert convert_energy(1.0, "mwh", "kwh") == 1000.0
    assert convert_energy(1000.0, "kwh", "gj") == 3.6
    assert convert_energy(1.0, "kwh", "wh") == 1000.0
    with pytest.raises(ValueError):
        convert_energy(10.0, "kwh", "invalid")
