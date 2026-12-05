"""Beyond GDP country indicators, preserving source ages/units/rounding."""

import numpy as np

from .common import YEARS, MONEY, total, frame
from .stats import direct, income_ratio, median, low_pay


def generate(setup,state,country="AUT",scenario="Reference"):
    demo,econ,homes = setup.demo,setup.economy.econ,setup.economy.homes
    micro,pop,grid = state.micro,demo.pop,demo.grid
    wealth = direct(micro.wealth,grid)
    mortality = direct(micro.hazard,grid)
    mode = direct(micro.mode,grid)
    time_off = 1 - (direct(homes.hours_c,grid)+direct(micro.work,grid)+
                    direct(micro.other,grid)+direct(micro.unpaid,grid))
    persons = pop.sum(axis=(2,3))
    average = (mortality*pop).sum(axis=(2,3))/persons
    lived = np.cumprod(np.exp(-average),axis=0)
    life = lived.sum(axis=0)
    avg_mode = (mode*pop).sum(axis=(2,3))/persons
    infant = 1000 * (1 - (demo.lived[0]*pop[0]).sum(axis=(1,2))/pop[0].sum(axis=(1,2))/100000)
    employment = total(homes.employed[24:64],pop[24:64])/pop[24:64].sum(axis=(0,2,3))
    disposable = state.income.disposable.period
    avg_income = total(disposable,pop)/pop.sum(axis=(0,2,3))
    off = 24 * (time_off*pop)[17:].sum(axis=(0,2,3))/pop[17:].sum(axis=(0,2,3))
    capital = total(wealth,pop)
    rows = []
    def add(name,unit,value,year,digits):
        rows.append(("MIWAG",scenario,country,name,unit,year,round(float(value),digits)))
    for year in YEARS:
        y = grid.years.index(year)
        add("MAT|INC|HHY","EUR_2020/yr",avg_income[y]*econ.scale,year,1)
        add("MAT|INC|HHY_VER","Ratio",income_ratio(disposable[17:,y],pop[17:,y]),year,4)
        add("MAT|INC|HHW","EUR_2020/yr",median(wealth[17:,y],pop[17:,y])*econ.scale,year,1)
        add("MAT|JOB|EMP","Rate",employment[y],year,4)
        add("MAT|JOB|WAG_DEP","Ratio",low_pay(homes.pay[24:64,y]*econ.scale,
                                              homes.employed[24:64,y]*pop[24:64,y]),year,4)
        add("QLL|HEA|LEB","Years",life[y],year,1)
        add("QLL|HEA|MAD","Years (at age 45)",avg_mode[45,y],year,1)
        add("COM|WLB|OFF","Hours",off[y],year,2)
        add("FUT|HUM|MOR","deaths per 1000 live births",infant[y],year,4)
        add("FUT|ECN|FIN",MONEY,capital[y]*econ.scale/1e9,year,4)
    return frame(rows,"Indicator")
