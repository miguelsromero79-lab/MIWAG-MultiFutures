"""Government spending, tax revenue, debt, and lump-sum budget closure."""

import numpy as np

from ..shared.grids import period_to_cohort
from .spending import prepare as public_spending
from .taxes import capital, consumption
from .types import Budget, Profiles, Result


def solve(params,decision,demo,econ,homes,inputs,rates,labor_tax,micro,households,firm):
    grid = demo.grid
    public = public_spending(params,demo,inputs,micro)
    edu = (public.edu.period * demo.pop).sum(axis=(0,2,3))
    health = (public.health.period * demo.pop).sum(axis=(0,2,3))
    output = firm.output
    base = grid.years.index(2015)
    baseline = ((households.consumption[base] * rates.vat / (1 + rates.vat) + output[base]) *
                inputs.spend[base] - (edu[base] + health[base]))
    other = np.where(np.asarray(grid.years) >= 2000, output / output[base] * baseline, 0.)
    spending = edu + health + other
    labor = labor_tax.total
    cap = capital(micro.wealth,demo,econ,homes,rates).total
    vat = consumption(households.consumption,rates)
    taxes = labor + cap + vat
    debt = np.zeros(len(grid.years))
    lump = np.zeros_like(debt)
    debt[0] = inputs.debt[0] * output[0]
    for y,year in enumerate(grid.years):
        if y == len(grid.years) - 1:
            lump[y] = lump[y - 1]
            break
        if year <= 2020:
            debt[y + 1] = inputs.debt[y + 1] * output[y + 1]
        else:
            debt[y + 1] = (params.debt + (1 - params.adjust) *
                           (debt[y] / output[y] - params.debt) +
                           params.deficit * (spending[y] - taxes[y]) / output[y]) * output[y + 1]
        lump[y] = (1 + econ.rate[y]) * debt[y] + spending[y] - taxes[y] - debt[y + 1]
    transfers = np.zeros(grid.period)
    for y in range(len(grid.years)):
        recipients = sum(demo.pop[start-1:,y,:,e].sum() for e,start in enumerate(decision))
        for e,start in enumerate(decision):
            transfers[start-1:,y,:,e] = -lump[y] / recipients
    return Result(Budget(edu,health,other,spending,labor,cap,vat,taxes,lump,debt),public,
                  Profiles(transfers,period_to_cohort(transfers,grid)))
