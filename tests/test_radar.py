import datetime as dt
import unittest
from radar import economics, validate, source, FIELDS, notification_messages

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

    def test_notification_official_link_and_terms(self):
        x=self.offer()
        x.update(net=400,qualification="Qualifying payroll",fee_waiver="No monthly fee")
        data={"date":"2026-12-12","offers":[x]}
        message=notification_messages(data,today=dt.date(2026,12,12))[0]
        self.assertIn("Apply / details: https://example.org/terms",message)
        self.assertIn("Qualifying payroll",message)
        self.assertNotIn("github.com",message)
        self.assertNotIn("IMPORTED",message)
    def test_notification_expired_and_long(self):
        x=self.offer()
        x.update(net=400,qualification="Q"*1200,fee_waiver="F"*1200,
                 source_url="https://example.org/"+"a"*1100)
        data={"date":"2026-12-12","offers":[x.copy() for _ in range(10)]}
        messages=notification_messages(data,today=dt.date(2026,12,12))
        self.assertTrue(all(len(m)<=3700 for m in messages))
        self.assertEqual(sum(m.count(x["source_url"]) for m in messages),10)
        self.assertEqual(notification_messages(data,expiry=True,today=dt.date(2027,1,2)),[])

if __name__=="__main__": unittest.main()
