"""Ports of 05_Model_CommonFunctions.jl; preserve Julia boundary conventions."""

import numpy as np

from .types import Grid


def _years(grid: Grid):
    """Map cohort + age to a year index, holding boundary values constant."""
    years = {year: i for i, year in enumerate(grid.years)}
    return np.array([
        [years[min(max(cohort + age, grid.years[0]), grid.years[-1])]
         for cohort in grid.cohorts]
        for age in grid.ages
    ])


def time_to_cohort(values, grid: Grid):
    """Expand a yearly series to age × cohort × household × education."""
    values = np.asarray(values, dtype=float)
    series = values[_years(grid)]
    years = np.asarray(grid.ages)[:,None] + np.asarray(grid.cohorts)[None,:]
    # Julia uses xt[end], even when a legacy caller supplies more than one value/year.
    series[years > grid.years[-1]] = values[-1]
    return np.broadcast_to(series[:,:,None,None], grid.cohort).copy()


def period_to_cohort(values, grid: Grid):
    """Convert age × year profiles, holding each age's boundary values."""
    values = np.asarray(values, dtype=float)
    ages = np.arange(len(grid.ages))[:, None]
    return values[ages, _years(grid), :, :].copy()


def cohort_to_period(values, grid: Grid, growth):
    """Convert profiles using Julia's initial-cohort productivity adjustment.

    For births before the first year, use the first complete cohort multiplied
    by growth[year index] / growth[age index], exactly as in fcoh2per.
    """
    values = np.asarray(values, dtype=float)
    growth = np.asarray(growth, dtype=float)
    cohorts = {cohort: i for i, cohort in enumerate(grid.cohorts)}
    first = cohorts[grid.years[0]]
    result = np.empty(grid.period)
    for a, age in enumerate(grid.ages):
        for y, year in enumerate(grid.years):
            cohort = year - age
            if cohort < grid.years[0]:
                result[a, y] = values[a, first] * growth[y] / growth[a]
            else:
                result[a, y] = values[a, cohorts[cohort]]
    return result


def time_to_period(values, grid: Grid):
    """Expand a yearly series over ages, households, and education."""
    values = np.asarray(values, dtype=float)
    return np.broadcast_to(values[None, :, None, None], grid.period).copy()


def cohort_to_time(values):
    """Join first-age values to later ages of the final cohort (fcoh2time)."""
    values = np.asarray(values)
    return np.concatenate((values[0, :].ravel(order="F"), values[1:, -1]))
