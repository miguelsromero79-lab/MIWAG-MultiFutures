"""Read the external inputs used by AUT economic preparation."""

from pathlib import Path
import pandas as pd

from .types import EconSource


def _one(values, label):
    if len(values) != 1:
        raise ValueError(f"Expected one {label}, found {len(values)}")
    return values.iloc[0]


def load_aut(data, iteration="reference"):
    """Load AUT GDP and the fixed Reference workbook used by Julia."""
    data = Path(data)
    remes = data / "Exchange Data/Inflow/REMES"
    gdp = pd.read_csv(remes / f"Converted/REMES-EU_gdp_{iteration}.csv",
                      converters={"value": float})
    value = _one(gdp.loc[(gdp.country == "AT") & (gdp.sector == "GDP") &
                         (gdp.period == 2015), "value"], "AUT REMES GDP for 2015")
    macro = pd.read_csv(data / "Cleaned Data/Cleaned Economic data/integrated_data_1960_2070.csv")
    country = _one(macro.loc[(macro.iso3 == "AUT") & (macro.year == 2015),
                             "country_name"].drop_duplicates(), "AUT country name")
    book = pd.read_excel(remes / "Original/REMES_REF.xlsx", sheet_name="Sheet1")
    selected = book.loc[book.region == country]
    column = "2015" if "2015" in book.columns else 2015
    transport = _one(selected.loc[selected.variable == "Consumption|Households|pTRAN|Total",
                                   column], "transport consumption")
    total = _one(selected.loc[selected.variable == "GDP|PPP", column], "GDP PPP")
    return EconSource(float(value), float(transport / total))
