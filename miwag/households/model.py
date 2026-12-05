"""Ordered household/cohort coordination, independent of file handling."""

from dataclasses import fields

import numpy as np

from .life_types import Micro, Path
from .solver import solve as solve_life
from .transfers import transfers


def path(params, conditions, cohort, home, skill):
    """Select exactly the same age inputs for validation and cohort execution."""
    c,h,e = cohort,home,skill
    return Path(
        conditions.public[:,c,h,e] / conditions.ph[:,c], conditions.makeham[:,c,h,e],
        conditions.tech[:,c,h,e], conditions.size[:,c,h,e], conditions.rate[:,c,h,e],
        conditions.income[:,c,h,e], conditions.employed[:,c,h,e],
        conditions.pc[:,c], conditions.pe[:,c], conditions.pt[:,c] * conditions.adjust,
        conditions.ph[:,c], home=h,skill=e,start=int(params.decision[e]),
        mode=params.mode[h],adjust=conditions.adjust,
    )


def solve(params, grid, conditions, seed=(.5, 100., -50.)):
    """Return micro results; spending and macro aggregation are separate steps.

    Cohorts are solved in order so each case uses its previous cohort's seed.
    Earlier cohorts copy the first complete cohort, matching active Julia code.
    """
    shape = grid.cohort
    if shape != (params.ages, params.cohorts, len(params.homes), len(params.work)):
        raise ValueError("Household parameter dimensions must match the grid")
    names = [field.name for field in fields(Micro)]
    values = {name: np.zeros(shape) for name in names}
    values["goods"] = np.zeros((*shape, len(params.goods.names)))
    values["energy"] = np.zeros((*shape, len(params.energy.names)))
    seeds = np.broadcast_to(seed, (shape[2], shape[3], 3)).copy()
    first = grid.cohorts.index(grid.years[0])
    for c in range(first, shape[1]):
        for h in range(shape[2]):
            for e in range(shape[3]):
                current = path(params,conditions,c,h,e)
                try:
                    solved = solve_life(current, params, seeds[h, e])
                except RuntimeError as error:
                    raise RuntimeError(f"Cohort {grid.cohorts[c]}, household {h + 1}, skill {e + 1}: {error}") from error
                life = solved.life
                for name in names:
                    if name not in ("wealth", "bailout", "work"):
                        values[name][:, c, h, e] = getattr(life, name)
                wealth, bailout = transfers(life.wealth, current.rate, params)
                values["wealth"][:, c, h, e] = wealth
                values["bailout"][:, c, h, e] = bailout
                values["work"][:, c, h, e] = current.employed * life.work
                seeds[h, e] = solved.root
    for array in values.values():
        array[:, :first] = array[:, first:first + 1]
    values["wealth"][np.isnan(values["wealth"])] = 0.
    return Micro(**values)
