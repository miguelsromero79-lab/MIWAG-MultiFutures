"""Read household preference sources independently of preparation."""

from pathlib import Path

import pandas as pd

from .types import Source


def load(data):
    """data is the project data directory; leave source row ordering unchanged."""
    folder = Path(data) / "Cleaned Data/Cleaned Parameters"
    prefs = pd.read_csv(
        folder / "preference_parameters_01.csv", keep_default_na=False,
        converters={"value": lambda x: float(x) if x not in ("", "NA") else float("nan")},
    )
    columns = ("epsilon_w", "alpha_w", "epsilon_x", "alpha_x")
    travel = pd.read_csv(folder / "preference_parameters_transportation.csv",
                         converters={name: float for name in columns})
    return Source(prefs, travel)
