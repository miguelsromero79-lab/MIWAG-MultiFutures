"""Prepare household parameters from 13_Data_Parameters.jl."""

import warnings

import numpy as np

from .health import Params as Health
from .types import Goods, Params, Travel


def _goods(frame, name):
    rows = frame.loc[frame.parameter == f"delta_{name}"].sort_values("good", kind="stable")
    if rows.empty or rows.good.duplicated().any():
        raise ValueError(f"Missing or duplicate {name} goods")
    ref = "SERV" if name == "con" else "GSL"
    if ref not in set(rows.good):
        warnings.warn(f"Reference good {ref} missing for {name}", stacklevel=2)
    sigma = _scalar(frame, f"sigma_{name}")
    if sigma == 0:
        raise ValueError("Preference sigma must be nonzero")
    weights = rows.value.to_numpy(float, copy=True)
    if not np.isfinite(weights).all():
        raise ValueError(f"Nonfinite {name} preference weights")
    return Goods(tuple(rows.good), weights, 1 - 1 / sigma)


def _scalar(frame, name):
    rows = frame.loc[frame.parameter == name, "value"]
    if rows.empty or not np.isfinite(rows.iloc[-1]):
        raise ValueError(f"Missing or nonfinite preference: {name}")
    # Julia's scalar dictionary assignment retains the last row.
    return float(rows.iloc[-1])


def _travel(source, grid, country):
    rows = source.loc[source.country == country]
    if rows.empty:
        warnings.warn(f"No transport parameters for {country}; using AUT", stacklevel=2)
        rows = source.loc[source.country == "AUT"]
    names = ("epsilon_w", "alpha_w", "epsilon_x", "alpha_x")
    values = [np.empty((len(grid.homes), len(grid.skills))) for _ in names]
    for h, home in enumerate(grid.homes):
        for e, skill in enumerate(grid.skills):
            group = rows.loc[(rows.hh == home) & (rows.edu == skill)]
            if group.empty:
                raise ValueError(f"Missing transport parameters: {home}, {skill}")
            for array, name in zip(values, names):
                array[h, e] = group[name].iloc[0]
    if not all(np.isfinite(array).all() for array in values):
        raise ValueError("Transport parameters must be finite")
    return Travel(*values)


def prepare(source, demo, econ, country="AUT", adjust=(.8, 4.)):
    """econ is EconParams; AUT adjustments come from 17_Data_Collection.jl."""
    frame = source.prefs.loc[source.prefs.country == country].copy()
    if frame.empty:
        raise ValueError(f"No preferences for {country}")
    missing = frame.value.isna()
    for names, value in [(("sigma_con", "rho_con"), 1.), (("delta_con",), 0.)]:
        mask = missing & frame.parameter.isin(names)
        if mask.any():
            warnings.warn(f"Replacing missing {names} values with {value}", stacklevel=2)
            frame.loc[mask, "value"] = value
    goods, energy = _goods(frame, "con"), _goods(frame, "ene")
    travel = _travel(source.travel, demo.grid, country)
    return Params(
        states=3, controls=8, cohorts=len(demo.grid.cohorts), homes=demo.grid.homes,
        decision=np.array([19, 22]), work=np.array([19, 22]), retire=80,
        mode=demo.start.copy(), ages=len(demo.grid.ages), min_surv=.005,
        min_cons=econ.minimum, min_market=0., impact=np.zeros(len(goods.names)),
        phi=.848, alpha_c=adjust[0] * _scalar(frame, "alpha_con"),
        alpha_h=adjust[1] * _scalar(frame, "alpha_ene"), alpha_carbon=0.,
        footprint=np.zeros(len(goods.names)), travel=travel, unpaid=.5, energy_share=.2,
        discount=econ.discount, felicity=econ.felicity, goods=goods, energy=energy,
        health_gain=.010, medical=Health(.050, .0290, .370, 20),
    )
