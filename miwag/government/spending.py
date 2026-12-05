"""Public health and education profiles from fpublic_spending."""

import numpy as np

from ..shared.grids import cohort_to_period, time_to_cohort
from .types import Profiles, Public


def prepare(params,demo,inputs,micro):
    grid = demo.grid
    growth = np.ones(len(grid.years))
    hazard = cohort_to_period(micro.hazard,grid,growth)
    survival = cohort_to_period(micro.survival,grid,growth)
    with np.errstate(divide="ignore",invalid="ignore"):
        average = (hazard * survival).sum(axis=(2,3)) / survival.sum(axis=(2,3))
        observed = (demo.survival * demo.lived).sum(axis=(2,3)) / demo.lived.sum(axis=(2,3))
    death = 1 - np.exp(-hazard)
    death[:22] = 1 - demo.survival[:22]
    death[-1] = death[-2]
    average = 1 - np.exp(-average)
    average[:22] = 1 - observed[:22]
    average[-1] = average[-2]
    base = average[:,grid.years.index(2010)]
    health = inputs.health * (death / base[:,None,None,None]) ** params.health
    # Preserve Julia's scalar-series conversion of the 4-D health-cost array.
    health_c = time_to_cohort(health.ravel(order="F"),grid)
    return Public(Profiles(health,health_c),Profiles(inputs.edu,inputs.edu_c))
