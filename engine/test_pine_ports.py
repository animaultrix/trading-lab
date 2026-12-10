import unittest
from datetime import date,timedelta

from .backtest import Costs
from .data import Candle
from .orders import simulate_orders
from .pine_trend import bands, moving_average
from .strategies import DEFAULTS, PLUGINS, advanced_factory, specs_for, validate_strategy_parameter


def bars(prices):
    day = date(2020,1,1)
    return [Candle(day+timedelta(days=i),p,p+1,p-1,p,100) for i,p in enumerate(prices)]


class PinePorts(unittest.TestCase):
    def test_pine_averages(self):
        examples = {"SMA":[None,None,2,3], "EMA":[1,1.5,2.25,3.125],
                    "RMA":[None,None,2,8/3], "WMA":[None,None,14/6,20/6]}
        for method,expected in examples.items():
            update = moving_average(3,method)
            for value,result in zip(expected,map(update,[1,2,3,4])):
                if value is None:
                    self.assertIsNone(result)
                else:
                    self.assertAlmostEqual(result,value)

    def test_port_defaults_and_causal_prefix(self):
        data = bars([100+i%30*2 if i%60 < 30 else 160-i%30*2 for i in range(250)])
        for name in ("pine_gold@1.0.0","pine_adaptive@1.0.0","pine_donchian@1.0.0"):
            with self.subTest(name=name):
                params = DEFAULTS[name]
                for key,value in params.items():
                    validate_strategy_parameter(name,key,value)
                    for candidate in specs_for(name)[key].get("optimization",[]):
                        validate_strategy_parameter(name,key,candidate)
                args = (data,advanced_factory(name),params,60)
                full = simulate_orders(*args,250,10000,Costs(),market="short_sim")
                partial = simulate_orders(*args,150,10000,Costs(),market="short_sim")
                self.assertEqual(full[1][:90],partial[1])
                self.assertEqual([o for o in full[2] if o[0] < data[150].day],partial[2])
                for visual in PLUGINS[name].visuals(data,params):
                    self.assertEqual(len(visual["values"]),len(data))

    def test_gold_switches_using_previous_band(self):
        params = dict(DEFAULTS["pine_gold@1.0.0"],periodo=1,multiplicador=1)
        result = [bands_row[3] for bands_row in map(bands(params,adaptive=False),bars([10,7,12]))]
        self.assertEqual(result,[0,-1,1])
