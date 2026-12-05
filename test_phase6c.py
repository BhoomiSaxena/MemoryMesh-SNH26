import unittest
from engine import Mesh
from graph_view import graph_dot
class Phase6CTests(unittest.TestCase):
 def test_duplicate_during_conflict(self):
  m=Mesh(':memory:'); args=('A','runtime','3.12','prod','2026-12-02'); _,i=m.add(*args,'log',.95); m.add('A','runtime','3.11','prod','2026-12-02','report',.6)
  self.assertEqual(m.add(*args,'log',.6),('modify',i)); self.assertEqual(len(m.facts()),2); self.assertEqual(m.facts()[0]['confidence'],.95); self.assertEqual(m.facts()[0]['status'],'conflict')
  self.assertEqual(m.add(*args,'second log',.8),('modify',i)); self.assertIn('second log',m.facts()[0]['source']); self.assertIn('contradicts',graph_dot(m.facts(),'2026-12-02')); self.assertNotIn('\\u00b7',graph_dot(m.facts(),'2026-12-02'))
 def test_consistent_intervals(self):
  m=Mesh(':memory:'); m.add('A','runtime','3.12','prod','2026-12-01','log',.9); m.add('A','runtime','3.12','prod','2026-12-02','report',.8); self.assertTrue(all(r['status']=='valid' for r in m.facts()))
