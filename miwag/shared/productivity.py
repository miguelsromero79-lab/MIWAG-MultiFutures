"""Shared macro series from f_Data_Economics, including causal smoothing."""

import numpy as np
from .types import Econ


def prepare(data, frame, grid, pop, skill, hours, employed, source, settings):
    total_gdp, total_pop = [], []
    for country in data.ctry.unique():
        rows = data.loc[(data.ctry == country) & (data.year == 2020)]
        if rows.empty:
            raise ValueError(f"Missing 2020 normalization data for {country}")
        total_gdp.append(rows.gdp.iloc[0])
        total_pop.append(rows["pop"].sum())
    scale = np.sum(1e6 * np.asarray(total_gdp)) / np.sum(total_pop)
    years = tuple(year for year in grid.years if year <= 2070)
    count = len(years)
    population = np.zeros(count)
    labor = np.zeros(count)
    for y in range(count):
        for h in range(len(grid.homes)):
            for e in range(len(grid.skills)):
                weight = pop[:, y, h, e]
                labor[y] += np.sum(skill[:, y, h, e] * (hours[:, y, h, e] / 4368) *
                                   employed[:, y, h, e] * weight)
                population[y] += weight.sum()
    past = frame.loc[frame.year <= 2070]
    macro = next(iter(past.groupby(["age", "edu", "hhtype"], sort=False)))[1]
    if tuple(macro.year) != years:
        raise ValueError("Macroeconomic rows must match historical years")
    base = macro.loc[macro.year == 2015, "gdp"].item()
    adj = 1000 * source.gdp / base
    gdp = adj * (1e6 * macro.gdp.to_numpy(float) / 4368) / (scale / 4368)
    income = gdp / population
    capital = settings.share / (settings.rate + settings.decay) * np.ones(count)
    labor_pc = labor / population
    raw = np.exp(np.log(income) - settings.share / (1 - settings.share) *
                 np.log(capital) - np.log(labor_pc))
    prod = np.empty(len(grid.years))
    growth = np.full(len(grid.years), .015)
    for y, year in enumerate(grid.years):
        prod[y] = raw[y] if year < 2070 else prod[y - 1] * 1.015
    # Zero-initial-state five-tap FIR, not a centered moving average.
    growth[:-1] = np.convolve(np.diff(np.log(prod)), np.full(5, .2))[:len(prod) - 1]
    prod = prod[0] * np.exp(np.cumsum(growth))
    rate = np.full(len(prod), .0425)
    for y, year in enumerate(grid.years):
        rate[y] = (settings.share / capital[y] - settings.decay if year < 2070
                   else rate[2069 - grid.years[0] - 1])
    wage = (1 - settings.share) * (settings.share / (rate + settings.decay)) ** (
        settings.share / (1 - settings.share))
    return Econ(grid, settings, source.transport, years, gdp, population, income,
                capital, labor_pc, growth, prod, rate, wage, scale)
