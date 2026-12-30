from apps.recommendations.prioritizer import classify_recommendation_quadrant


def test_quadrant_classification():
    assert classify_recommendation_quadrant(500, "easy") == "quick_win"
    assert classify_recommendation_quadrant(500, "complex") == "major_project"
    assert classify_recommendation_quadrant(100, "easy") == "fill_in"
    assert classify_recommendation_quadrant(100, "moderate") == "low_priority"
