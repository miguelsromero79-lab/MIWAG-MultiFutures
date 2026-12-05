"""Coordinate shared, household, firm, and government economic preparation."""

import numpy as np

from ..firm.prepare import prepare as prepare_firm
from ..households.prepare import prepare as prepare_homes
from ..government.prepare import prepare as prepare_gov
from .productivity import prepare as prepare_series
from .types import Economy, EconParams


def prepare(data, demo, source, settings=None):
    """Prepare AUT inputs using already loaded data and demographics."""
    settings = EconParams() if settings is None else settings
    grid = demo.grid
    required = {"ctry", "year", "age", "hhtype", "edu", "pop", "productivity",
                "hr_profile", "emp_profile", "edu_exp", "health_exp", "gdp",
                "consumption_to_gdp", "debt_to_gdp"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Missing economic columns: {sorted(missing)}")
    frame = data.loc[(data.ctry == "AUT") & data.year.isin(grid.years)]
    if frame.empty:
        raise ValueError("No AUT economic data for the demographic grid")
    names = ("pop", "productivity", "hr_profile", "emp_profile", "edu_exp", "health_exp")
    profiles = {name: np.empty(grid.period) for name in names}
    groups = frame.groupby(["year", "hhtype", "edu"], sort=False)
    for y, year in enumerate(grid.years):
        for h, home in enumerate(grid.homes):
            for e, skill in enumerate(grid.skills):
                try:
                    group = groups.get_group((year, home, skill))
                except KeyError as error:
                    raise ValueError(f"Missing economic group: {year}, {home}, {skill}") from error
                if tuple(group.age) != grid.ages:
                    raise ValueError("Economic ages must match the demographic grid")
                for name, values in profiles.items():
                    values[:, y, h, e] = group[name].to_numpy(float)
    if not all(np.isfinite(x).all() for x in profiles.values()):
        raise ValueError("Economic profiles must be finite")
    pop, skill, hours, employed, edu, health = (profiles[name] for name in names)
    if not np.array_equal(pop, demo.pop):
        raise ValueError("Economic and demographic population must match")
    econ = prepare_series(data, frame, grid, pop, skill, hours, employed, source, settings)
    homes = prepare_homes(grid, pop, skill, hours, employed, econ.prod, econ.rate, econ.wage)
    labor = (homes.labor * pop).sum(axis=(0, 2, 3))
    firm = prepare_firm(econ.wage, labor, econ.rate, econ.prod, settings.share, settings.decay)
    gov = prepare_gov(grid, frame, edu, health, homes.avg_income)
    return Economy(econ, homes, firm, gov)
