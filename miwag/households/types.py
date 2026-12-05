"""Economic profiles: age × year/cohort × household × education.

Money is normalized; hours are fractions of 4,368 annual potential hours.
wage includes employment, pay excludes it; _c denotes cohort arrays.
"""

from dataclasses import dataclass
from numpy.typing import NDArray
from pandas import DataFrame

from .health import Params as Health


@dataclass(frozen=True)
class Source:
    prefs: DataFrame
    travel: DataFrame


@dataclass(frozen=True)
class Goods:
    names: tuple[str, ...]
    weights: NDArray
    rho: float  # CES exponent: 1 - 1/sigma, not sigma itself


@dataclass(frozen=True)
class Travel:
    eps_work: NDArray
    alpha_work: NDArray
    eps_other: NDArray
    alpha_other: NDArray
    private: float = 1.  # Private transport frequency
    public: float = 1.  # Public transport frequency


@dataclass(frozen=True)
class Params:
    """Household parameters; positions remain one-based to match Julia.

    decision/work are positions by education, retire is the source retirement
    setting, ages is the number of age positions (101, not maximum age 100).
    Monetary minima/felicity use the same normalization as economic inputs.
    Travel matrices use household × education (low, high); mode is by household.
    """

    states: int
    controls: int
    cohorts: int
    homes: tuple
    decision: NDArray
    work: NDArray
    retire: int
    mode: NDArray
    ages: int
    min_surv: float
    min_cons: float
    min_market: float
    impact: NDArray
    phi: float
    alpha_c: float
    alpha_h: float
    alpha_carbon: float
    footprint: NDArray
    travel: Travel
    unpaid: float
    energy_share: float
    discount: float
    felicity: float
    goods: Goods
    energy: Goods
    health_gain: float
    medical: Health


@dataclass(frozen=True)
class Inputs:
    income: NDArray
    wage: NDArray
    pay: NDArray
    hours: NDArray
    employed: NDArray
    labor: NDArray
    avg_income: NDArray
    rate: NDArray
    prod: NDArray
    income_c: NDArray
    pay_c: NDArray
    hours_c: NDArray
    employed_c: NDArray
    avg_income_c: NDArray
    rate_c: NDArray
    prod_c: NDArray


@dataclass(frozen=True)
class Flow:
    """Bequest profiles: age × year/cohort × household × education, and annual total."""

    period: NDArray
    cohort: NDArray
    total: NDArray


@dataclass(frozen=True)
class Bequests:
    given: Flow
    received: Flow
