import datetime as dt
import unittest
from radar import economics, validate, source, FIELDS

class RadarTests(unittest.TestCase):
    def offer(self):
        x={k:"test" for k,v in FIELDS.items() if v["type"]=="string"}
        x.update({k:0 for k,v in FIELDS.items() if v["type"]=="number"})
        x.update(provider="Example",offer="Checking",category="checking",gross=400,
                 locked_capital=10000,hold_days=90,deadline="2027-01-01",
                 source_url="https://example.org/terms")
        return x
    def test_economics(self):
        cost,net,annual=economics(self.offer(),3)
        self.assertAlmostEqual(cost,73.97,places=2)
        self.assertAlmostEqual(net,326.03,places=2)
        self.assertAlmostEqual(annual,13.22,places=2)
    def test_payroll_not_locked(self):
        x=self.offer(); x["locked_capital"]=0
        self.assertEqual(economics(x,3),(0,400,None))
    def test_expired_and_unverified(self):
        x=self.offer(); d=dt.date(2026,12,12)
        self.assertEqual(validate({"offers":[x]},set(),3,d),[])
        self.assertEqual(validate({"offers":[x]}, {source(x["source_url"])},3,dt.date(2027,1,2)),[])
    def test_dedupe(self):
        x=self.offer()
        self.assertEqual(len(validate({"offers":[x,x]},{source(x["source_url"])},3,dt.date(2026,12,12))),1)
    def test_reject_unsafe_url(self):
        for url in ["http://example.org","https://user:pass@example.org","javascript:alert(1)"]:
            with self.assertRaises(ValueError): source(url)
if __name__=="__main__": unittest.main()
