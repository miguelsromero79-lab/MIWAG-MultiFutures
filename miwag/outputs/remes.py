"""Country REMES output rows from fMIWAG2REMES; preserve labels and rounding."""

from .common import YEARS, MONEY, total, frame, household_name, carbon_name


def generate(setup,state,country="AUT",scenario="Reference",model="MIWAG",emissions=True):
    demo,econ,params = setup.demo,setup.economy.econ,setup.params
    costs,hh,gov,na = state.spending,state.households,state.government.totals,state.accounts
    unit = econ.scale / 1e9
    rows = []
    goods = (costs.period.goods * demo.pop[...,None]).sum(axis=(0,2,3))
    energy = (costs.period.energy * demo.pop[...,None]).sum(axis=(0,2,3))
    fg = (costs.footprint.goods * demo.pop[...,None]).sum(axis=(0,2,3))
    fe = (costs.footprint.energy * demo.pop[...,None]).sum(axis=(0,2,3))
    health = total(costs.footprint.health,demo.pop)
    travel = total(costs.footprint.work + costs.footprint.other,demo.pop)
    labor = total(setup.economy.homes.income,demo.pop)
    def add(name,value,year,label=MONEY):
        rows.append((model,scenario,country,name,label,year,round(float(value)*unit,4)))
    for year in YEARS:
        y = demo.grid.years.index(year)
        for names,amounts,carbon in ((params.goods.names,goods,fg),(params.energy.names,energy,fe)):
            for g,name in enumerate(names):
                add(household_name(name),amounts[y,g],year)
                if emissions:
                    add(carbon_name(name),carbon[y,g],year,"million Tonnes")
        add("Consumption|Households|pHEA|Total",hh.health[y],year)
        if emissions:
            add("Output|Emissions|pHEA",health[y],year,"million Tonnes")
        add("Consumption|Households|pTRAN|Total",na.work[y]+na.other[y],year)
        if emissions:
            add("Output|Emissions|pTRAN",travel[y],year,"million Tonnes")
        surplus = setup.rates.vat/(1+setup.rates.vat)*hh.consumption[y]+na.output[y]-hh.consumption[y]-na.spending[y]-na.invest[y]
        add("Consumption|Trade Surplus",surplus,year)
        add("Consumption|Households",hh.consumption[y],year)
        if emissions:
            add("Output|Emissions",hh.footprint[y],year,"million tonnes/yr")
        for name,value in (("Consumption|Government",na.spending[y]),
                           ("Consumption|Government|pHEA",gov.health[y]),
                           ("Consumption|Government|pEDU",gov.edu[y]),
                           ("Consumption|Government|pOTH",gov.other[y]),
                           ("Debt|Government",gov.debt[y]),("Capital|Households",na.wealth[y]),
                           ("Capital|Industry",na.capital[y]),("Consumption|Gross Capital Formation",state.firm.invest[y]),
                           ("Consumption|Net Saving",hh.saving[y]),("Effective labor|Population",labor[y]),
                           ("GDP",na.output[y])):
            add(name,value,year)
    return frame(rows,"Variable")
