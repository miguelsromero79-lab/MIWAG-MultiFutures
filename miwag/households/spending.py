"""Price/footprint accounting from fhh_micro_spending."""

import numpy as np

from ..shared.grids import cohort_to_period
from .budget import travel_price
from .spend_types import Costs, Spending


def _costs(goods,energy,health,work,other):
    return Costs(goods,energy,health,work,other,goods.sum(axis=4)+energy.sum(axis=4)+health+work+other)


def prepare(params,grid,prod,prices,footprint,micro,adjust=1.):
    goods = prices.goods[:,:,None,None,:] * micro.goods
    energy = prices.energy[:,:,None,None,:] * micro.energy
    health = prices.health[:,:,None,None] * micro.health
    with np.errstate(divide="ignore",invalid="ignore"):
        work = travel_price(micro.work,adjust*prices.travel[:,:,0,None,None],params.travel.eps_work) * micro.work
        other = travel_price(micro.other,adjust*prices.travel[:,:,1,None,None],params.travel.eps_other) * micro.other
    fg = footprint.goods[:,:,None,None,:] * micro.goods
    fe = footprint.energy[:,:,None,None,:] * micro.energy
    fh = footprint.health[:,:,0,None,None] * micro.health
    fw = footprint.travel[:,:,0,None,None] * work
    fo = footprint.travel[:,:,0,None,None] * other
    cohort = _costs(goods,energy,health,work,other)
    carbon = _costs(fg,fe,fh,fw,fo)

    def convert(values):
        if values.ndim == 5:
            return np.stack([cohort_to_period(values[...,i],grid,prod)
                             for i in range(values.shape[-1])],axis=4)
        return cohort_to_period(values,grid,prod)

    def clean(values):
        return np.where(np.isnan(values),0.,values)

    pg,pe,ph,pw,po = [clean(convert(x)) for x in (goods,energy,health,work,other)]
    cg,ce,ch,cw,co = [convert(x) for x in (fg,fe,fh,fw,fo)]
    # Preserve Julia's cleanup order: its goods-footprint mask uses already-clean goods spending.
    cg[np.isnan(pg)] = 0.
    ce[np.isnan(pe)] = 0.
    ch,cw,co = [clean(x) for x in (ch,cw,co)]
    return Spending(cohort,_costs(pg,pe,ph,pw,po),carbon,_costs(cg,ce,ch,cw,co),
                    clean(convert(micro.wealth)),clean(convert(micro.bailout)),
                    micro.wealth,micro.bailout)
