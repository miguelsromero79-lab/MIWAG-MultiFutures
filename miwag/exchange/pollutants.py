"""EDGAR historical PM2.5 rescaling and BoD concentration calibration."""

import numpy as np

from ..shared.grids import time_to_cohort
from .types import Totals


def prepare(source, grid, baskets, country):
    total = sum(basket.pm25.sum(axis=1) for basket in baskets)
    base = grid.years.index(2010)
    rows = source.edgar.loc[source.edgar.Country_code_A3 == country]
    if len(rows) != 1:
        raise ValueError(f"Expected one EDGAR row for {country}")
    years = tuple(range(1970,2011))
    values = rows[[f"Y_{year}" for year in years]].to_numpy(float)[0] / 1000
    if values[-1] == 0:
        raise ValueError("Zero EDGAR PM25 baseline")
    values *= total[base] / values[-1]
    rows = source.concentrations.loc[(source.concentrations.country_code == country) &
                                      (source.concentrations.year == 2010)]
    if len(rows) != 1:
        raise ValueError(f"Expected one concentration baseline for {country}")
    concentration = float(rows.PM25_2010_ug_m3.iloc[0])
    if not np.isfinite(concentration) or concentration < 0 or total[base] == 0:
        raise ValueError("Invalid PM25 concentration or zero REMES baseline")
    scale = concentration / total[base]
    values *= scale
    total *= scale
    historical = dict(zip(years,values))
    annual = np.array([historical[max(year,1970)] if year < 2010 else total[i]
                       for i,year in enumerate(grid.years)])
    return {"PM25": Totals(annual,time_to_cohort(annual,grid))}
