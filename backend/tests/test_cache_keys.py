from apps.common.cache_keys import build_org_cache_key


def test_org_cache_keys_isolated_and_deterministic():
    k1 = build_org_cache_key(1, "dash", {"a": 1, "b": 2})
    k2 = build_org_cache_key(1, "dash", {"b": 2, "a": 1})
    k3 = build_org_cache_key(2, "dash", {"a": 1, "b": 2})
    assert k1 == k2
    assert k1 != k3
