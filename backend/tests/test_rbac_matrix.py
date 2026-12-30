from apps.common.rbac_matrix import capabilities_for_role, role_can


def test_rbac_matrix_boundaries():
    assert role_can("super_admin", "org.delete") is True
    assert role_can("org_admin", "org.delete") is False
    assert role_can("energy_analyst", "ml.run") is True
    assert role_can("energy_analyst", "audit.read") is False
    assert role_can("building_operator", "maintenance.write") is True
    assert role_can("building_operator", "energy.import") is False
    assert len(capabilities_for_role("super_admin")) > len(capabilities_for_role("org_admin"))
