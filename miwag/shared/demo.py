"""Prepare demographic inputs from the R-loaded model table."""

import numpy as np

from .grids import cohort_to_period, period_to_cohort
from .mortality import fit
from .types import Demo, Grid


def prepare(data, country="AUT", first=1960, start=(76.5, 79., 76.5)):
    """Port f_Data_Demographics; first is excluded, as in Julia.

    start is the AUT modal-age calibration (not the Julia function's default).
    Source rows are not mutated. Each year/household/skill group must already
    follow the common age order used by the Julia assignment.
    """
    required = {"ctry", "year", "age", "edu", "hhtype", "pop", "lx",
                "childrensize", "fertility"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Missing demographic columns: {sorted(missing)}")
    frame = data.loc[(data.ctry == country) & (data.year > first)].copy()
    if frame.empty:
        raise ValueError(f"No demographic data for {country} after {first}")
    frame["cohort"] = (frame.year - frame.age).astype(int)
    if set(frame.edu.unique()) != {"low", "high"}:
        raise ValueError("Demographic data must contain low and high education")
    # Julia fills the education axis explicitly as low, high, regardless of row order.
    grid = Grid(tuple(frame.year.unique()), tuple(frame.age.unique().astype(int)),
                tuple(sorted(frame.cohort.unique())), tuple(frame.hhtype.unique()),
                ("low", "high"))
    if grid.ages != tuple(range(101)) or len(grid.cohorts) < 101:
        raise ValueError("Julia mortality preparation requires ages 0–100 and at least 101 cohorts")
    if grid.years != tuple(range(grid.years[0], grid.years[-1] + 1)):
        raise ValueError("Demographic years must be consecutive and ordered")
    start = np.array(start, dtype=float, copy=True)
    if start.shape != (len(grid.homes),):
        raise ValueError("Initial modal ages must match household types")
    pop, lived, children, fertility = [np.empty(grid.period) for _ in range(4)]
    groups = frame.groupby(["year", "hhtype", "edu"], sort=False)
    for y, year in enumerate(grid.years):
        for h, home in enumerate(grid.homes):
            for e, skill in enumerate(grid.skills):
                try:
                    group = groups.get_group((year, home, skill))
                except KeyError as error:
                    raise ValueError(f"Missing demographic group: {year}, {home}, {skill}") from error
                if tuple(group.age) != grid.ages:
                    raise ValueError(f"Incomplete or unordered ages: {year}, {home}, {skill}")
                for target, name in [(pop, "pop"), (lived, "lx"),
                                     (children, "childrensize"), (fertility, "fertility")]:
                    target[:, y, h, e] = group[name].to_numpy(dtype=float)
    survival = np.empty(grid.period)
    survival[:-1] = np.minimum(1 - 1e-8, lived[1:] / lived[:-1])
    survival[-1] = survival[-2]
    if not np.isfinite(survival).all() or np.any(survival <= 0):
        raise ValueError("Survival must be finite and positive for mortality fitting")
    adults = np.sqrt(1 + children)
    survival_c = period_to_cohort(survival, grid)
    adults_c = period_to_cohort(adults, grid)
    fertility_c = period_to_cohort(fertility, grid)
    births_c = np.cumsum(fertility_c, axis=0)
    inherit_c = np.ones_like(births_c)
    np.divide(1 - np.exp(-births_c), births_c, out=inherit_c, where=births_c != 0)
    life_c = np.cumprod(survival_c, axis=0)
    births = cohort_to_period(births_c, grid, np.ones(len(grid.years)))
    inherit = cohort_to_period(inherit_c, grid, np.ones(len(grid.years)))
    mode, beta, makeham = fit(survival_c)
    return Demo(grid, pop, lived, survival, fertility, children, births, inherit,
                adults, survival_c, adults_c, life_c, fertility_c, births_c,
                inherit_c, mode, beta, makeham, start)
