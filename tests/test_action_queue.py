import datetime as dt
import unittest
from action_queue import reconcile,validate_actions,action_messages

class QueueTests(unittest.TestCase):
    def setUp(self):
        self.today=dt.date(2026,12,13)
        self.x=dict(id="test-offer",module="expenses",title="Compare plans",priority="P1",status="ready",value="USD 120/year conditional",effort="20 min",risk="Check coverage",evidence="Public terms",action="Compare equivalent plan",investigate="Confirm fees",next_check="2026-12-20",deadline=None,as_of="2026-12-13",source_url="https://example.org/offer")
    def test_new_and_omission(self):
        rows=reconcile([self.x],[],self.today)
        self.assertEqual(rows[0]["change"],"NEW")
        rows=reconcile([],rows,self.today)
        self.assertEqual(rows[0]["status"],"investigate")
        self.assertEqual(rows[0]["change"],"NEEDS RECHECK")
    def test_expired_ready(self):
        self.x["deadline"]="2026-12-12"
        with self.assertRaises(ValueError): validate_actions([self.x],self.today)
    def test_message(self):
        rows=reconcile([self.x],[],self.today)
        text=action_messages({"date":str(self.today),"action_queue":rows},self.today)[0]
        self.assertIn("Next review: 2026-12-20",text)
        self.assertIn("https://example.org/offer",text)
        self.assertIn("Investigate: Confirm fees",text)
