"""Prepare government economic inputs from loaded profiles and ratios."""

import numpy as np

from ..shared.grids import period_to_cohort
from .types import Inputs


def _ratio(values, years):
    positive = np.flatnonzero(values > 0)
    if not len(positive):
        raise ValueError("Public ratios need at least one positive observation")
    result = values.copy() / 100
    result[np.asarray(years) < years[positive[0]]] = values[positive[0]] / 100
    result[np.asarray(years) > 2020] = values[years.index(2020)] / 100
    return result


def prepare(grid, frame, edu, health, avg):
    health = health.copy()
    # Julia positions 81:end receive position 80 (actual age 79).
    health[80:] = health[79:80]
    edu = avg[None, :, None, None] * edu
    health = avg[None, :, None, None] * health
    public = frame.loc[(frame.edu == "high") & (frame.hhtype == 1) & (frame.age == 0)]
    if tuple(public.year) != grid.years:
        raise ValueError("Public ratio rows must match model years")
    spend = _ratio(public.consumption_to_gdp.to_numpy(float), grid.years)
    debt = _ratio(public.debt_to_gdp.to_numpy(float), grid.years)
    return Inputs(edu, health, period_to_cohort(edu, grid),
                  period_to_cohort(health, grid), spend, debt)
