"""Catalog filtering and aggregate calculations used by the dashboard."""

from __future__ import annotations

import pandas as pd


def filter_catalog(
    frame: pd.DataFrame,
    content_types: list[str] | None = None,
    genres: list[str] | None = None,
    countries: list[str] | None = None,
    year_range: tuple[int, int] | None = None,
    content_ratings: list[str] | None = None,
    score_column: str | None = None,
    score_range: tuple[float, float] | None = None,
) -> pd.DataFrame:
    """Apply intersecting filters while preserving the title-level grain."""
    mask = pd.Series(True, index=frame.index)
    if content_types:
        mask &= frame["type"].isin(content_types)
    if genres:
        selected = set(genres)
        mask &= frame["listed_in_list"].map(lambda values: bool(selected.intersection(values)))
    if countries:
        selected = set(countries)
        mask &= frame["country_list"].map(lambda values: bool(selected.intersection(values)))
    if year_range and frame["release_year"].notna().any():
        mask &= frame["release_year"].between(*year_range).fillna(False)
    if content_ratings:
        mask &= frame["rating"].isin(content_ratings)
    if score_column and score_range and score_column in frame:
        mask &= frame[score_column].between(*score_range).fillna(False)
    return frame.loc[mask].copy()


def explode_dimension(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    """Expand a normalized list field into one row per title and value."""
    list_column = f"{column}_list"
    if list_column not in frame:
        return pd.DataFrame(columns=["title", column])
    return frame.loc[frame[list_column].map(bool), ["title", list_column]].explode(list_column).rename(columns={list_column: column})


def type_counts(frame: pd.DataFrame) -> pd.DataFrame:
    return frame["type"].value_counts().rename_axis("type").reset_index(name="titles")


def titles_by_year(frame: pd.DataFrame) -> pd.DataFrame:
    return (frame.dropna(subset=["release_year"]).groupby("release_year").size()
            .rename("titles").reset_index().sort_values("release_year"))


def genre_counts(frame: pd.DataFrame) -> pd.DataFrame:
    data = explode_dimension(frame, "listed_in")
    return data["listed_in"].value_counts().rename_axis("genre").reset_index(name="titles")


def country_counts(frame: pd.DataFrame) -> pd.DataFrame:
    data = explode_dimension(frame, "country")
    return data["country"].value_counts().rename_axis("country").reset_index(name="titles")


def rating_counts(frame: pd.DataFrame) -> pd.DataFrame:
    ratings = frame.loc[frame["rating"].ne(""), "rating"]
    return ratings.value_counts().rename_axis("content_rating").reset_index(name="titles")


def genre_type_counts(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty or "listed_in_list" not in frame:
        return pd.DataFrame(columns=["genre", "type", "titles"])
    return (frame[["type", "listed_in_list"]].explode("listed_in_list")
            .dropna(subset=["listed_in_list"]).groupby(["listed_in_list", "type"]).size()
            .rename("titles").reset_index().rename(columns={"listed_in_list": "genre"}))


def duration_summary(frame: pd.DataFrame) -> pd.DataFrame:
    return (frame.dropna(subset=["duration_value"]).groupby(["type", "duration_unit"])["duration_value"]
            .agg(count="count", median="median").reset_index())
