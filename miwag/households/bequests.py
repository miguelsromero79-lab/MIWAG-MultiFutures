"""Household-only bequest allocation from 09_Model_Bequest.jl."""

import numpy as np

from ..shared.grids import cohort_to_period, period_to_cohort
from .types import Bequests, Flow


def _lifetime(demo,wealth,given,received):
    grid = demo.grid
    cohorts = {year:i for i,year in enumerate(grid.cohorts)}
    years = {year:i for i,year in enumerate(grid.years)}
    ages = {age:i for i,age in enumerate(grid.ages)}
    births = demo.fertility * demo.pop
    for y,year in enumerate(grid.years):
        for a,age in enumerate(grid.ages):
            cohort = year - age
            c = cohorts.get(cohort)
            birth = 0 if cohort < grid.years[0] else years.get(cohort)
            if c is None or birth is None:
                continue
            count = births[:,birth].sum()
            if count == 0:
                continue
            weights = births[:,birth] / count
            parents,singles = 0.,0.
            for mother_birth in range(15,51):
                mother_age = mother_birth + age
                if mother_age > grid.ages[-1]:
                    continue
                b,m,k = ages.get(mother_birth),ages.get(mother_age),cohorts.get(cohort-mother_birth)
                if b is None or m is None or k is None:
                    continue
                death = ((1-demo.survival_c[m,k]) *
                         (demo.life_c[m,k] / demo.life_c[b,k]))
                given[m,k] = death * wealth[m,k]
                parents += (weights[b] * given[m,k] * demo.inherit_c[m,k]).sum()
                singles += (weights[b].sum(axis=0) * given[m,k,0]).sum()
            # The active source assigns every household/skill, despite its comment.
            received[a,c] = (parents + singles) / demo.pop[a,y].sum()


def _entry(params,demo,wealth,given,received):
    grid = demo.grid
    cohorts = {year:i for i,year in enumerate(grid.cohorts)}
    recipient = int(params.decision[1]) - 1
    for y,year in enumerate(grid.years):
        total = 0.
        for a,age in enumerate(grid.ages):
            c = cohorts.get(year-age)
            if c is None:
                continue
            given[a,c] = (1-demo.survival_c[a,c]) * wealth[a,c]
            total += (demo.pop[a,y] * (1-demo.survival[a,y]) * wealth[a,c]).sum()
        count = demo.pop[recipient,y,:,1].sum()
        c = cohorts.get(year-grid.ages[recipient])
        if c is not None and count > 0:
            received[recipient,c,:,1] = total / count


def prepare(params,demo,prod,wealth,option="default"):
    """Other strings select high-education decision-entry allocation, as in Julia.

    Only household data and shared productivity are needed. Inputs are not
    mutated. The source's undefined zero-flow normalization is retained.
    """
    if wealth.shape != demo.grid.cohort:
        raise ValueError("Bequest wealth must match the demographic cohort grid")
    given,received = np.zeros_like(wealth),np.zeros_like(wealth)
    with np.errstate(divide="ignore",invalid="ignore"):
        if option == "default":
            _lifetime(demo,wealth,given,received)
        else:
            _entry(params,demo,wealth,given,received)
        given_t = cohort_to_period(given,demo.grid,prod)
        received_t = cohort_to_period(received,demo.grid,prod)
        # Source aggregates only household positions 2:3 on the giving side.
        total_given = (given_t * demo.pop)[:,:,1:3,:].sum(axis=(0,2,3))
        total_received = (received_t * demo.pop).sum(axis=(0,2,3))
        received_t = received_t * (total_given / total_received)[None,:,None,None]
    final = (received_t * demo.pop).sum(axis=(0,2,3))
    return Bequests(Flow(given_t,given,total_given),
                    Flow(received_t,period_to_cohort(received_t,demo.grid),final))
