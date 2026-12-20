import json, unittest
from pathlib import Path
from model import valuation,sensitivity
A=json.loads((Path(__file__).parent/"data/company.json").read_text())
class TestDCF(unittest.TestCase):
    def test_years(self): self.assertEqual(len(valuation(A)["forecast"]),5)
    def test_cash_flow_identity(self):
        x=valuation(A)["forecast"][0]
        self.assertAlmostEqual(x["fcff"],x["nopat"]+x["da"]-x["capex"]-x["delta_nwc"])
        self.assertAlmostEqual(x["revenue"],1100)
    def test_equity_bridge(self):
        x=valuation(A);self.assertAlmostEqual(x["equity_value"],x["enterprise_value"]+150-250)
    def test_discount_rate(self): self.assertGreater(valuation(A,wacc=.10)["per_share"],valuation(A,wacc=.12)["per_share"])
    def test_scenarios(self): self.assertLess(valuation(A,"Bear")["per_share"],valuation(A)["per_share"]);self.assertLess(valuation(A)["per_share"],valuation(A,"Bull")["per_share"])
    def test_invalid_terminal(self):
        with self.assertRaises(ValueError): valuation(A,wacc=.03,g=.03)
    def test_sensitivity_base(self):
        w,g,grid=sensitivity(A,"Base",.11,.03)
        self.assertAlmostEqual(grid[2][2],valuation(A)["per_share"])
    def test_shares(self):
        with self.assertRaises(ValueError): valuation(dict(A,shares_cr=0))
if __name__=="__main__":unittest.main()
