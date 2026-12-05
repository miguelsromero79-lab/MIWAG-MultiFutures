"""REMES source tables and prepared numeric arrays.

Prices/footprints: age × cohort × commodity, or year × commodity (_t).
Emissions totals: year and age × cohort. Pollutant concentrations: year and
age × cohort × household × education. Preserve the existing source units and
normalization; PM25 is concentration in micrograms per cubic metre.
"""

from dataclasses import dataclass
from pandas import DataFrame
from numpy.typing import NDArray


@dataclass(frozen=True)
class Source:
    output: DataFrame
    carbon: DataFrame
    consumption: DataFrame
    prices: DataFrame
    pm25: DataFrame
    co2: DataFrame
    edgar: DataFrame
    concentrations: DataFrame


@dataclass(frozen=True)
class Basket:
    names: tuple
    price: NDArray | None
    footprint: NDArray
    carbon: NDArray
    pm25: NDArray


@dataclass(frozen=True)
class Prices:
    goods: NDArray
    energy: NDArray
    travel: NDArray
    health: NDArray
    goods_t: NDArray
    energy_t: NDArray


@dataclass(frozen=True)
class Footprint:
    goods: NDArray
    energy: NDArray
    health: NDArray
    travel: NDArray
    goods_t: NDArray
    energy_t: NDArray
    health_t: NDArray
    travel_t: NDArray


@dataclass(frozen=True)
class Totals:
    period: NDArray
    cohort: NDArray


@dataclass(frozen=True)
class Exchange:
    prices: Prices
    footprint: Footprint
    emissions: Totals
    pollutants: dict[str, Totals]
    frame: DataFrame
