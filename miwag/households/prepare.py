"""Prepare household economic profiles without reading files."""

from ..shared.grids import period_to_cohort, time_to_cohort, time_to_period
from .types import Inputs


def prepare(grid, pop, skill, hours, employed, prod, rate, wage):
    hours = hours / 4368
    worked = hours * employed
    pay = wage[None, :, None, None] * skill * hours
    wage_profile = pay * employed
    labor = prod[None, :, None, None] * skill * hours * employed
    income = wage[None, :, None, None] * labor
    prod_profile = time_to_period(prod, grid)
    avg = (prod_profile * wage_profile * pop).sum(axis=(0, 2, 3)) / (
        employed * pop).sum(axis=(0, 2, 3))
    return Inputs(
        income, wage_profile, pay, worked, employed.copy(), labor, avg,
        time_to_period(rate, grid), prod_profile,
        period_to_cohort(income, grid), period_to_cohort(prod_profile * pay, grid),
        period_to_cohort(worked, grid), period_to_cohort(employed, grid),
        time_to_cohort(avg, grid), time_to_cohort(rate, grid), time_to_cohort(prod, grid),
    )
