from __future__ import annotations

import re
import shutil
import uuid

from datetime import datetime
from pathlib import Path
from typing import Literal, cast

import matplotlib
matplotlib.use("add") # backend non-interaktif named Agg (Anti-Grain Geometry) 

import matplotlib.pyplot as plt
import pandas as pd
from pandas.api.types import is_bool_dtype, is_numeric_dtype

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
CHART_DIR = PROJECT_ROOT / "outputs" / "chart"
PENDING_CHART_DIR = PROJECT_ROOT / "outputs" / ".pending_chart"

ChartType = Literal["line", "bar", "histogram", "box", "scatter", "heatmap"]
_CHART_TYPES = {"line", "bar", "histogram", "box", "scatter", "heatmap"}
_AGGREGATIONS = {"none", "mean", "sum", "median", "count"}

class ChartValidationError(ValueError):
    """Raised when a chart request is incompatible with the selected columns."""

def save_dataset_upload(filename: str, content: bytes) -> Path:
    if Path(filename).suffix.lower() != ".csv":
        raise ValueError("Dataset must be a .csv file.")
    if not content:
        raise ValueError("The upload csv is empty.")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    safe_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(filename).stem).strip("._")
    if not safe_stem:
        safe_stem = "dataset"

    destination = DATA_DIR / f"{safe_stem}_{uuid.uuid4().hex[:8]}.csv"
    destination.write_bytes(content)
    return destination

def list_data_files() -> list[Path]:
    if not DATA_DIR.is_dir():
        return []
    return sorted(
        (path for path in DATA_DIR.iterdir()
        if path.is_file() and path.suffix.lower() == ".csv"), key=lambda path: path.name.casefold(),
    )

def load_dataset(file_path: str | Path) -> pd.Dataframe:
    path = Path(file_path).expanduser().resolve()
    data_root = DATA_DIR.resolve()
    if path != data_root and data_root not in path.parents:
        raise ValueError("Dataset paths must point to a CSV inside the data/directory.")
    if path.suffix.lower() != ".csv":
        raise ValueError("Only .csv datasets are supported.")
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path.name}")
    
    frame = pd.read_csv(path)
    if frame.empty:
        raise ValueError("The selected CSV has no data rows.")
    if frame.columns.empty:
        raise ValueError("The selected CSV has no columns.")
    return frame

