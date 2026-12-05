"""Read REMES, Global Carbon Budget, EDGAR, and concentration sources."""

from pathlib import Path

import pandas as pd

from .types import Source


def load(data, iteration="reference"):
    data = Path(data)
    folder = data / "Exchange Data/Inflow/REMES/Converted"
    def remes(name):
        return pd.read_csv(folder / f"REMES-EU_{name}_{iteration}.csv", converters={"value": float})
    external = data / "Cleaned Data/External"
    co2 = pd.read_csv(external / "gcb_co2_AUT.csv", converters={"million_tonnes_CO2": float})
    edgar = pd.read_csv(external / "edgar_pm25_AUT.csv", float_precision="round_trip")
    concentration = pd.read_csv(external / "eea_pm25_concentration_AUT.csv", float_precision="round_trip")
    return Source(remes("total_output"), remes("output_emissions"), remes("consumption"),
                  remes("prices"), remes("output_pollutants_pm25"), co2, edgar, concentration)
