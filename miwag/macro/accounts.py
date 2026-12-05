"""Assemble the 17 na fields from 10_Model_Equilibrium.jl."""

import numpy as np

from .types import Accounts


def prepare(firm,households,government,effective,pop):
    """Agent totals plus effective labor and age/year/household/skill population."""
    result = Accounts(firm.output,firm.capital,households.capital,firm.invest,firm.prod,
                      firm.labor,effective,government.spending,government.taxes,government.debt,
                      households.consumption,households.energy,households.health,households.work,
                      households.other,households.bailout,pop.sum(axis=(0,2,3)))
    shape = firm.output.shape
    if len(shape) != 1 or any(value.shape != shape for value in vars(result).values()):
        raise ValueError("All macroeconomic accounts must have matching yearly dimensions")
    return result
