"""Wealth bailout calculation, with Julia's global dependencies made explicit."""

import numpy as np


def transfers(wealth, rate, params):
    n = params.ages
    decision = params.decision[1]  # Retain one-based Julia position.
    threshold = decision + 24 + np.argmin(np.abs(wealth[decision + 24:-1])) + 1
    active = np.arange(1, n + 1) >= threshold
    saving = np.zeros(n)
    revised = np.zeros(n)
    for a in range(1, n - decision + 2):
        i = n - a - 1
        saving[i] = wealth[i + 1] - (1 + rate[i]) * wealth[i]
    for i in range(n - 1):
        if i + 1 == threshold:
            revised[i + 1] = (1 + rate[i]) * (-wealth[i]) - active[i] * saving[i]
        else:
            revised[i + 1] = (1 + rate[i]) * revised[i] - active[i] * saving[i]
    return revised + wealth, -(active * saving)
