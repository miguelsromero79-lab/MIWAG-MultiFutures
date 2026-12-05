"""Prepare firm inputs independently of source-file formats."""

import numpy as np

from .types import Inputs


def prepare(wage, labor, rate, prod, share, decay):
    arrays = [np.array(x, dtype=float, copy=True) for x in (wage, labor, rate, prod)]
    if any(x.ndim != 1 or len(x) < 2 for x in arrays):
        raise ValueError("Firm inputs need at least two yearly observations")
    if len({x.shape for x in arrays}) != 1:
        raise ValueError("Firm yearly inputs must have matching shapes")
    if not all(np.isfinite(x).all() for x in arrays):
        raise ValueError("Firm inputs must be finite")
    if not np.isfinite(share) or not 0 < share < 1:
        raise ValueError("Capital share must be between zero and one")
    if not np.isfinite(decay) or not 0 <= decay <= 1:
        raise ValueError("Depreciation must be between zero and one")
    if np.any(arrays[3] == 0) or np.any(arrays[2] + decay == 0):
        raise ValueError("Productivity and capital-cost denominators must be nonzero")
    for array in arrays:
        array.setflags(write=False)
    return Inputs(*arrays, share, decay)
