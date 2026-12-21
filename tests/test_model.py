import unittest,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from model import npv,irr,terminal_value,forecast,valuation

class TestFinance(unittest.TestCase):
    def test_npv(self): self.assertAlmostEqual(npv(.1,[-100,110]),0)
    def test_irr(self): self.assertAlmostEqual(irr([-100,0,121]),.1)
    def test_negative_irr(self): self.assertAlmostEqual(irr([-100,90]),-.1)
    def test_nonconventional_rejected(self):
        with self.assertRaises(ValueError): irr([-100,230,-132])
    def test_terminal(self): self.assertAlmostEqual(terminal_value(100,.1,.02),1275)
    def test_bad_growth(self):
        with self.assertRaises(ValueError): terminal_value(100,.03,.03)
    def test_forecast(self):
        r,c,p,f=forecast(100,.5,.2,{'growth':[.1,.1],'cfo_margin':.5,'capex_margin':.2})
        np.testing.assert_allclose(f,[33,36.3])
    def test_value_identity(self):
        v=valuation([10,11],.10,.02,1,100)
        self.assertAlmostEqual(v['equity_value_m'],v['pv_forecast_m']+v['pv_terminal_m'])
        self.assertAlmostEqual(v['npv_per_share'],v['value_per_share']-100)
        self.assertAlmostEqual(npv(v['projected_irr'],[-100,10,11+v['terminal_value_m']]),0,places=7)
    def test_monotonic_discount(self): self.assertGreater(valuation([10,11],.08,.02,1,100)['value_per_share'],valuation([10,11],.12,.02,1,100)['value_per_share'])
    def test_negative_rate_guard(self):
        with self.assertRaises(ValueError): npv(-1,[1])
if __name__=='__main__': unittest.main()
