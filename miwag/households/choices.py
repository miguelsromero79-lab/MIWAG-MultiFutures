"""Household demand and utility equations from 02_Model_Households.jl."""

import numpy as np


def composite(values, weights, rho):
    weights = weights / weights.sum()
    values = np.maximum(values, 1e-12)
    if abs(rho) < 1e-6:
        return np.exp(np.sum(weights * np.log(values)))
    with np.errstate(divide="ignore"):
        terms = np.log(weights) + rho * np.log(values)
    peak = terms.max()
    return np.exp((peak + np.log(np.exp(terms - peak).sum())) / rho)


def goods(lk, lm, survival, size, prices, params):
    pref = params.goods
    costs = lk * prices + survival * params.alpha_carbon * params.footprint - lm * params.impact
    marginal = np.maximum(1e-6, costs)
    with np.errstate(divide="ignore", invalid="ignore"):
        relative = ((marginal[0] / pref.weights[0]) / (marginal / pref.weights)) ** (1 / (1 - pref.rho))
    weight = pref.weights[0] / np.sum(pref.weights * relative ** pref.rho)
    minimum = (0. if params.min_market == 0 else params.min_market * size *
               (weight / pref.weights[0]) ** (1 / pref.rho))
    first = minimum + survival * size * params.alpha_c / costs[0] * weight
    amounts = relative * first
    return amounts, composite(amounts, pref.weights, pref.rho)


def energy(lk, survival, prices, params):
    pref = params.energy
    relative = (prices[0] * pref.weights / (prices * pref.weights[0])) ** (1 / (1 - pref.rho))
    first = survival / lk * params.alpha_h * params.energy_share / np.sum(prices * relative)
    amounts = relative * first
    return amounts, composite(amounts, pref.weights, pref.rho)


def travel(lk, survival, alpha, epsilon):
    return np.sqrt(epsilon / max(1e-6, 1 + survival / lk * alpha))


def unpaid(size, employed, alpha, weight):
    return size / (1 + employed) * alpha / weight


def health(lk, lm, public, tech, price, gain):
    return max(0., (max(0., lm / lk) * gain * tech / price) ** (1 / (1 - gain)) - public)


def utility(cons, home, work, other, labor, size, employed, alpha_w, alpha_x, params):
    return (size * (params.alpha_c * np.log(cons / size) + params.alpha_h * np.log(home / size))
            - employed * alpha_w * work - alpha_x * other - params.unpaid * labor + params.felicity)


def pollution(values, level=.000177, beta=.6627, threshold=4.):
    return level * np.maximum(values - threshold, 0.) ** beta
