"""Reusable, defensive transformations for movie and TV catalogs."""

from __future__ import annotations

import re
from typing import Iterable

import numpy as np
import pandas as pd

ALIASES = {
    "show_id": ("show_id", "id", "title_id"),
    "type": ("type", "content_type", "category"),
    "title": ("title", "name"),
    "director": ("director", "directors"),
    "cast": ("cast", "actors"),
    "country": ("country", "countries", "production_country"),
    "date_added": ("date_added", "added_date", "available_date"),
    "release_year": ("release_year", "year", "release_date_year"),
    "rating": ("rating", "content_rating", "maturity_rating", "mpaa_rating"),
    "imdb_score": ("imdb_score", "imdb_rating", "imdb"),
    "tmdb_score": ("tmdb_score", "tmdb_rating", "tmdb"),
    "duration": ("duration", "runtime", "seasons"),
    "listed_in": ("listed_in", "genres", "genre"),
    "description": ("description", "overview", "synopsis"),
}
OPTIONAL_TEXT = (
    "show_id", "title", "type", "director", "cast", "country", "rating",
    "duration", "listed_in", "description",
)
MULTI_VALUE_COLUMNS = ("listed_in", "country")


def _column_key(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Map common source headers to StreamScope's canonical column names."""
    result = frame.copy()
    result.columns = [_column_key(col) for col in result.columns]
    rename: dict[str, str] = {}
    for canonical, aliases in ALIASES.items():
        for alias in aliases:
            key = _column_key(alias)
            if key in result.columns:
                rename[key] = canonical
                break
    return result.rename(columns=rename)


def split_multi_value(value: object) -> list[str]:
    """Split comma-delimited catalog fields, removing blanks and duplicates."""
    if value is None or (not isinstance(value, (list, tuple, set)) and pd.isna(value)):
        return []
    if isinstance(value, (list, tuple, set)):
        values: Iterable[object] = value
    else:
        values = str(value).split(",")
    cleaned = [re.sub(r"\s+", " ", str(part)).strip() for part in values]
    return list(dict.fromkeys(item for item in cleaned if item and item.lower() not in {"nan", "none", "unknown", "n/a"}))


def _parse_duration(value: object) -> tuple[float, str]:
    if pd.isna(value):
        return np.nan, ""
    match = re.search(r"(\d+(?:\.\d+)?)", str(value).replace(",", ""))
    if not match:
        return np.nan, ""
    unit = "season" if re.search(r"season|\bseasons?\b", str(value), re.I) else "min"
    return float(match.group(1)), unit


def clean_catalog(frame: pd.DataFrame) -> pd.DataFrame:
    """Clean common catalog fields and derive normalized analysis columns."""
    result = frame.copy()
    for column in OPTIONAL_TEXT:
        if column not in result:
            result[column] = ""
        result[column] = result[column].fillna("").astype(str).str.replace(r"\s+", " ", regex=True).str.strip()

    result = result[result["title"].ne("") & result["type"].ne("")].copy()
    result["type"] = result["type"].str.casefold().replace({"movie": "Movie", "tv show": "TV Show", "tv series": "TV Show"})
    result["type"] = result["type"].where(result["type"].isin(["Movie", "TV Show"]), result["type"].str.title())

    if "release_year" not in result:
        result["release_year"] = np.nan
    result["release_year"] = pd.to_numeric(result["release_year"], errors="coerce")
    result["release_year"] = result["release_year"].round().astype("Int64")
    if "date_added" not in result:
        result["date_added"] = ""
    result["date_added"] = pd.to_datetime(result["date_added"], errors="coerce", format="mixed")
    for column in MULTI_VALUE_COLUMNS:
        result[f"{column}_list"] = result[column].map(split_multi_value)
    durations = result["duration"].map(_parse_duration)
    result["duration_value"] = pd.Series([item[0] for item in durations], index=result.index, dtype="float64")
    result["duration_unit"] = [item[1] for item in durations]

    for column in ("imdb_score", "tmdb_score", "score", "popularity"):
        if column in result:
            result[column] = pd.to_numeric(result[column], errors="coerce")
    numeric_rating = pd.to_numeric(result["rating"], errors="coerce")
    numeric_rating_coverage = numeric_rating.notna().sum() / max(result["rating"].ne("").sum(), 1)
    if numeric_rating_coverage >= 0.8 and numeric_rating.notna().any():
        result["numeric_rating"] = numeric_rating
        result.loc[numeric_rating.notna(), "rating"] = ""

    if "show_id" in result and result["show_id"].ne("").any():
        result = result.drop_duplicates(subset="show_id", keep="first")
    else:
        result = result.drop_duplicates(subset=["title", "type", "release_year"], keep="first")
    return result.reset_index(drop=True)
