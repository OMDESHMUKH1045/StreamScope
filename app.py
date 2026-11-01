"""StreamScope: an interactive catalog intelligence dashboard."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pycountry
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analytics import (
    country_counts,
    duration_summary,
    filter_catalog,
    genre_counts,
    genre_type_counts,
    rating_counts,
    titles_by_year,
    type_counts,
)
from src.config import get_data_path
from src.data_loader import DatasetError, load_catalog
from src.insights import build_insights

st.set_page_config(page_title="StreamScope · Content intelligence", page_icon="S", layout="wide", initial_sidebar_state="expanded")

PALETTE = {
    "paper": "#111513",
    "panel": "#181e1b",
    "panel_raised": "#202823",
    "ink": "#f2f4ed",
    "muted": "#9ba79d",
    "soft": "#c2cbc2",
    "line": "#303a34",
    "accent": "#c4f36b",
    "accent_ink": "#17200d",
    "secondary": "#7fc9b8",
    "warm": "#f0b36e",
    "violet": "#b2a2e8",
    "coral": "#e58f94",
    "map_low": "#25332b",
    "focus": "#d0ff83",
}

st.markdown(
    """<style>
/* Hallmark · shape: app screen · theme: custom graphite and citron · screen: catalog intelligence · v2.0.0 */
:root {
  --color-paper: #111513;
  --color-panel: #181e1b;
  --color-panel-raised: #202823;
  --color-ink: #f2f4ed;
  --color-soft: #c2cbc2;
  --color-muted: #9ba79d;
  --color-line: #303a34;
  --color-accent: #c4f36b;
  --color-accent-ink: #17200d;
  --color-secondary: #7fc9b8;
  --color-warm: #f0b36e;
  --color-violet: #b2a2e8;
  --color-coral: #e58f94;
  --color-map-low: #25332b;
  --color-focus: #d0ff83;
  --font-ui: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --radius-card: 14px;
  --radius-control: 9px;
  --dur-micro: 100ms;
}
html, body { overflow-x: clip; background: var(--color-paper); }
[data-testid="stAppViewContainer"], [data-testid="stHeader"] { background: var(--color-paper); color: var(--color-ink); }
[data-testid="stHeader"] { height: 2.6rem; }
[data-testid="stSidebar"] { background: var(--color-panel); border-right: 1px solid var(--color-line); }
[data-testid="stSidebar"] > div:first-child { padding-top: 1rem; }
[data-testid="stMain"] .block-container { max-width: 1480px; padding-top: 1.8rem; padding-bottom: 4rem; }
body, p, div, label, input, button, textarea { font-family: var(--font-ui); }
h1, h2, h3 { color: var(--color-ink); letter-spacing: -0.035em; overflow-wrap: break-word; min-width: 0; }
h1 { font-size: clamp(2.1rem, 3vw, 3.15rem); font-weight: 650; line-height: 1.04; margin-bottom: .38rem; }
h2 { font-size: 1.5rem; font-weight: 600; margin: 0 0 .25rem 0; }
h3 { font-size: 1.05rem; font-weight: 600; }
p, [data-testid="stMarkdownContainer"] { color: var(--color-soft); }
.topline { display: flex; align-items: flex-start; justify-content: space-between; gap: 1.5rem; padding: .45rem 0 1.55rem; border-bottom: 1px solid var(--color-line); margin-bottom: 1.4rem; }
.topline p { margin: .25rem 0 0; color: var(--color-muted); font-size: 1rem; }
.brand-mark { color: var(--color-accent); font-size: .78rem; font-weight: 700; letter-spacing: .02em; white-space: nowrap; padding-top: .4rem; }
.section-title { display: flex; align-items: end; justify-content: space-between; gap: 1rem; margin: 1.7rem 0 .8rem; }
.section-title p { margin: 0; font-size: .9rem; color: var(--color-muted); }
.metric { background: var(--color-panel); border: 1px solid var(--color-line); border-radius: var(--radius-card); padding: 1rem 1.1rem; min-height: 7.35rem; }
.metric-label { color: var(--color-muted); font-size: .82rem; margin-bottom: .75rem; }
.metric-value { color: var(--color-ink); font-variant-numeric: tabular-nums; white-space: nowrap; font-size: clamp(1.18rem, 1.65vw, 1.8rem); line-height: 1; font-weight: 650; letter-spacing: -0.04em; }
.metric-note { color: var(--color-muted); font-size: .77rem; margin-top: .55rem; }
.insight { border-left: 2px solid var(--color-accent); padding: .15rem 0 .15rem .8rem; color: var(--color-soft); margin: .75rem 0; }
.detail-label { color: var(--color-muted); font-size: .78rem; margin-bottom: .16rem; }
.detail-value { color: var(--color-ink); margin-bottom: .8rem; }
.data-note { color: var(--color-muted); font-size: .82rem; padding: .65rem .8rem; border: 1px solid var(--color-line); border-radius: var(--radius-control); background: var(--color-panel); }
div[data-testid="stButton"] > button, div[data-testid="stDownloadButton"] > button { min-height: 2.4rem; border-radius: var(--radius-control); border: 1px solid var(--color-line); background: var(--color-panel-raised); color: var(--color-ink); transition: background-color var(--dur-micro) ease, border-color var(--dur-micro) ease; }
div[data-testid="stButton"] > button:hover, div[data-testid="stDownloadButton"] > button:hover { border-color: var(--color-accent); color: var(--color-ink); }
div[data-testid="stButton"] > button:focus-visible, div[data-testid="stDownloadButton"] > button:focus-visible, input:focus-visible, [role="combobox"]:focus-visible { outline: 3px solid var(--color-focus); outline-offset: 2px; }
[data-baseweb="select"] > div, [data-baseweb="input"] > div { background: var(--color-panel); border-color: var(--color-line); border-radius: var(--radius-control); }
[data-baseweb="select"] *, [data-baseweb="input"] input { color: var(--color-ink); }
[data-baseweb="tag"] { background: var(--color-accent) !important; color: var(--color-accent-ink) !important; }
[data-baseweb="tag"] * { color: var(--color-accent-ink) !important; }
[data-testid="stSlider"] [role="slider"] { background: var(--color-accent); }
[data-testid="stDataFrame"] { border: 1px solid var(--color-line); border-radius: var(--radius-control); }
[data-testid="stTabs"] [role="tab"] { color: var(--color-muted); }
[data-testid="stTabs"] [aria-selected="true"] { color: var(--color-accent); }
hr { border-color: var(--color-line); }
@media (max-width: 700px) {
  [data-testid="stMain"] .block-container { padding: 1rem 1rem 3rem; }
  .topline { flex-direction: column; gap: .5rem; }
  h1 { font-size: 2.25rem; }
}
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior: auto !important; transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; } }
</style>""",
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading and preparing the catalog…")
def cached_catalog(path: str, modified: float) -> pd.DataFrame:
    """Cache a catalog by path and file modification time."""
    del modified
    return load_catalog(path)


def plotly_theme(fig: go.Figure, height: int = 330) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif", "color": PALETTE["soft"], "size": 12},
        margin={"l": 8, "r": 8, "t": 20, "b": 12},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0, "title": None},
        hoverlabel={"bgcolor": PALETTE["panel_raised"], "font_color": PALETTE["ink"]},
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=PALETTE["line"], tickfont={"color": PALETTE["muted"]})
    fig.update_yaxes(showgrid=True, gridcolor=PALETTE["line"], zeroline=False, linecolor=PALETTE["line"], tickfont={"color": PALETTE["muted"]})
    return fig


def country_iso3(name: str) -> str | None:
    """Resolve source country names to ISO-3 codes for stable map rendering."""
    aliases = {"South Korea": "KOR", "North Korea": "PRK", "Russia": "RUS", "Iran": "IRN", "Syria": "SYR", "Taiwan": "TWN", "Hong Kong": "HKG", "Venezuela": "VEN", "Bolivia": "BOL"}
    if name in aliases:
        return aliases[name]
    try:
        return pycountry.countries.lookup(name).alpha_3
    except LookupError:
        return None


def metric(label: str, value: str, note: str) -> None:
    st.markdown(
        f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def section(title: str, description: str) -> None:
    st.markdown(f'<div class="section-title"><div><h2>{title}</h2><p>{description}</p></div></div>', unsafe_allow_html=True)


def show_empty() -> None:
    st.info("No titles match these filters. Clear one or more filters in the sidebar to continue exploring.")


data_path = get_data_path()
try:
    catalog = cached_catalog(str(data_path), data_path.stat().st_mtime)
except (OSError, DatasetError) as exc:
    st.error(f"The catalog could not be loaded. Check `STREAMSCOPE_DATA_PATH` and the CSV schema.\n\n{exc}")
    st.stop()

st.sidebar.markdown("## StreamScope")
st.sidebar.caption("Catalog intelligence")
st.sidebar.markdown("---")
st.sidebar.markdown("### Explore the catalog")

if st.sidebar.button("Reset filters", width="stretch"):
    for key in ("type_filter", "genre_filter", "country_filter", "year_filter", "maturity_filter"):
        st.session_state.pop(key, None)
    st.rerun()

type_options = sorted(catalog["type"].dropna().unique().tolist())
genre_options = sorted({genre for values in catalog["listed_in_list"] for genre in values})
country_options = sorted({country for values in catalog["country_list"] for country in values})
rating_options = sorted(value for value in catalog["rating"].unique() if value)
score_columns = [column for column in ("imdb_score", "tmdb_score", "numeric_rating", "score") if column in catalog and catalog[column].notna().any()]
score_column = score_columns[0] if score_columns else None
years = catalog["release_year"].dropna()
year_bounds = (int(years.min()), int(years.max())) if not years.empty else (1900, 2100)

selected_types = st.sidebar.multiselect("Content type", type_options, default=type_options, key="type_filter")
selected_genres = st.sidebar.multiselect("Genre", genre_options, key="genre_filter", placeholder="All genres")
selected_countries = st.sidebar.multiselect("Production country", country_options, key="country_filter", placeholder="All countries")
selected_years = st.sidebar.slider("Release year", min_value=year_bounds[0], max_value=year_bounds[1], value=year_bounds, key="year_filter")
selected_ratings: list[str] = []
if rating_options:
    selected_ratings = st.sidebar.multiselect("Content classification", rating_options, key="maturity_filter", placeholder="All classifications")
selected_score_range = None
if score_column:
    score_values = catalog[score_column].dropna()
    score_min, score_max = float(score_values.min()), float(score_values.max())
    step = max((score_max - score_min) / 100, 0.1)
    selected_score_range = st.sidebar.slider(
        f"{score_column.replace('_', ' ').title()} range",
        min_value=score_min,
        max_value=score_max,
        value=(score_min, score_max),
        step=step,
    )

st.sidebar.markdown("---")
st.sidebar.markdown("### Dataset")
st.sidebar.caption(f"{len(catalog):,} cleaned titles")
st.sidebar.caption("Netflix catalog snapshot · last updated in source: 2021")
st.sidebar.caption(f"Source file: `{Path(data_path).name}`")
st.sidebar.caption("No popularity or audience score fields are present.")

filtered = filter_catalog(
    catalog,
    content_types=selected_types,
    genres=selected_genres,
    countries=selected_countries,
    year_range=selected_years,
    content_ratings=selected_ratings,
    score_column=score_column,
    score_range=selected_score_range,
)

st.markdown(
    '<div class="topline"><div><h1>StreamScope</h1><p>Interactive intelligence for exploring global streaming content.</p></div><div class="brand-mark">NETFLIX CATALOG</div></div>',
    unsafe_allow_html=True,
)

if filtered.empty:
    show_empty()
else:
    total = len(filtered)
    movie_count = int(filtered["type"].eq("Movie").sum())
    show_count = int(filtered["type"].eq("TV Show").sum())
    classification_coverage = filtered["rating"].ne("").mean()
    quality_coverage = filtered[score_column].notna().mean() if score_column else classification_coverage
    common_genres = genre_counts(filtered)
    countries = country_counts(filtered)
    country_count = filtered["country_list"].map(set).explode().dropna().nunique()
    release_years = filtered["release_year"].dropna()
    year_range_note = f"{int(release_years.min())}–{int(release_years.max())}" if not release_years.empty else "No year data"

    cols = st.columns(5, gap="small")
    with cols[0]: metric("Titles in view", f"{total:,}", "Unique catalog records")
    with cols[1]: metric("Movies", f"{movie_count:,}", f"{movie_count / total:.0%} of selection")
    with cols[2]: metric("TV shows", f"{show_count:,}", f"{show_count / total:.0%} of selection")
    with cols[3]:
        metric("Score coverage" if score_column else "Classified", f"{quality_coverage:.0%}", "Numeric score coverage" if score_column else "Maturity label coverage")
    with cols[4]: metric("Countries", f"{country_count:,}", f"Release years {year_range_note}")

    st.markdown(" ")
    section("Data-Driven Insights", "Findings recalculate from the titles in your current selection.")
    insights = build_insights(filtered)
    insight_cols = st.columns(min(len(insights), 4))
    for index, insight in enumerate(insights):
        with insight_cols[index % len(insight_cols)]:
            st.markdown(f'<div class="insight">{insight}</div>', unsafe_allow_html=True)

    section("Content landscape", "Catalog mix, release history, and production footprint.")
    left, right = st.columns([0.9, 1.5], gap="large")
    with left:
        mix = type_counts(filtered)
        fig = px.pie(mix, values="titles", names="type", hole=0.7, color="type", color_discrete_map={"Movie": PALETTE["accent"], "TV Show": PALETTE["secondary"]})
        fig.update_traces(textinfo="percent", textposition="inside", marker={"line": {"color": PALETTE["paper"], "width": 3}})
        fig.add_annotation(text=f"{total:,}<br><span style='font-size:11px'>titles</span>", showarrow=False, font={"size": 20, "color": PALETTE["ink"]})
        fig.update_layout(showlegend=True)
        st.plotly_chart(plotly_theme(fig, 300), width="stretch", config={"displayModeBar": False})
    with right:
        year_data = titles_by_year(filtered)
        if not year_data.empty:
            fig = px.area(year_data, x="release_year", y="titles", markers=True, labels={"release_year": "Release year", "titles": "Titles"})
            fig.update_traces(line={"color": PALETTE["accent"], "width": 2.5}, marker={"size": 5, "color": PALETTE["accent"]}, fillcolor="rgba(196,243,107,0.10)", hovertemplate="%{x:.0f}<br>%{y:,} titles<extra></extra>")
            st.plotly_chart(plotly_theme(fig, 300), width="stretch", config={"displayModeBar": False})
        else:
            st.info("Release year is not available for these titles.")

    if filtered["date_added"].notna().any():
        added = (filtered.dropna(subset=["date_added"]).assign(added_year=lambda data: data["date_added"].dt.year)
                 .groupby("added_year").size().rename("titles").reset_index())
        st.markdown("**Catalog additions by year**")
        fig = px.bar(added, x="added_year", y="titles", labels={"added_year": "Year added", "titles": "Titles added"})
        fig.update_traces(marker_color=PALETTE["secondary"], hovertemplate="%{x}<br>%{y:,} titles added<extra></extra>")
        st.plotly_chart(plotly_theme(fig, 260), width="stretch", config={"displayModeBar": False})

    country_col, map_col = st.columns([0.85, 1.15], gap="large")
    with country_col:
        top_countries = countries.head(10).sort_values("titles")
        if not top_countries.empty:
            fig = px.bar(top_countries, x="titles", y="country", orientation="h", labels={"titles": "Titles", "country": "Production country"})
            fig.update_traces(marker_color=PALETTE["secondary"], hovertemplate="%{y}<br>%{x:,} title-country entries<extra></extra>")
            st.plotly_chart(plotly_theme(fig, 360), width="stretch", config={"displayModeBar": False})
        else:
            st.info("Production country is unavailable for these titles.")
    with map_col:
        mapped_countries = countries.assign(iso_alpha=countries["country"].map(country_iso3)).dropna(subset=["iso_alpha"])
        if not mapped_countries.empty:
            fig = px.choropleth(mapped_countries, locations="iso_alpha", locationmode="ISO-3", color="titles", hover_name="country", color_continuous_scale=[PALETTE["map_low"], PALETTE["accent"]], labels={"titles": "Title-country entries"})
            fig.update_geos(bgcolor="rgba(0,0,0,0)", showframe=False, showcoastlines=False, showland=True, landcolor=PALETTE["panel_raised"], showcountries=True, countrycolor=PALETTE["line"], projection_type="natural earth")
            fig.update_layout(coloraxis_colorbar={"title": "Titles", "tickfont": {"color": PALETTE["muted"]}, "outlinewidth": 0}, margin={"l": 0, "r": 0, "t": 0, "b": 0})
            st.plotly_chart(plotly_theme(fig, 360), width="stretch", config={"displayModeBar": False})
            st.caption("The map uses country names resolved to ISO-3; unmatched labels remain visible in the country ranking.")
        else:
            st.info("No country data is available for the current selection.")

    section("Genre intelligence", "Genres are split into individual categories before aggregation.")
    genre_left, genre_right = st.columns([1, 1.2], gap="large")
    with genre_left:
        top_genres = genre_counts(filtered).head(12).sort_values("titles")
        if not top_genres.empty:
            fig = px.bar(top_genres, x="titles", y="genre", orientation="h", labels={"titles": "Titles", "genre": "Genre"})
            fig.update_traces(marker_color=PALETTE["accent"], hovertemplate="%{y}<br>%{x:,} titles<extra></extra>")
            st.plotly_chart(plotly_theme(fig, 390), width="stretch", config={"displayModeBar": False})
        else:
            st.info("Genre is unavailable for these titles.")
    with genre_right:
        genre_type = genre_type_counts(filtered)
        if not genre_type.empty:
            top_names = genre_counts(filtered).head(8)["genre"].tolist()
            chart_data = genre_type[genre_type["genre"].isin(top_names)]
            fig = px.bar(chart_data, x="titles", y="genre", color="type", orientation="h", barmode="group", color_discrete_map={"Movie": PALETTE["accent"], "TV Show": PALETTE["secondary"]}, labels={"titles": "Titles", "genre": "Genre", "type": "Content type"})
            fig.update_layout(yaxis={"categoryorder": "array", "categoryarray": top_names[::-1]})
            fig.update_traces(hovertemplate="%{y}<br>%{fullData.name}: %{x:,} titles<extra></extra>")
            st.plotly_chart(plotly_theme(fig, 390), width="stretch", config={"displayModeBar": False})
        else:
            st.info("Genre comparison is unavailable for these titles.")

    trend_genres = genre_counts(filtered).head(5)["genre"].tolist()
    trend_data = filtered[["release_year", "listed_in_list"]].explode("listed_in_list").dropna(subset=["release_year"])
    trend_data = trend_data[trend_data["listed_in_list"].isin(trend_genres)].groupby(["release_year", "listed_in_list"]).size().rename("titles").reset_index()
    if not trend_data.empty:
        st.markdown("**Leading genre releases over time**")
        fig = px.line(trend_data, x="release_year", y="titles", color="listed_in_list", markers=True, labels={"release_year": "Release year", "titles": "Titles", "listed_in_list": "Genre"}, color_discrete_sequence=[PALETTE["accent"], PALETTE["secondary"], PALETTE["warm"], PALETTE["violet"], PALETTE["coral"]])
        fig.update_traces(line={"width": 2}, marker={"size": 4})
        st.plotly_chart(plotly_theme(fig, 330), width="stretch", config={"displayModeBar": False})

    quality_description = "Numerical scores are source-provided and shown with their available coverage." if score_columns else "This source records maturity classifications, not audience or critic scores."
    section("Ratings & quality", quality_description)
    available_filtered_scores = [column for column in score_columns if column in filtered and filtered[column].notna().any()]
    if available_filtered_scores:
        score_col = available_filtered_scores[0]
        score_data = filtered.dropna(subset=[score_col])
        if not score_data.empty:
            fig = px.histogram(score_data, x=score_col, color="type", barmode="overlay", opacity=.82, labels={score_col: "Score", "count": "Titles", "type": "Content type"})
            st.plotly_chart(plotly_theme(fig, 290), width="stretch", config={"displayModeBar": False})
            st.markdown("**Average score by genre**")
            by_genre = filtered[["type", score_col, "listed_in_list"]].explode("listed_in_list").dropna(subset=[score_col, "listed_in_list"])
            by_genre = by_genre.groupby("listed_in_list")[score_col].agg(average="mean", titles="count").query("titles >= 3").sort_values("average").tail(12).reset_index()
            if not by_genre.empty:
                fig = px.bar(by_genre, x="average", y="listed_in_list", orientation="h", hover_data={"titles": True}, labels={"average": "Average score", "listed_in_list": "Genre", "titles": "Scored titles"})
                fig.update_traces(marker_color=PALETTE["accent"], hovertemplate="%{y}<br>Average score: %{x:.2f}<br>Scored titles: %{customdata[0]:,}<extra></extra>")
                st.plotly_chart(plotly_theme(fig, 340), width="stretch", config={"displayModeBar": False})
        else:
            st.info(f"A `{score_col}` field exists, but it has no numeric values in the current selection.")
    else:
        maturity_left, maturity_right = st.columns(2, gap="large")
        with maturity_left:
            categories = rating_counts(filtered)
            if not categories.empty:
                fig = px.bar(categories.head(12).sort_values("titles"), x="titles", y="content_rating", orientation="h", labels={"titles": "Titles", "content_rating": "Maturity classification"})
                fig.update_traces(marker_color=PALETTE["warm"], hovertemplate="%{y}<br>%{x:,} titles<extra></extra>")
                st.plotly_chart(plotly_theme(fig, 350), width="stretch", config={"displayModeBar": False})
            else:
                st.info("Maturity classifications are unavailable for the current selection.")
        with maturity_right:
            classified = filtered[filtered["rating"].ne("")]
            if not classified.empty:
                grouped = classified.groupby(["rating", "type"]).size().rename("titles").reset_index()
                top_ratings = rating_counts(classified).head(10)["content_rating"].tolist()
                grouped = grouped[grouped["rating"].isin(top_ratings)]
                fig = px.bar(grouped, x="titles", y="rating", color="type", orientation="h", barmode="stack", color_discrete_map={"Movie": PALETTE["accent"], "TV Show": PALETTE["secondary"]}, labels={"titles": "Titles", "rating": "Maturity classification", "type": "Content type"})
                st.plotly_chart(plotly_theme(fig, 350), width="stretch", config={"displayModeBar": False})
            else:
                st.info("No classified titles are available for a type comparison.")
        st.markdown('<div class="data-note">Audience ratings, critic scores, and viewership popularity are not included in this dataset.</div>', unsafe_allow_html=True)

    section("Runtime & format", "Movie runtime and TV season counts use separate units.")
    duration = duration_summary(filtered)
    movie_durations = filtered[(filtered["type"] == "Movie") & (filtered["duration_unit"] == "min") & filtered["duration_value"].notna()]
    show_durations = filtered[(filtered["type"] == "TV Show") & (filtered["duration_unit"] == "season") & filtered["duration_value"].notna()]
    dleft, dright = st.columns(2, gap="large")
    with dleft:
        if not movie_durations.empty:
            fig = px.histogram(movie_durations, x="duration_value", nbins=24, labels={"duration_value": "Runtime (minutes)", "count": "Movies"})
            fig.update_traces(marker_color=PALETTE["secondary"], hovertemplate="%{x} minutes<br>%{y:,} movies<extra></extra>")
            fig.add_vline(x=movie_durations["duration_value"].median(), line_dash="dot", line_color=PALETTE["accent"], annotation_text=f"Median {movie_durations['duration_value'].median():.0f} min", annotation_font_color=PALETTE["accent"])
            st.plotly_chart(plotly_theme(fig, 300), width="stretch", config={"displayModeBar": False})
        else:
            st.info("Movie runtime is unavailable in this selection.")
    with dright:
        if not show_durations.empty:
            counts = show_durations["duration_value"].value_counts().sort_index().rename_axis("seasons").reset_index(name="shows")
            fig = px.bar(counts, x="seasons", y="shows", labels={"seasons": "Seasons", "shows": "TV shows"})
            fig.update_traces(marker_color=PALETTE["accent"], hovertemplate="%{x} seasons<br>%{y:,} shows<extra></extra>")
            st.plotly_chart(plotly_theme(fig, 300), width="stretch", config={"displayModeBar": False})
        else:
            st.info("TV season counts are unavailable in this selection.")

    section("Content discovery", "Search, sort, inspect, and export titles from the filtered catalog.")
    controls = st.columns([1.7, 1, 1], gap="small")
    with controls[0]:
        search = st.text_input("Search titles", placeholder="Try a title, director, cast member, or description")
    sort_options = ["Release year", "Title", "Duration", "Content type"] + (["Score"] if score_column else [])
    with controls[1]:
        sort_by = st.selectbox("Sort results", sort_options)
    with controls[2]:
        sort_order = st.selectbox("Order", ["Newest / highest", "Oldest / lowest"])
    results = filtered.copy()
    if search.strip():
        term = search.strip()
        fields = [column for column in ("title", "director", "cast", "description") if column in results]
        matches = pd.Series(False, index=results.index)
        for field in fields:
            matches |= results[field].str.contains(term, case=False, na=False, regex=False)
        results = results[matches]
    sort_column = {"Release year": "release_year", "Title": "title", "Duration": "duration_value", "Content type": "type", "Score": score_column}[sort_by]
    results = results.sort_values(sort_column, ascending=sort_order == "Oldest / lowest", na_position="last")
    display_columns = [column for column in ("title", "type", "release_year", "listed_in", "country", "rating", score_column, "duration") if column and column in results]
    st.caption(f"{len(results):,} matching titles")
    st.dataframe(results[display_columns].head(100), width="stretch", hide_index=True, height=400)
    if results.empty:
        st.info("No titles match this search. Try a broader search term.")
    else:
        title_options = results["title"].tolist()
        chosen = st.selectbox("Title details", title_options, key="detail_title")
        detail = results.loc[results["title"].eq(chosen)].iloc[0]
        with st.container(border=True):
            st.subheader(str(detail["title"]))
            st.caption(" · ".join(value for value in [detail["type"], str(detail["release_year"]) if pd.notna(detail["release_year"]) else "", detail["rating"]] if value))
            meta_cols = st.columns(3)
            detail_items = [("Genres", detail["listed_in"]), ("Production countries", detail["country"]), ("Duration", detail["duration"]), ("Director", detail["director"]), ("Cast", detail["cast"])]
            if score_column and pd.notna(detail[score_column]):
                detail_items.append((score_column.replace("_", " ").title(), f"{detail[score_column]:.2f}"))
            for idx, (label, value) in enumerate(detail_items):
                if value:
                    with meta_cols[idx % 3]:
                        st.markdown(f'<div class="detail-label">{label}</div><div class="detail-value">{value}</div>', unsafe_allow_html=True)
            if detail["description"]:
                st.write(detail["description"])
    export = filtered[display_columns].to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered catalog", data=export, file_name="streamscope_filtered_titles.csv", mime="text/csv")

    st.markdown("---")
    st.caption("Source: Netflix Movies and TV Shows dataset, archived on Zenodo from the Kaggle dataset by Shivam Bansal. Catalog snapshot published through 2021; source metadata is not a live platform feed.")
