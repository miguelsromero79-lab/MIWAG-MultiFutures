"""Historical carbon scaling and age/cohort indices used by REMES inputs."""

import numpy as np

from .types import Totals


def prepare(source, grid, baskets, country):
    frame = source.co2.loc[source.co2.iso3 == country]
    if frame.year.duplicated().any():
        raise ValueError(f"Duplicate historical carbon years for {country}")
    historical = dict(zip(frame.year,frame.million_tonnes_CO2))
    total = sum(basket.carbon.sum(axis=1) for basket in baskets)
    base = grid.years.index(2010)
    if historical.get(2010,0) == 0:
        raise ValueError("Missing or zero historical CO2 baseline")
    scaled = {year: value / historical[2010] * total[base] for year,value in historical.items()}
    annual = np.array([scaled[year] if year < 2010 else total[i] for i,year in enumerate(grid.years)])
    years = np.asarray(grid.ages)[:,None] + np.asarray(grid.cohorts)[None,:]
    index = {year:i for i,year in enumerate(grid.years)}
    positions = np.array([[index[min(max(int(year),2010),grid.years[-1])] for year in row] for row in years])
    cohort = np.array([[scaled[int(year)] if year < 2010 else total[positions[a,c]]
                        for c,year in enumerate(row)] for a,row in enumerate(years)])
    scale = np.where(years < 2010,cohort / scaled[2010],1.)
    return Totals(annual,cohort), positions, scale
