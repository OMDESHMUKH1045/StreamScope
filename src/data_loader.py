"""CSV loading and schema validation for StreamScope."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.data_cleaning import clean_catalog, normalize_columns

REQUIRED_COLUMNS = {"title", "type"}


class DatasetError(ValueError):
    """Raised when a catalog cannot be loaded into the expected shape."""


def load_catalog(path: str | Path) -> pd.DataFrame:
    """Load, validate, and clean a CSV catalog from a configurable path."""
    source = Path(path).expanduser()
    if not source.exists() or not source.is_file():
        raise DatasetError(f"Dataset not found: {source}")
    try:
        raw = pd.read_csv(source, encoding="utf-8-sig", low_memory=False)
    except (OSError, UnicodeError, pd.errors.ParserError) as exc:
        raise DatasetError(f"Could not read dataset: {exc}") from exc

    normalized = normalize_columns(raw)
    missing = REQUIRED_COLUMNS - set(normalized.columns)
    if missing:
        raise DatasetError("Missing required columns: " + ", ".join(sorted(missing)))
    return clean_catalog(normalized)
