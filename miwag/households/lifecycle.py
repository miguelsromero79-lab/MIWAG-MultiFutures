"""Forward lifecycle evaluation, preserving the Julia stopping/index rules."""

import numpy as np

from . import budget, choices
from .life_types import Result


def evaluate(seed, path, params, memory=None):
    """Evaluate shooting residuals and profiles without mutating inputs.

    memory reproduces the buffers retained between Julia solver evaluations:
    survival, modal age, utility, energy, and transport. It is local to a solve.
    """
    n = params.ages
    start = path.start - 1
    if not 0 <= start < n - 1:
        raise ValueError("Lifecycle start must precede the final age position")
    zeros = lambda: np.zeros(n)
    wealth, lk, ls, lm, health, labor, mortality, dmu = [zeros() for _ in range(8)]
    goods = np.zeros((n, len(params.goods.names)))
    if memory is None:
        survival, mode, utility = zeros(), np.full(n, path.mode), zeros()
        energy = np.zeros((n, len(params.energy.names)))
        work, other = zeros(), zeros()
        survival[start] = path.survival
    else:
        survival, mode, utility, energy, work, other = [x.copy() for x in (
            memory.survival, memory.mode, memory.utility, memory.energy, memory.work, memory.other)]
    wealth[start] = path.wealth
    lk[start], ls[start], lm[start] = seed
    h, e = path.home, path.skill
    aw, ax = params.travel.alpha_work[h, e], params.travel.alpha_other[h, e]
    ew, ex = params.travel.eps_work[h, e], params.travel.eps_other[h, e]
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        for t in range(start, n - 1):
            goods[t], cons = choices.goods(lk[t], lm[t], survival[t], path.size[t], path.pc[t], params)
            energy[t], power = choices.energy(lk[t], survival[t] * path.size[t], path.pe[t], params)
            work[t] = choices.travel(lk[t], survival[t], path.adjust * aw, ew)
            other[t] = choices.travel(lk[t], survival[t], path.adjust * ax, ex)
            labor[t] = choices.unpaid(path.size[t], path.employed[t],
                                     params.alpha_h * (1 - params.energy_share), params.unpaid)
            pw = budget.travel_price(work[t], path.pt[t, 0], ew)
            px = budget.travel_price(other[t], path.pt[t, 1], ex)
            health[t] = choices.health(lk[t], lm[t], path.public[t], path.tech[t],
                                       path.ph[t], params.health_gain)
            home = power ** params.energy_share * labor[t] ** (1 - params.energy_share)
            utility[t] = choices.utility(cons, home, 0. if pw == 0 else work[t],
                                         0. if px == 0 else other[t], labor[t], path.size[t],
                                         path.employed[t], aw, ax, params)
            spend = budget.costs(goods[t], energy[t], np.array([path.employed[t] * work[t], other[t]]),
                                 health[t], path.pc[t], path.pe[t], np.array([pw, px]), path.ph[t])
            mortality[t] = budget.hazard(t + 1, mode[t], path.makeham[t])
            dmu[t] = budget.derivative(mortality[t], path.makeham[t])
            lk[t + 1], ls[t + 1], lm[t + 1] = budget.shadows(
                lk[t], ls[t], lm[t], path.rate[t], params.discount, mortality[t],
                utility[t], survival[t], dmu[t])
            wealth[t + 1], survival[t + 1], mode[t + 1] = budget.states(
                wealth[t], survival[t], mode[t], path.rate[t], spend, path.income[t],
                mortality[t], path.public[t], health[t], path.tech[t], goods[t],
                params.impact, params.health_gain)
            if survival[t + 1] < params.min_surv or t + 2 == n:
                residual = np.array([wealth[t + 1], ls[t + 1], lm[t + 1]])
                if not np.isfinite(residual).all():
                    raise FloatingPointError("Nonfinite household terminal residual")
                return Result(residual, t + 2, utility, wealth, survival, mode, mortality,
                              lk, ls, lm, goods, energy, health, work, other, labor, dmu, path.income)
