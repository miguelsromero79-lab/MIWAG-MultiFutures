"""Nearest-anchor basket prices and carbon-footprint factors."""

import numpy as np

from .types import Basket


def nearest(years, anchors):
    """First anchor wins a tie, matching Julia argmin."""
    return np.abs(np.asarray(years)[:,None] - np.asarray(anchors)[None,:]).argmin(axis=1)


def prepare(frame, kind, years, vat):
    rows = frame.loc[frame.basket == kind]
    names = tuple(rows["product"].unique())
    if not names:
        raise ValueError(f"Missing REMES basket: {kind}")
    shape = (len(years),len(names))
    price = np.empty(shape) if kind in ("CON","ENE") else None
    footprint, carbon, pm25 = [np.empty(shape) for _ in range(3)]
    for s, name in enumerate(names):
        selected = rows.loc[rows["product"] == name]
        indices = nearest(years,selected.period)
        value = selected.value.to_numpy(float)
        emission = selected.emissions.to_numpy(float)
        amount = selected.pollutant_pm25.to_numpy(float)
        denominator = value.copy()
        if price is not None:
            anchor = selected.price.to_numpy(float)
            denominator = value / ((1 + vat) * anchor)
            price[:,s] = anchor[indices]
        intensity = np.zeros_like(value)
        np.divide(emission,denominator,out=intensity,where=value != 0)
        footprint[:,s] = intensity[indices]
        carbon[:,s] = emission[indices]
        pm25[:,s] = amount[indices]
    return Basket(names,price,footprint,carbon,pm25)
