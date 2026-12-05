"""Common model dimensions."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from pandas import DataFrame
from numpy.typing import NDArray

if TYPE_CHECKING:
    from ..households.types import Inputs as HouseInputs
    from ..firm.types import Inputs as FirmInputs
    from ..government.types import Inputs as GovInputs


@dataclass(frozen=True)
class EconSource:
    gdp: float  # AUT REMES GDP in 2015, in source units
    transport: float  # Transport consumption / GDP PPP in 2015


@dataclass(frozen=True)
class EconParams:
    """AUT calibration from 17_Data_Collection.jl."""

    rate: float = .08
    share: float = .49411
    decay: float = .05
    discount: float = .032
    minimum: float = 0.
    felicity: float = 100.


@dataclass(frozen=True)
class Econ:
    """Shared economic series; money is normalized by scale (2020 GDP/person).

    gdp/pop/income/capital/labor cover past years through 2070; growth/prod/rate/
    wage cover all grid years. capital is capital/output, labor is effective
    hours/person before technical progress, rate/growth are annual fractions.
    gdp/income are 1-D series instead of Julia's singleton-column matrices.
    """

    grid: "Grid"
    params: EconParams
    transport: float
    past: tuple
    gdp: NDArray
    pop: NDArray
    income: NDArray
    capital: NDArray
    labor: NDArray
    growth: NDArray
    prod: NDArray
    rate: NDArray
    wage: NDArray
    scale: float


@dataclass(frozen=True)
class Economy:
    """Preparation results grouped by owner, not a mutable model state."""

    econ: Econ
    homes: "HouseInputs"
    firm: "FirmInputs"
    gov: "GovInputs"


@dataclass(frozen=True)
class Demo:
    """Demographic inputs; period/cohort arrays follow Grid axis order.

    pop: population; lived: person-years; survival: conditional probability;
    fertility: age-specific rate; children: dependent children; adults: equivalent
    consumers; births: cumulative fertility; inherit: inheritance allocation
    factor. Cohort fields end in _c; life_c is cumulative survival. mode and beta
    have cohort × household × education axes; makeham is a cohort profile.
    mode/start are in years; beta/makeham are mortality-law coefficients.
    """

    grid: "Grid"
    pop: NDArray
    lived: NDArray
    survival: NDArray
    fertility: NDArray
    children: NDArray
    births: NDArray
    inherit: NDArray
    adults: NDArray
    survival_c: NDArray
    adults_c: NDArray
    life_c: NDArray
    fertility_c: NDArray
    births_c: NDArray
    inherit_c: NDArray
    mode: NDArray
    beta: NDArray
    makeham: NDArray
    start: NDArray


@dataclass(frozen=True)
class Sources:
    """Raw population and model tables loaded through R; no preparation yet."""

    pop: DataFrame
    model: DataFrame


@dataclass(frozen=True)
class Grid:
    """Ordered labels; arrays use age, time/cohort, household, education axes."""

    years: tuple[int, ...]
    ages: tuple[int, ...]
    cohorts: tuple[int, ...]
    homes: tuple
    skills: tuple

    @property
    def period(self):
        return len(self.ages), len(self.years), len(self.homes), len(self.skills)

    @property
    def cohort(self):
        return len(self.ages), len(self.cohorts), len(self.homes), len(self.skills)
