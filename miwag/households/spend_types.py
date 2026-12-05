"""Spending/footprint arrays follow Grid; goods/energy add a commodity axis."""

from dataclasses import dataclass
from numpy.typing import NDArray


@dataclass(frozen=True)
class Costs:
    goods: NDArray
    energy: NDArray
    health: NDArray
    work: NDArray
    other: NDArray
    total: NDArray


@dataclass(frozen=True)
class Spending:
    cohort: Costs
    period: Costs
    footprint_c: Costs
    footprint: Costs
    wealth: NDArray
    bailout: NDArray
    wealth_c: NDArray
    bailout_c: NDArray


@dataclass(frozen=True)
class Aggregates:
    capital: NDArray
    goods: NDArray
    energy: NDArray
    health: NDArray
    work: NDArray
    other: NDArray
    consumption: NDArray
    footprint: NDArray
    saving: NDArray
    bailout: NDArray
