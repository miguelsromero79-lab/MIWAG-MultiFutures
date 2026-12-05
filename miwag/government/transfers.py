"""Means-tested support, its financing, and disposable household income."""

import numpy as np

from ..shared.grids import cohort_to_period, period_to_cohort, time_to_cohort, time_to_period
from .types import Income, Profiles, Support


def _bill(demo, econ, homes):
    return econ.wage * (homes.labor * demo.pop).sum(axis=(0, 2, 3))


def minimum(floor, income):
    return np.maximum(0., floor - income)


def means_tested(params, demo, econ, homes, pensions, rates, taxes, wealth):
    grid = demo.grid
    capital = cohort_to_period(homes.rate_c * (1 - rates.capital) * wealth, grid, econ.prod)
    income = homes.income - taxes.paid.period + pensions.net.period + capital
    floor = (1 + rates.vat) * homes.prod * econ.params.minimum
    for e, start in enumerate(params.decision):
        floor[:start - 1, :, :, e] = 0.
    support = minimum(floor, income)
    charge = (support * demo.pop).sum(axis=(0, 2, 3)) / _bill(demo, econ, homes)
    tax = time_to_period(charge, grid) * homes.income
    return Support(Profiles(support, period_to_cohort(support, grid)),
                   Profiles(tax, period_to_cohort(tax, grid)))


def income(params, demo, econ, homes, pensions, rates, taxes, bequest, lump, wealth, bailout):
    grid = demo.grid
    support = means_tested(params, demo, econ, homes, pensions, rates, taxes, wealth)
    def profiles(values):
        return Profiles(cohort_to_period(values, grid, econ.prod), values)
    bequest, lump, bailout = profiles(bequest), profiles(lump), profiles(bailout)
    charge = (bailout.period * demo.pop).sum(axis=(0, 2, 3)) / _bill(demo, econ, homes)
    bailout_tax = profiles(time_to_cohort(charge, grid) * homes.income_c)
    period = (homes.income - taxes.paid.period - bailout_tax.period +
              pensions.benefits.period - pensions.contrib.period +
              support.transfer.period - support.tax.period + bequest.period + lump.period)
    cohort = (homes.income_c - taxes.paid.cohort - bailout_tax.cohort +
              pensions.benefits.cohort - pensions.contrib.cohort +
              support.transfer.cohort - support.tax.cohort + bequest.cohort + lump.cohort)
    return Income(Profiles(period, cohort), Profiles(homes.income, homes.income_c),
                  pensions.benefits, pensions.contrib, taxes.paid, support.transfer,
                  support.tax, bequest, lump, bailout, bailout_tax)
