"""Firm objects; yearly arrays use the model's existing monetary units."""

from dataclasses import dataclass

from numpy.typing import NDArray


@dataclass(frozen=True)
class Params:
    share: float  # Capital share from Julia Par.capital_share


@dataclass(frozen=True)
class Inputs:
    wage: NDArray
    labor: NDArray  # Effective labor: econ.ALt
    rate: NDArray
    prod: NDArray  # Productivity: econ.At
    share: float  # econ.capital_share; kept distinct for faithful replication
    decay: float  # Capital depreciation rate


@dataclass(frozen=True)
class Results:
    output: NDArray
    capital: NDArray
    invest: NDArray
    prod: NDArray
    labor: NDArray
