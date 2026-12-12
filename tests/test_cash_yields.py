import datetime as dt
import unittest
from cash_yields import validate_yields, yield_messages

class CashYieldsTests(unittest.TestCase):
    def row(self):
        return dict(provider="Example",product="Savings",category="HYSA",rate_pct=4.5,
                    rate_type="APY",as_of="2026-12-12",term="Variable",minimum="$0",
                    liquidity="Withdraw subject to terms",protection="FDIC subject to limits",
                    conditions="No monthly fee",tax="Federal income tax",
                    source_url="https://example.org/rates",apply_url="https://example.org/apply")
    def test_valid_and_dedupe(self):
        x=self.row()
        self.assertEqual(validate_yields([x,x],dt.date(2026,12,12)),[x])
    def test_stale_and_future(self):
        x=self.row()
        self.assertEqual(validate_yields([x],dt.date(2026,12,21)),[])
        with self.assertRaises(ValueError): validate_yields([x],dt.date(2026,12,11))
    def test_rate_basis_and_urls(self):
        for key,value in [("rate_type","investment rate"),("rate_pct",True),("apply_url","http://example.org")]:
            x=self.row();x[key]=value
            with self.assertRaises(ValueError): validate_yields([x],dt.date(2026,12,12))
    def test_message(self):
        msg=yield_messages({"date":"2026-12-12","cash_yields":[self.row()]},dt.date(2026,12,12))[0]
        self.assertIn("4.500% APY",msg)
        self.assertIn("https://example.org/apply",msg)
        self.assertNotIn("bonus",msg)
    def test_old_snapshot(self):
        self.assertEqual(yield_messages({"date":"2026-12-12"},dt.date(2026,12,12)),[])
