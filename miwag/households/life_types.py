"""Single-household lifecycle objects. All arrays are dense numeric arrays."""

from dataclasses import dataclass
from numpy.typing import NDArray


@dataclass(frozen=True)
class Path:
    """Age profiles; prices have age × commodity axes.

    home/skill are zero-based Python indices; start is a one-based source
    position. Public health is a volume, income is disposable income. Mode is
    in years; monetary values use the existing economic normalization.
    """

    public: NDArray
    makeham: NDArray
    tech: NDArray
    size: NDArray
    rate: NDArray
    income: NDArray
    employed: NDArray
    pc: NDArray
    pe: NDArray
    pt: NDArray
    ph: NDArray
    home: int = 0
    skill: int = 0
    start: int = 19
    wealth: float = 0.
    survival: float = 1.
    mode: float = 76.5
    adjust: float = 1.


@dataclass(frozen=True)
class Result:
    """Single lifecycle; terminal is one-based. work is raw travel time;
    multiply by employment to obtain Julia's returned work-travel profile.
    """

    residual: NDArray
    terminal: int
    utility: NDArray
    wealth: NDArray
    survival: NDArray
    mode: NDArray
    hazard: NDArray
    shadow_k: NDArray
    shadow_s: NDArray
    shadow_m: NDArray
    goods: NDArray
    energy: NDArray
    health: NDArray
    work: NDArray
    other: NDArray
    unpaid: NDArray
    dmu: NDArray
    income: NDArray


@dataclass(frozen=True)
class Solution:
    root: NDArray
    life: Result
    calls: int


@dataclass(frozen=True)
class Conditions:
    """Cohort inputs, with age × cohort × household × education axes.

    public is spending (converted to a volume using ph); rate is after tax.
    pc/pe/pt use age × cohort × commodity, ph uses age × cohort.
    makeham includes the pollution hazard. adjust scales transport as in Julia.
    """

    public: NDArray
    makeham: NDArray
    tech: NDArray
    size: NDArray
    rate: NDArray
    income: NDArray
    employed: NDArray
    pc: NDArray
    pe: NDArray
    pt: NDArray
    ph: NDArray
    adjust: float = 1.


@dataclass(frozen=True)
class Micro:
    """Cohort outputs exclude solver utility/shadows; goods/energy add a commodity axis."""

    wealth: NDArray
    survival: NDArray
    mode: NDArray
    hazard: NDArray
    goods: NDArray
    energy: NDArray
    health: NDArray
    work: NDArray
    other: NDArray
    unpaid: NDArray
    bailout: NDArray
