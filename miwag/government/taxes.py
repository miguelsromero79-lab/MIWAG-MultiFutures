"""OECD tax-curve preparation and government tax calculations."""

import warnings

import numpy as np
import pandas as pd

from ..shared.grids import cohort_to_period, period_to_cohort, time_to_period
from .types import LaborTax, Profiles, Revenue


def average(income, ceiling, slope, minimum=.33):
    """Julia average tax rate, including its taxable-income threshold."""
    income = np.asarray(income, dtype=float)
    result = np.zeros_like(income)
    above = income > minimum
    y = income[above]
    result[above] = ceiling * ((y - minimum) / y) * (
        1 - (np.exp(-slope * minimum) - np.exp(-slope * y)) / (slope * (y - minimum)))
    return result


def _fit(source, country, contribution):
    frame = source.rename(columns={"REF_AREA": "country", "INCOME_PRINCIPAL": "income",
                                   "TIME_PERIOD": "year", "OBS_VALUE": "value"}).copy()
    frame["value"] = pd.to_numeric(frame.value, errors="coerce")
    frame = frame.loc[frame.value.notna()].copy()
    frame["income"] = frame.income.map({"AW67": .67, "AW100": 1., "AW167": 1.67})
    frame["value"] = 100 * (frame.value / 100 - contribution) / (1 - contribution)
    frame = frame.sort_values(["country", "year", "income"], kind="stable")
    rows = frame.loc[frame.country == country]
    if rows.empty:
        warnings.warn(f"No OECD wages for {country}; using AUT", stacklevel=2)
        rows = frame.loc[frame.country == "AUT"]
    if rows.empty:
        raise ValueError("No OECD wage-tax observations available")
    candidates = np.linspace(.01, 15., 10_000)
    rates = {level: average(np.full_like(candidates, level), 1., candidates) for level in (.67, 1., 1.67)}
    estimates = []
    years = sorted(rows.year.unique())
    for year in years[:-1]:  # Julia excludes the final year when fitting slope.
        sample = rows.loc[rows.year == year]
        values = []
        for level in (.67, 1., 1.67):
            selected = sample.loc[sample.income == level, "value"]
            if len(selected) != 1:
                raise ValueError(f"Expected one OECD observation for {year}, income {level}")
            values.append(selected.iloc[0])
        for level, value in zip((1., 1.67), values[1:]):
            count = np.count_nonzero(rates[.67] / rates[level] < values[0] / value)
            estimates.append(candidates[max(0, min(count, 10_000) - 1)])
    if not estimates:
        raise ValueError("OECD tax fitting needs at least two observation years")
    slope = min(.5, np.mean(estimates))
    ceiling = (rows.loc[rows.income == 1., "value"].mean() / 100) / average(1., 1., slope)
    return float(slope), float(ceiling)


def prepare(source, demo, homes, pensions, country="AUT"):
    slope, ceiling = _fit(source, country, pensions.rate)
    base = (homes.income + pensions.net.period) / time_to_period(homes.avg_income, demo.grid)
    rate = average(base, ceiling, slope)
    paid = np.maximum(rate, 0.) * np.maximum(0., homes.income + pensions.net.period)
    cohort = period_to_cohort(paid, demo.grid)
    return LaborTax(Profiles(paid, cohort), (paid * demo.pop).sum(axis=(0, 2, 3)), rate, slope, ceiling)


def capital(wealth, demo, econ, homes, rates):
    clean = np.where(np.isnan(wealth), 0., wealth)
    period = cohort_to_period(rates.capital * homes.rate_c * clean, demo.grid, econ.prod)
    return Revenue(period, (period * demo.pop).sum(axis=(0, 2, 3)))


def consumption(base, rates):
    return rates.vat / (1 + rates.vat) * base


def accidental(wealth, demo, econ):
    clean = np.where(np.isnan(wealth), 0., wealth)
    cohort = np.zeros_like(clean)
    cohort[:-1] = -np.diff(demo.life_c, axis=0) * clean[:-1]
    period = cohort_to_period(cohort, demo.grid, econ.prod)
    return (period * demo.pop).sum(axis=(0, 2, 3))
