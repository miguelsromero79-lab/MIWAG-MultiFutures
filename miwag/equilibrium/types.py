"""Named equilibrium states and diagnostics."""

from dataclasses import dataclass

from ..households.life_types import Micro
from ..households.spend_types import Spending, Aggregates
from ..households.types import Bequests
from ..firm.types import Results
from ..government.types import Result as Government, Income
from ..macro.types import Accounts


@dataclass(frozen=True)
class State:
    micro: Micro
    spending: Spending
    households: Aggregates
    firm: Results
    government: Government
    bequests: Bequests | None
    accounts: Accounts
    income: Income
    adjust: float  # Newly computed factor for the NEXT household pass


@dataclass(frozen=True)
class Iteration:
    index: int
    tax: float | None
    consumption: float | None
    total: float | None
    used: float
    next: float


@dataclass(frozen=True)
class Result:
    state: State
    history: list[Iteration]
    converged: bool
