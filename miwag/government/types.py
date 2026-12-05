"""Spending profiles follow Grid axes, in normalized money/person.

_c denotes cohort profiles; spend/debt are yearly ratios to GDP.
"""

from dataclasses import dataclass
from numpy.typing import NDArray


@dataclass(frozen=True)
class Params:
    """Policy calibration moved out of Julia's household parameter struct."""

    health: float = .20  # Mortality gains/public health spending elasticity
    debt: float = .60  # Debt/GDP limit
    adjust: float = 1 / 20  # Fiscal adjustment rate
    deficit: float = 0.  # Public deficit adjustment


@dataclass(frozen=True)
class Inputs:
    edu: NDArray
    health: NDArray
    edu_c: NDArray
    health_c: NDArray
    spend: NDArray
    debt: NDArray


@dataclass(frozen=True)
class Rates:
    vat: float
    capital: float


@dataclass(frozen=True)
class PensionRule:
    """Fractions, not percentages; basic=None denotes earnings-related pensions."""

    accrual: float
    employee: float | None
    employer: float | None
    basic: float | None = None


@dataclass(frozen=True)
class Profiles:
    """Age × year/cohort × household × education; normalized money/person."""

    period: NDArray
    cohort: NDArray


@dataclass(frozen=True)
class Pensions:
    rate: float  # Statutory tauS used for OECD wedge adjustment, not PAYG levy
    benefits: Profiles
    contrib: Profiles
    net: Profiles


@dataclass(frozen=True)
class LaborTax:
    paid: Profiles
    total: NDArray
    rate: NDArray
    slope: float
    ceiling: float


@dataclass(frozen=True)
class Revenue:
    period: NDArray
    total: NDArray


@dataclass(frozen=True)
class Support:
    transfer: Profiles
    tax: Profiles


@dataclass(frozen=True)
class Income:
    disposable: Profiles
    gross: Profiles
    pensions: Profiles
    contrib: Profiles
    tax: Profiles
    support: Profiles
    support_tax: Profiles
    bequest: Profiles
    lump: Profiles
    bailout: Profiles
    bailout_tax: Profiles


@dataclass(frozen=True)
class Public:
    health: Profiles
    edu: Profiles


@dataclass(frozen=True)
class Budget:
    """Annual normalized monetary flows and debt stocks."""

    edu: NDArray
    health: NDArray
    other: NDArray
    spending: NDArray
    labor: NDArray
    capital: NDArray
    vat: NDArray
    taxes: NDArray
    lump: NDArray
    debt: NDArray


@dataclass(frozen=True)
class Result:
    totals: Budget
    public: Public
    lump: Profiles
