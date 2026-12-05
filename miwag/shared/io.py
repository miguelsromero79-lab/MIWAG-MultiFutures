"""Load local RDS data frames through base R, without a Python RDS reader."""

from pathlib import Path
import shutil
import subprocess
import tempfile
from uuid import uuid4

import numpy as np
import pandas as pd

from .types import Sources


def read_rds(path, rscript="Rscript"):
    """Preserve column order, atomic types, missing values, and numeric precision.

    Rscript must be installed. Unsupported R column classes fail explicitly.
    R row names are not model columns and are not imported.
    """
    path = Path(path).resolve(strict=True)
    executable = shutil.which(rscript)
    if executable is None:
        raise RuntimeError("Rscript is required to load RDS data")
    helper = Path(__file__).with_name("read_rds.R")
    token = f"MIWAG_NA_{uuid4().hex}"
    with tempfile.TemporaryDirectory(prefix="miwag-rds-") as folder:
        csv = Path(folder) / "data.csv"
        schema = Path(folder) / "schema.csv"
        result = subprocess.run(
            [executable, "--vanilla", str(helper), str(path), str(csv), str(schema), token],
            capture_output=True, text=True,
        )
        if result.returncode:
            raise RuntimeError(f"R failed to read {path.name}: {result.stderr.strip()}")
        meta = pd.read_csv(schema, dtype=str, keep_default_na=False)
        frame = pd.read_csv(csv, dtype=str, keep_default_na=False)
    if list(frame.columns) != meta.name.tolist():
        raise ValueError("RDS column names must be unique")
    for name, kind in meta.itertuples(index=False, name=None):
        values = frame[name]
        missing = values.eq(token)
        if kind == "double":
            frame[name] = values.map(lambda x: np.nan if x == token else float(x))
        elif kind == "integer":
            dtype = "Int32" if missing.any() else "int32"
            frame[name] = values.mask(missing, pd.NA).astype(dtype)
        elif kind == "logical":
            frame[name] = values.map({"TRUE": True, "FALSE": False}).astype("boolean")
        else:
            frame[name] = values.mask(missing, pd.NA).astype("string")
    return frame


def load_aut(data, rscript="Rscript"):
    """Load both Austria source tables; data is the project's data directory."""
    cleaned = Path(data) / "Cleaned Data"
    pop = read_rds(cleaned / "Cleaned Demographic data/POPMultiFutures_AUT.rds", rscript)
    model = read_rds(cleaned / "Unisex_model_data_AUT.rds", rscript)
    return Sources(pop, model)
