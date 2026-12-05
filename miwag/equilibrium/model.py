"""Initial pass and subsequent equilibrium iterations, independent of interface."""

import numpy as np

from ..households.model import solve as households
from ..households.spending import prepare as spending
from ..households.aggregate import prepare as aggregate
from ..firm.model import solve as firm
from ..firm.types import Params as FirmParams
from ..government.model import solve as government
from ..government.types import Params as GovParams
from ..macro.accounts import prepare as accounts
from .checks import errors
from .update import feedback, transport
from .types import State, Iteration, Result


def assemble(setup,micro,income,inheritance=None,adjust=1.):
    econ = setup.economy.econ
    costs = spending(setup.params,setup.demo.grid,econ.prod,setup.exchange.prices,
                     setup.exchange.footprint,micro,adjust)
    totals = aggregate(setup.demo.pop,costs)
    firms = firm(FirmParams(econ.params.share),setup.economy.firm)
    gov = government(GovParams(),setup.params.decision,setup.demo,econ,setup.economy.homes,
                     setup.economy.gov,setup.rates,setup.taxes,micro,totals,firms)
    next_adjust = transport(setup.params,setup.demo,micro,firms,econ.transport)
    na = accounts(firms,totals,gov.totals,setup.economy.firm.labor,setup.demo.pop)
    return State(micro,costs,totals,firms,gov,inheritance,na,income,next_adjust)


def step(setup,previous=None):
    if previous is None:
        conditions,disposable,inheritance = setup.conditions,setup.income,None
    else:
        conditions,disposable,inheritance = feedback(setup,previous)
    micro = households(setup.params,setup.demo.grid,conditions)
    return assemble(setup,micro,disposable,inheritance,conditions.adjust)


def solve(setup,max_iter=20,tol=.5,progress=None):
    """Match Julia's initial pass plus up to max_iter feedback passes."""
    if not isinstance(max_iter,int) or max_iter < 0 or not np.isfinite(tol) or tol <= 0:
        raise ValueError("Equilibrium needs a nonnegative iteration limit and positive finite tolerance")
    state = step(setup)
    history = [Iteration(0,None,None,None,1.,state.adjust)]
    if progress:
        progress(history[-1])
    for index in range(1,max_iter + 1):
        previous = state
        state = step(setup,previous)
        tax,cons = errors(previous.accounts,state.accounts)
        history.append(Iteration(index,tax,cons,tax + cons,previous.adjust,state.adjust))
        if progress:
            progress(history[-1])
        if tax + cons < tol:
            return Result(state,history,True)
    return Result(state,history,False)
