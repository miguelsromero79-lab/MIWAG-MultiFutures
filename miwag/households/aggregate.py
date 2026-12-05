"""Population-weighted annual totals from fhh_macro_aggregates."""

import numpy as np

from .spend_types import Aggregates


def prepare(pop,spending):
    def total(values):
        if values.ndim == 5:
            values = values.sum(axis=4)
        return (values * pop).sum(axis=(0,2,3))
    capital,bailout = total(spending.wealth),total(spending.bailout)
    goods,energy,health,work,other = [total(getattr(spending.period,name))
                                     for name in ("goods","energy","health","work","other")]
    carbon = sum(total(getattr(spending.footprint,name))
                 for name in ("goods","energy","health","work","other"))
    saving = np.empty_like(capital)
    saving[:-1] = np.diff(capital)
    saving[-1] = saving[-2]
    return Aggregates(capital,goods,energy,health,work,other,goods+energy+health+work+other,
                      carbon,saving,bailout)
