"""Prepare REMES inputs corresponding to the outputs of f_Data_REMES."""

import numpy as np

from . import emissions, pollutants, prices, table
from .types import Exchange, Footprint, Prices


def prepare(source, grid, goods, energy, vat, country="AUT", region="AT"):
    if 2010 not in grid.years:
        raise ValueError("REMES preparation requires model year 2010")
    frame = table.prepare(source,goods,energy,region)
    baskets = [prices.prepare(frame,kind,grid.years,vat) for kind in ("CON","ENE","HEA","TRA")]
    c,e,h,t = baskets
    if c.names != tuple("p" + name for name in goods) or e.names != tuple("p" + name for name in energy):
        raise ValueError("REMES commodity order must match household preferences")
    carbon,index,scale = emissions.prepare(source,grid,baskets,country)
    pollution = pollutants.prepare(source,grid,baskets,country)
    factor = 1 + vat
    shape = (len(grid.ages),len(grid.cohorts))
    prepared = Prices(factor * c.price[index],factor * e.price[index],
                       np.full((*shape,2),factor),np.full(shape,factor),
                       factor * c.price,factor * e.price)
    footprint = Footprint(*[basket.footprint[index] * scale[:,:,None] for basket in baskets],
                          *[basket.footprint for basket in baskets])
    return Exchange(prepared,footprint,carbon,pollution,frame)
