"""Compile country CSVs using the schemas and filenames of the Julia outputs.

These functions compile existing country results; they do not run the model.
Source and destination folders are explicit to protect Julia reference outputs.
"""

from pathlib import Path
import re

import pandas as pd


def _read(source, prefix, scenario):
    pattern = re.compile(rf"^{prefix}_[A-Z]{{3}}_\({re.escape(scenario)}\)\.csv$")
    files = sorted(p for p in Path(source).iterdir() if p.is_file() and pattern.fullmatch(p.name))
    if not files:
        raise FileNotFoundError(f"No country files for scenario: {scenario}")
    frames = [pd.read_csv(p, converters={"Value": float}) for p in files]
    if any(list(frame.columns) != list(frames[0].columns) for frame in frames):
        raise ValueError("Country files must have matching columns")
    return pd.concat(frames, ignore_index=True)


def _wide(frame, keys):
    """Preserve first-appearance row/year order as Julia unstack does."""
    years = frame.Year.drop_duplicates().tolist()
    rows = frame[keys].drop_duplicates()
    wide = frame.pivot(index=keys, columns="Year", values="Value")
    index = pd.MultiIndex.from_frame(rows) if len(keys) > 1 else pd.Index(rows[keys[0]])
    return wide.reindex(index=index, columns=years).reset_index()


def _write(frame, wide, dest, name, suffix=""):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    paths = dest / f"{name}{suffix}.csv", dest / f"{name}_wider{suffix}.csv"
    frame.to_csv(paths[0], index=False)
    wide.to_csv(paths[1], index=False)
    return paths


def remes(source, dest, iteration="reference", scenario="Reference", emissions=True):
    """Port fMIWAG2REMES_output_compilation; return long and wide paths."""
    frame = _read(source, "MIWAG_output", scenario)
    wide = _wide(frame, ["Model", "Scenario", "Region", "Variable", "Unit"])
    suffix = "_Emissions" if emissions else ""
    return _write(frame, wide, dest, f"MIWAG_to_REMES_{iteration}_{scenario}", suffix)


def beyond(source, dest, iteration="reference", scenario="Reference"):
    """Port fMIWAG2BeyondGDP_output_compilation; return long and wide paths."""
    frame = _read(source, "MIWAG_indicator", scenario)
    keys = [key for key in frame.columns if key not in ("Year", "Value")]
    return _write(frame, _wide(frame, keys), dest, f"MIWAG_to_BeyondGDP_{iteration}_{scenario}")
