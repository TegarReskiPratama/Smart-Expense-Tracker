import tempfile
import unittest
from pathlib import Path
from src.storage import ExpenseStore, to_cents, summarize

class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.store=ExpenseStore(Path(self.tmp.name)/"test.db")
    def tearDown(self): self.tmp.cleanup()
    def test_cents(self): self.assertEqual(to_cents("12.34"),1234)
    def test_invalid(self):
        for v in ["-1","0","NaN","2.001","abc","Infinity"]:
            with self.subTest(v=v), self.assertRaises(ValueError): to_cents(v)
    def test_add(self):
        i=self.store.add("2026-12-01","Food",10,"lunch")
        self.assertEqual(self.store.list()[0]["id"],i)
    def test_category(self):
        with self.assertRaises(ValueError): self.store.add("2026-12-01","invalid",10)
    def test_date(self):
        with self.assertRaises(ValueError): self.store.add("2026-02-30","Food",10)
    def test_update(self):
        i=self.store.add("2026-12-01","Food",10)
        self.assertTrue(self.store.update(i,"2026-12-02","Health","11.90"))
        self.assertEqual(self.store.list()[0]["amount_cents"],1190)
    def test_delete(self):
        i=self.store.add("2026-12-01","Food",10)
        self.assertTrue(self.store.delete(i)); self.assertEqual(self.store.list(),[])
    def test_filter(self):
        self.store.add("2026-12-01","Food",10)
        self.store.add("2026-12-03","Health",20)
        self.assertEqual(len(self.store.list("2026-12-02","2026-12-31")),1)
        self.assertEqual(len(self.store.list(category="Food")),1)
    def test_summary(self):
        self.store.add("2026-12-01","Food","10.10"); self.store.add("2026-12-03","Food","20.20")
        self.assertEqual(summarize(self.store.list())["total_cents"],3030)
    def test_persistence(self):
        self.store.add("2026-12-01","Food",10)
        self.assertEqual(len(ExpenseStore(self.store.path).list()),1)
    def test_empty_summary(self): self.assertEqual(summarize([])["total_cents"],0)
    def test_invalid_range(self):
        with self.assertRaises(ValueError): self.store.list("2026-12-02","2026-12-01")

if __name__=="__main__": unittest.main()
