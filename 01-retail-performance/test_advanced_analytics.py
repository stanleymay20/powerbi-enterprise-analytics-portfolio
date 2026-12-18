import tempfile
import unittest
from pathlib import Path
import pandas as pd
from advanced_analytics import analyse

class RetailAnalyticsTests(unittest.TestCase):
    def test_known_baskets_and_exclusions(self):
        rows=[]
        for i in range(20):
            for sku in (["12345","23456"] if i<10 else ["12345"]):
                rows.append([str(i),sku,"2011-01-03",1,2,100+i])
        rows += [["C999","12345","2011-01-03",1,999,100],
                 ["999","12345","2011-01-03",-1,999,100]]
        raw=pd.DataFrame(rows,columns=["Invoice","StockCode","InvoiceDate","Quantity","Price","Customer ID"])
        with tempfile.TemporaryDirectory() as tmp:
            analyse(raw,tmp)
            p=Path(tmp)
            coverage=pd.read_csv(p/"coverage.csv").iloc[0]
            self.assertEqual(coverage.positive_lines,30)
            self.assertEqual(coverage.basket_denominator,20)
            rules=pd.read_csv(p/"basket_rules.csv",dtype={"antecedent":str,"consequent":str})
            rule=rules[(rules.antecedent=="12345") & (rules.consequent=="23456")].iloc[0]
            self.assertAlmostEqual(rule.support,.5)
            self.assertAlmostEqual(rule.confidence,.5)
            self.assertAlmostEqual(rule.lift,1)
            segments=pd.read_csv(p/"rfm_segments.csv")
            self.assertEqual(segments.customers.sum(),20)
            self.assertAlmostEqual(segments.positive_sales.sum(),60)

    def test_forecast_uses_only_prior_weeks(self):
        raw=pd.DataFrame([[str(i),"12345",date,1,i+1,100] for i,date in enumerate(pd.date_range("2011-01-03",periods=70))],columns=["Invoice","StockCode","InvoiceDate","Quantity","Price","Customer ID"])
        with tempfile.TemporaryDirectory() as tmp:
            analyse(raw,tmp)
            b=pd.read_csv(Path(tmp)/"weekly_backtest.csv")
            self.assertGreater(len(b),0)
            self.assertAlmostEqual(b.iloc[0].actual,sum(range(29,36)))
            self.assertAlmostEqual(b.iloc[0].naive,sum(range(22,29)))
            self.assertAlmostEqual(b.iloc[0].mean4,sum(range(1,29))/4)

if __name__=="__main__":
    unittest.main()
