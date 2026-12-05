"""Budget, mortality, state, and shadow-price equations."""

import numpy as np


def travel_price(time, price, epsilon):
    with np.errstate(divide="ignore", invalid="ignore"):
        return price * (1 + np.divide(epsilon, time ** 2))


def costs(goods, energy, travel, health, pc, pe, pt, ph):
    return np.sum(goods * pc) + np.sum(energy * pe) + np.sum(travel * pt) + health * ph


def hazard(age, mode, makeham, beta=.1):
    return makeham + beta * np.exp(beta * (age - mode))


def derivative(mortality, makeham, beta=.1):
    return beta * (makeham - mortality)


def states(wealth, survival, mode, rate, spend, income, mortality,
           public, private, tech, goods, impact, gain):
    return (wealth * (1 + rate) + income - spend,
            survival * np.exp(-mortality),
            mode + tech * (public + private) ** gain + np.sum(goods * np.minimum(0., impact)))


def shadows(lk, ls, lm, rate, discount, mortality, utility, survival, dmu):
    return (lk * np.exp(discount - rate), ls * np.exp(discount + mortality) - utility,
            lm * np.exp(discount) + ls * survival * dmu)
