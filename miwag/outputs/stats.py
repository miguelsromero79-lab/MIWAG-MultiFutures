"""Source indicator transforms and discrete weighted distribution statistics."""

import numpy as np


def direct(values,grid):
    """Direct cohort lookup; intentionally differs from initial-cohort substitution."""
    cohorts = {cohort:i for i,cohort in enumerate(grid.cohorts)}
    index = np.array([[cohorts[year-age] for year in grid.years] for age in grid.ages])
    return values[np.arange(len(grid.ages))[:,None],index]


def ordered(values,pop):
    values,pop = values.ravel(order="F"),pop.ravel(order="F")
    order = np.argsort(values,kind="stable")
    values,pop = values[order],pop[order]
    return values,pop,np.cumsum(pop)/pop.sum()


def income_ratio(values,pop):
    values,pop,cumulative = ordered(values,pop)
    top,bottom = int((cumulative < .8).sum()),int((cumulative < .2).sum())
    return ((values[top:]*pop[top:]).sum()/pop[top:].sum()) / (
        (values[:bottom]*pop[:bottom]).sum()/pop[:bottom].sum())


def median(values,pop):
    values,_,cumulative = ordered(values,pop)
    position = int((cumulative < .5).sum())
    if position == 0:
        raise ValueError("Source median position is zero")
    # Julia selects count-below-median, not the crossing observation.
    return values[position-1]


def low_pay(values,pop):
    threshold = (2/3) * median(values,pop)
    values,pop,_ = ordered(values,pop)
    return pop[values < threshold].sum()/pop.sum()
