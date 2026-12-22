# StreamScope

[![License: MIT](https://img.shields.io/badge/License-MIT-238636)](LICENSE) ![Python](https://img.shields.io/badge/Python-245997) ![Pandas](https://img.shields.io/badge/Pandas-563d86) ![Plotly](https://img.shields.io/badge/Plotly-116466) ![Streamlit](https://img.shields.io/badge/Streamlit-454b55)

[Installation](#installation) · [Run locally](#run-locally) · [Dataset and attribution](#dataset-and-attribution) · [Tests](#tests)

Explore a historical Netflix catalog by country, genre, year and format. Filter the charts, inspect individual titles and export the matching rows. The included snapshot runs locally without a separate download.

## Problem statement

Streaming catalogs span many genres, markets, formats, and release periods. StreamScope turns catalog metadata into an explorable view so analysts and product teams can inspect the shape of a catalog, compare content segments, and find titles without confusing maturity labels with audience quality or engagement.

## Features

- Configurable CSV ingestion with schema checks, common header aliases, and cached loading.
- Safe cleaning for missing and malformed values, dates, numeric years, and movie or TV duration.
- Multi-value genre and country normalization before analysis.
- Intersecting filters for content type, genre, country, release year, and maturity classification.
- KPI summary and filtered, calculated insights.
- Interactive views for title type, release and add dates, countries, genres, maturity labels, movie runtime, and TV seasons.
- Searchable and sortable title explorer with title details and filtered CSV export.
- Explicit empty states and source limitations; no fabricated viewership, popularity, revenue, or numeric rating data.

## Tech stack

Python 3.11+, Pandas, NumPy, Plotly, Streamlit, and pytest.

## Architecture

```text
app.py                 Streamlit interface, controls, and Plotly views
src/config.py          Dataset path configuration
src/data_loader.py     CSV loading and schema validation
src/data_cleaning.py   Canonical fields, cleaning, and derived columns
src/analytics.py       Reusable filters and catalog aggregations
src/insights.py        Dynamic filtered-data findings
data/raw/              Bundled public catalog snapshot
tests/                 Cleaning and analytics tests
```

The application remains a single Streamlit process. Data preparation and aggregation logic live outside the UI module for reuse and testing.

## Dataset and attribution

The bundled dataset is the **Netflix Movies and TV Shows** catalog by Shivam Bansal on Kaggle, distributed as a static snapshot through 2021 and archived by [Zenodo record 13925131](https://zenodo.org/records/13925131). The source archive is 3.4 MB. See [`data/README.md`](data/README.md) for details.

The source provides catalog metadata (title, type, dates, release year, country, genre, maturity classification, duration, and descriptions). It does not provide audience scores, critic scores, revenue, watch hours, or popularity. Its date added and catalog coverage are historical and must not be read as current platform availability.

To use another CSV, set `STREAMSCOPE_DATA_PATH`. The loader requires `title` and `type`; common variants such as `name`, `category`, `genres`, `overview`, and `runtime` are normalized. Unsupported optional fields are omitted gracefully.

## Installation

Python 3.11 or later is recommended.

```bash
git clone https://github.com/OMDESHMUKH1045/StreamScope.git
cd StreamScope
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Run locally

```bash
streamlit run app.py
```

The bundled catalog is used by default. To load a different dataset:

```bash
STREAMSCOPE_DATA_PATH=/path/to/catalog.csv streamlit run app.py
```

Relative dataset paths resolve from the project root. The CSV is validated at startup and the app shows an actionable error if required columns are missing or the file cannot be read.

## Tests

Check the cleaning and analytics code from the repository root.

```bash
python -m pytest -q
```

## Example insights

Insights are computed from the current filtered catalog, for example:

- The selected catalog's most common genre and its title count.
- The release year with the largest number of selected titles.
- The most represented production country (counting title-country entries).
- The share of movies in the current selection.
- The proportion of selected titles with a maturity classification.

## Future improvements

- Add optional, separately attributed audience-score or popularity sources with entity matching and coverage reporting.
- Add deployment configuration and a data refresh workflow for updated catalog snapshots.
- Add more robust country-name resolution for regional naming variants.
- Add content-level external identifiers and drill-through links where source licensing permits.
- Add analysis of language, franchise, and creator metadata if a compatible source provides it.

## License

The original source code is licensed under the [MIT License](LICENSE). The bundled Netflix catalog remains subject to its [original dataset terms](data/README.md).
