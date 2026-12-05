"""Prepare AUT inputs and execute the model independently of its interface."""

from dataclasses import dataclass

import numpy as np

from .shared.io import load_aut
from .shared.demo import prepare as prepare_demo
from .shared.econ import prepare as prepare_econ
from .shared.econ_load import load_aut as load_econ
from .shared.types import Demo, Economy
from .households.load import load as load_prefs
from .households.params import prepare as prepare_params
from .households.types import Params
from .households.health import progress
from .households.choices import pollution
from .households.life_types import Conditions
from .government import load, rates, pensions, taxes, transfers
from .government.types import Rates, Pensions, LaborTax, Income
from .exchange.load import load as load_remes
from .exchange.remes import prepare as prepare_remes
from .exchange.types import Exchange


@dataclass(frozen=True)
class Setup:
    """Run preparation results; components receive only their relevant fields."""

    demo: Demo
    economy: Economy
    params: Params
    rates: Rates
    pensions: Pensions
    taxes: LaborTax
    income: Income
    exchange: Exchange
    conditions: Conditions


def prepare_aut(data="data"):
    source = load_aut(data)
    demo = prepare_demo(source.model)
    economy = prepare_econ(source.model,demo,load_econ(data))
    econ, homes = economy.econ, economy.homes
    params = prepare_params(load_prefs(data),demo,econ.params)
    tax_rates = rates.tax()
    pension = pensions.prepare(demo,econ,homes,rates.pension())
    labor_tax = taxes.prepare(load.load(data),demo,homes,pension)
    zero = np.zeros(demo.grid.cohort)
    income = transfers.income(params,demo,econ,homes,pension,tax_rates,labor_tax,
                              zero,zero,zero,zero)
    exchange = prepare_remes(load_remes(data),demo.grid,params.goods.names,
                             params.energy.names,tax_rates.vat)
    medical = progress(params.medical,demo.grid)
    conditions = Conditions(
        economy.gov.health_c,pollution(exchange.pollutants["PM25"].cohort),
        medical.cohort,demo.adults_c,homes.rate_c * (1 - tax_rates.capital),
        income.disposable.cohort,homes.employed_c,exchange.prices.goods,
        exchange.prices.energy,exchange.prices.travel,exchange.prices.health,
    )
    return Setup(demo,economy,params,tax_rates,pension,labor_tax,income,exchange,conditions)


def solve_aut(data="data",max_iter=20,tol=.5,progress=None):
    from .equilibrium.model import solve
    return solve(prepare_aut(data),max_iter,tol,progress)
