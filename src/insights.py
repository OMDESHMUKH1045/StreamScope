"""Dynamic, data-backed narrative findings for the current catalog slice."""

from __future__ import annotations

import pandas as pd

from src.analytics import country_counts, genre_counts, titles_by_year


def build_insights(frame: pd.DataFrame) -> list[str]:
    """Generate concise insights from the records in the current selection."""
    if frame.empty:
        return ["No titles match the current filters. Clear one or more filters to explore the catalog."]

    insights: list[str] = []
    movies = int(frame["type"].eq("Movie").sum())
    insights.append(f"Movies make up {movies / len(frame):.0%} of the selected catalog ({movies:,} of {len(frame):,} titles).")
    genres = genre_counts(frame)
    if not genres.empty:
        lead = genres.iloc[0]
        insights.append(f"{lead['genre']} is the most common genre, attached to {int(lead['titles']):,} selected titles.")
    years = titles_by_year(frame)
    if not years.empty:
        peak = years.loc[years["titles"].idxmax()]
        insights.append(f"The catalog's peak release year is {int(peak['release_year'])}, with {int(peak['titles']):,} titles.")
    countries = country_counts(frame)
    if not countries.empty:
        lead_country = countries.iloc[0]
        insights.append(f"{lead_country['country']} is the most represented production country ({int(lead_country['titles']):,} title-country entries).")
    return insights
