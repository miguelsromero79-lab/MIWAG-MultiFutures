"""Transport calibration and household/government feedback."""

from dataclasses import replace

import numpy as np

from ..shared.grids import cohort_to_period
from ..households.bequests import prepare as bequests
from ..government.transfers import income


def transport(params,demo,micro,firm,target):
    grid = demo.grid
    y = grid.years.index(2015)
    growth = np.ones(len(grid.years))
    work = cohort_to_period(micro.work,grid,growth)[:,y]
    other = cohort_to_period(micro.other,grid,growth)[:,y]
    pop = demo.pop[:,y]
    base = (pop * (work + other)).sum()
    bw = np.divide(pop * params.travel.eps_work,work,out=np.zeros_like(work),where=work > 0).sum()
    bx = np.divide(pop * params.travel.eps_other,other,out=np.zeros_like(other),where=other > 0).sum()
    result = float(target / ((base + bw + bx) / firm.output[y]))
    if not np.isfinite(result) or result <= 0:
        raise FloatingPointError("Invalid transport adjustment")
    return result


def feedback(setup,previous):
    econ,homes = setup.economy.econ,setup.economy.homes
    inheritance = bequests(setup.params,setup.demo,econ.prod,previous.micro.wealth,"other")
    disposable = income(setup.params,setup.demo,econ,homes,setup.pensions,setup.rates,
                         setup.taxes,inheritance.received.cohort,previous.government.lump.cohort,
                         previous.micro.wealth,previous.micro.bailout)
    conditions = replace(setup.conditions,public=previous.government.public.health.cohort,
                         income=disposable.disposable.cohort,adjust=previous.adjust)
    return conditions,disposable,inheritance
