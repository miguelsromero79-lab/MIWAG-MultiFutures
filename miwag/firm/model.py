"""Numerical port of fFirms in 07_Model_Firms.jl."""

import numpy as np

from .types import Inputs, Params, Results


def solve(params: Params, inputs: Inputs):
    output = inputs.wage * inputs.labor / (1 - inputs.share)
    capital = params.share * output / (inputs.rate + inputs.decay)
    invest = np.empty_like(capital)
    invest[:-1] = np.diff(capital) + inputs.decay * capital[:-1]
    invest[-1] = invest[-2]
    return Results(output, capital, invest, inputs.prod, inputs.labor / inputs.prod)
