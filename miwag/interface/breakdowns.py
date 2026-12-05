"""Aggregate household contributions for the economic chart's optional views."""

import numpy as np

from ..outputs.common import YEARS, household_name


def prepare(setup, state):
    pop, grid = setup.demo.pop, setup.demo.grid
    costs = state.spending.period
    ages = np.asarray(grid.ages)
    masks = {"age": [("Ages 0–19", ages < 20),
                     ("Ages 20–64", (ages >= 20) & (ages < 65)),
                     ("Ages 65+", ages >= 65)],
             "education": [(f"{skill.capitalize()} education", i)
                           for i, skill in enumerate(grid.skills)]}
    values = {"Consumption|Households": costs.total,
              "Consumption|Households|pHEA|Total": costs.health,
              "Consumption|Households|pTRAN|Total": costs.work + costs.other,
              "Capital|Households": state.spending.wealth,
              "Effective labor|Population": setup.economy.homes.income}
    people = pop.sum(axis=(0, 2, 3))
    other = np.divide(state.government.totals.other, people,
                      out=np.zeros_like(people, dtype=float), where=people > 0)
    values["Consumption|Government"] = (state.government.public.health.period +
                                        state.government.public.edu.period + other[None, :, None, None])
    for names, amounts in ((setup.params.goods.names, costs.goods),
                           (setup.params.energy.names, costs.energy)):
        values.update({household_name(name): amounts[..., i] for i, name in enumerate(names)})
    result = {}
    positions = [grid.years.index(year) for year in YEARS]
    scale = setup.economy.econ.scale / 1e9
    for variable, profiles in values.items():
        weighted = profiles * pop
        views = {}
        for method, groups in masks.items():
            rows = []
            for label, mask in groups:
                totals = (weighted[mask].sum(axis=(0, 2, 3)) if method == "age"
                          else weighted[..., mask].sum(axis=(0, 2)))
                rows.append(dict(label=label, points=[[year, float(totals[i] * scale)]
                                                     for year, i in zip(YEARS, positions)]))
            views[method] = rows
        result[variable] = views
    return result
