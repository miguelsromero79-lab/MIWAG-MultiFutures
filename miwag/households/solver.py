"""Finite-difference shooting solver; convergence requires terminal residuals."""

import numpy as np
from scipy.optimize import least_squares, root

from .lifecycle import evaluate
from .life_types import Solution


def solve(path, params, seed=(.5, 100., -50.), tol=1e-8, max_calls=2000):
    """Solve the three Julia terminal conditions using SciPy.

    The capital shadow price is parameterized in logs to keep it positive.
    This is not Julia's RobustMultiNewton algorithm; numerical equivalence
    must be verified on representative household cases and full AUT outputs.
    """
    seed = np.array(seed, dtype=float, copy=True)
    if seed.shape != (3,) or not np.isfinite(seed).all() or seed[0] <= 0:
        raise ValueError("A finite three-value seed with positive capital shadow price is required")
    memory, calls = None, 0

    def unpack(values):
        return np.array([np.exp(values[0]), values[1], values[2]])

    def residual(values):
        nonlocal memory, calls
        calls += 1
        memory = evaluate(unpack(values), path, params, memory)
        return memory.residual

    initial = np.array([np.log(seed[0]), seed[1], seed[2]])
    errors = []
    for method in ("hybr", "least_squares"):
        try:
            if method == "hybr":
                fit = root(residual, initial, method="hybr", options={"xtol": 1e-11, "maxfev": max_calls})
            else:
                fit = least_squares(residual, initial, x_scale="jac", max_nfev=max_calls,
                                    ftol=1e-12, xtol=1e-12, gtol=1e-12)
            final = residual(fit.x)
            if np.linalg.norm(final, ord=np.inf) <= tol:
                return Solution(unpack(fit.x), memory, calls)
            errors.append(f"{method}: residual {np.linalg.norm(final, ord=np.inf):.3g}")
        except (FloatingPointError, OverflowError, ValueError) as error:
            errors.append(f"{method}: {error}")
    raise RuntimeError("Household solver failed: " + "; ".join(errors))
