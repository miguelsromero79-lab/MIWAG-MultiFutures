"""Load the OECD wage-tax source, without fitting tax policy."""

from pathlib import Path

import pandas as pd


def load(data):
    columns = ["REF_AREA", "INCOME_PRINCIPAL", "TIME_PERIOD", "OBS_VALUE"]
    return pd.read_csv(Path(data) / "Cleaned Data/External/oecd_tax_wages_AUT.csv",
                       usecols=columns, dtype=str, keep_default_na=False)
