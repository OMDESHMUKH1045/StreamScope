import pandas as pd

from src.data_cleaning import clean_catalog, normalize_columns, split_multi_value


def test_split_multi_value_trims_splits_and_deduplicates():
    assert split_multi_value(" Drama, International Movies,Drama, ") == ["Drama", "International Movies"]
    assert split_multi_value(None) == []
    assert split_multi_value([" Canada ", "Canada", "United States"]) == ["Canada", "United States"]


def test_clean_catalog_handles_missing_values_dates_and_duration():
    raw = pd.DataFrame({
        "Title": ["  Film  ", "Series"],
        "Type": ["movie", "TV show"],
        "Release Year": ["2020", "bad"],
        "Date Added": ["September 25, 2021", "not a date"],
        "Genres": [" Drama, International Movies ", None],
        "Country": [" Canada, United States ", None],
        "Duration": ["95 min", "2 Seasons"],
        "Rating": ["PG-13", None],
    })
    cleaned = clean_catalog(normalize_columns(raw))
    assert cleaned.loc[0, "title"] == "Film"
    assert cleaned.loc[0, "type"] == "Movie"
    assert cleaned.loc[1, "type"] == "TV Show"
    assert cleaned.loc[0, "release_year"] == 2020
    assert pd.isna(cleaned.loc[1, "release_year"])
    assert cleaned.loc[0, "date_added"] == pd.Timestamp("2021-09-25")
    assert pd.isna(cleaned.loc[1, "date_added"])
    assert cleaned.loc[0, "listed_in_list"] == ["Drama", "International Movies"]
    assert cleaned.loc[1, "listed_in_list"] == []
    assert cleaned.loc[1, "rating"] == ""
    assert cleaned.loc[1, "duration_value"] == 2
    assert cleaned.loc[1, "duration_unit"] == "season"


def test_clean_catalog_drops_duplicate_ids_and_malformed_titles():
    raw = pd.DataFrame({"show_id": ["s1", "s1", "s2"], "title": ["A", "A duplicate", ""], "type": ["Movie", "Movie", "TV Show"]})
    cleaned = clean_catalog(raw)
    assert len(cleaned) == 1
    assert cleaned.loc[0, "title"] == "A"


def test_numeric_rating_is_preserved_as_a_score_not_maturity_label():
    raw = pd.DataFrame({"title": ["A", "B"], "type": ["Movie", "Movie"], "rating": ["8.2", "7.4"]})
    cleaned = clean_catalog(raw)
    assert cleaned["numeric_rating"].tolist() == [8.2, 7.4]
    assert cleaned["rating"].tolist() == ["", ""]
