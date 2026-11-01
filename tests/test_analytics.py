import pandas as pd

from src.analytics import country_counts, filter_catalog, genre_counts, titles_by_year, type_counts
from src.data_cleaning import clean_catalog
from src.insights import build_insights


def sample_catalog():
    return clean_catalog(pd.DataFrame({
        "title": ["One", "Two", "Three", "Four"],
        "type": ["Movie", "TV Show", "Movie", "Movie"],
        "release_year": [2000, 2000, 2001, 2002],
        "listed_in": ["Drama, Comedy", "Drama", "Comedy", None],
        "country": ["Canada, France", "Canada", "France", None],
        "rating": ["PG-13", "TV-MA", "PG", ""],
    }))


def test_core_analytics_split_multivalue_fields_at_title_grain():
    catalog = sample_catalog()
    assert genre_counts(catalog).set_index("genre")["titles"].to_dict() == {"Drama": 2, "Comedy": 2}
    assert country_counts(catalog).set_index("country")["titles"].to_dict() == {"Canada": 2, "France": 2}
    assert titles_by_year(catalog).set_index("release_year")["titles"].to_dict() == {2000: 2, 2001: 1, 2002: 1}
    assert type_counts(catalog).set_index("type")["titles"].to_dict() == {"Movie": 3, "TV Show": 1}


def test_filters_intersect_and_preserve_title_records():
    catalog = sample_catalog()
    result = filter_catalog(catalog, content_types=["Movie"], genres=["Drama"], countries=["Canada"], year_range=(1999, 2000))
    assert result["title"].tolist() == ["One"]
    assert filter_catalog(catalog, genres=["Unavailable"]).empty


def test_numeric_score_filter_ignores_missing_scores():
    catalog = sample_catalog()
    catalog["imdb_score"] = [8.2, 7.1, None, 9.0]
    result = filter_catalog(catalog, score_column="imdb_score", score_range=(8.0, 10.0))
    assert result["title"].tolist() == ["One", "Four"]


def test_insights_are_derived_from_current_filtered_data():
    catalog = filter_catalog(sample_catalog(), content_types=["Movie"])
    findings = build_insights(catalog)
    assert "Movies make up 100%" in findings[0]
    assert any("country" in finding.lower() and any(name in finding for name in ("Canada", "France")) for finding in findings)
    assert build_insights(catalog.iloc[0:0])[0].startswith("No titles match")
