"""Gompertz/Makeham preparation preserving 11_Data_Demographic.jl indexing."""

import numpy as np


def fit(survival):
    """Return modal ages, slopes, and Makeham profiles for cohort survival.

    Julia fits cohort positions 101 onward, using positions 40:100 as responses
    against predictors 40:100. Position 17 supplies the Makeham mortality value,
    evaluated against Gompertz age 17. These are retained source conventions.
    """
    mode = np.zeros(survival.shape[1:])
    beta = np.zeros_like(mode)
    makeham = np.zeros_like(survival)
    hazard = -np.log(survival)
    ages = np.arange(40., 101.)
    centered = ages - ages.mean()
    for e in range(survival.shape[3]):
        for h in range(survival.shape[2]):
            for c in range(100, survival.shape[1]):
                response = np.log(hazard[39:100, c, h, e])
                slope = np.dot(centered, response) / np.dot(centered, centered)
                intercept = response.mean() - slope * ages.mean()
                modal = np.log(slope / np.exp(intercept)) / slope
                mode[c, h, e] = modal
                beta[c, h, e] = slope
                residual = hazard[16, c, h, e] - slope * np.exp(slope * (17 - modal))
                makeham[:, c, h, e] = np.maximum(0., residual)
    makeham[:, :101] = makeham[:, 100:101]
    return mode, beta, makeham
