"""Pension accumulation and PAYG contributions from the Julia model."""

import numpy as np

from ..shared.grids import cohort_to_period, time_to_cohort, time_to_period
from .types import Pensions, Profiles


def prepare(demo, econ, homes, rule):
    grid = demo.grid
    bill = econ.prod * (homes.wage * demo.pop).sum(axis=(0, 2, 3))
    growth = np.empty(len(grid.years))
    growth[:-1] = np.diff(bill) / bill[:-1]
    growth[-1] = growth[-2]
    growth_c = time_to_cohort(growth, grid)
    benefits_c = np.zeros(grid.cohort)
    if rule.basic is not None:
        rate = 0.
        for a, age in enumerate(grid.ages):
            if age >= 55:
                benefits_c[a] = (rule.basic * homes.avg_income_c[a] *
                                 np.maximum(0., 1 - homes.employed_c[a] / homes.employed_c[54]))
    else:
        rate = (rule.employee + rule.employer) / (1 + rule.employer)
        accrual = rule.accrual / (1 + rule.employer)
        flow = accrual * homes.income_c
        flow = np.where(np.isnan(flow), 0., flow)
        rights = np.zeros(grid.cohort)
        base = homes.employed_c[54]  # Julia position 55, actual age 54
        for a in range(len(grid.ages) - 1):
            emp = homes.employed_c[a]
            rights[a + 1] = rights[a] * ((1 + growth_c[a]) * emp + (1 - emp)) + flow[a]
            ratio = np.zeros_like(base)
            np.divide(homes.employed_c[a + 1], base, out=ratio, where=base != 0)
            benefits_c[a + 1] = np.where(base == 0, 0., rights[a + 1] * np.maximum(0., 1 - ratio))
    benefits = cohort_to_period(benefits_c, grid, econ.prod)
    levy = (benefits * demo.pop).sum(axis=(0, 2, 3)) / (homes.income * demo.pop).sum(axis=(0, 2, 3))
    contrib = time_to_period(levy, grid) * homes.income
    # Julia calls fper2coh (the scalar-series helper) on a 4-D array here.
    # Preserve its column-major linear indexing rather than silently correcting it.
    contrib_c = time_to_cohort(contrib.ravel(order="F"), grid)
    return Pensions(rate, Profiles(benefits, benefits_c), Profiles(contrib, contrib_c),
                    Profiles(benefits - contrib, benefits_c - contrib_c))
