import datetime as dt, sys, unittest
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools"))
import check_post, ledger, wordpress_inventory as wi

GOOD = dict(title="T", date="2027-01-04", time="08:30", kind="Post", pillar="P", review="standard",
            link="https://example.com/a", body="The state spent 5 rupees on a very small and careful thing. https://example.com/a #One")
DAY = dt.date(2027, 1, 4)

class Gate(unittest.TestCase):
    def test_good(self): self.assertEqual(check_post.check(GOOD), [])
    def test_length(self): self.assertTrue(check_post.check({**GOOD, "body": GOOD["body"] + "x" * 3000}))
    def test_product_management_blocked(self): self.assertTrue(check_post.check({**GOOD, "body": GOOD["body"] + " Product Management"}))
    def test_figures_need_source(self): self.assertTrue(check_post.check({**GOOD, "link": "", "body": "It rose 40%."}))
    def test_hashtags(self): self.assertTrue(check_post.check({**GOOD, "body": GOOD["body"] + " #a #b #c"}))

class Ledger(unittest.TestCase):
    def setUp(self): self.con = ledger.connect(":memory:"); ledger.record(self.con, GOOD, "u1", DAY)
    def test_same_text_blocked(self):
        with self.assertRaises(ValueError): ledger.record(self.con, {**GOOD, "link": ""}, "u2", DAY)
    def test_same_link_blocked_then_allowed(self):
        other = {**GOOD, "body": "Completely different words about farmers, forests, roads and rain in the hills."}
        self.assertTrue(ledger.find_duplicate(self.con, other, DAY + dt.timedelta(30)))
        self.assertIsNone(ledger.find_duplicate(self.con, other, DAY + dt.timedelta(120)))
        self.assertIsNone(ledger.find_duplicate(self.con, {**other, "kind": "LinkedIn article"}, DAY))

class Inventory(unittest.TestCase):
    def test_old_notes_not_featured(self):
        p = dict(ID=1, title="Hi", date="2013-04-15T00:00:00", URL="u", content="<p>Hii</p>", excerpt="", categories={}, tags={})
        self.assertEqual(wi.row(p)["linkedin_potential"], "None")

if __name__ == "__main__": unittest.main()
