from apps.common.page_meta import build_pagination_meta


def test_pagination_meta():
    m = build_pagination_meta(52, page=2, page_size=25)
    assert m["total_pages"] == 3
    assert m["has_next"] is True and m["has_previous"] is True
