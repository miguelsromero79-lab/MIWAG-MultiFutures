"""Convergence expressions from 10_Model_Equilibrium.jl."""

import numpy as np


def ratio(accounts):
    # Preserve the source criterion, even though consumption already includes these components.
    return (accounts.consumption + accounts.energy + accounts.health +
            accounts.work + accounts.other) / accounts.output


def errors(previous,current):
    tax = float(np.abs((current.taxes - previous.taxes) / current.output).sum())
    consumption = float(np.abs(ratio(current) - ratio(previous)).sum())
    if not np.isfinite(tax + consumption):
        raise FloatingPointError("Nonfinite equilibrium convergence error")
    return tax,consumption
