import unittest
from benchmark import evaluate
class TestBenchmark(unittest.TestCase):
    def test_scenarios(self):
        rows=evaluate()
        self.assertEqual(len(rows),7)
        self.assertTrue(all(r['memorymesh'] for r in rows))
        self.assertEqual(sum(r['append_only'] for r in rows),1)
