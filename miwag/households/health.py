"""Medical progress ported from 06_Model_Medical_Progress.jl."""

from dataclasses import dataclass
from math import exp

import numpy as np
from numpy.typing import NDArray

from ..shared.grids import time_to_cohort
from ..shared.types import Grid


@dataclass(frozen=True)
class Params:
    start: float  # zm0: initial technology
    rate: float  # gzm: progress rate
    target: float  # zmT: final technology parameter
    onset: int  # One-based time index, NOT a calendar year (Julia med_onset)


@dataclass(frozen=True)
class Results:
    period: NDArray
    cohort: NDArray


def progress(params: Params, grid: Grid):
    values = np.empty(len(grid.years))
    values[0] = params.start
    for i in range(1, len(values)):
        values[i] = values[i - 1]
        if i + 1 >= params.onset:
            values[i] = values[i - 1] * exp(-params.rate) + params.rate * params.target
    return Results(values, time_to_cohort(values, grid))
