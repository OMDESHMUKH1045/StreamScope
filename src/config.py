"""Application configuration and dataset discovery."""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "netflix_titles.csv"


def get_data_path() -> Path:
    """Return the configured catalog path or the bundled Netflix snapshot."""
    configured = os.getenv("STREAMSCOPE_DATA_PATH")
    if not configured:
        return DEFAULT_DATA_PATH
    path = Path(configured).expanduser()
    return path if path.is_absolute() else (PROJECT_ROOT / path).resolve()
