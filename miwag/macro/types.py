"""Annual accounts in existing model units; no equilibrium conditions imposed."""

from dataclasses import dataclass
from numpy.typing import NDArray


@dataclass(frozen=True)
class Accounts:
    """capital is productive capital; wealth is household financial wealth.

    consumption is the source Ct (including energy/health/transport), while
    its component spending is also exposed separately. Population is persons;
    all monetary amounts retain the model normalization.
    """

    output: NDArray
    capital: NDArray
    wealth: NDArray
    invest: NDArray
    prod: NDArray
    labor: NDArray
    effective: NDArray
    spending: NDArray
    taxes: NDArray
    debt: NDArray
    consumption: NDArray
    energy: NDArray
    health: NDArray
    work: NDArray
    other: NDArray
    bailout: NDArray
    pop: NDArray
