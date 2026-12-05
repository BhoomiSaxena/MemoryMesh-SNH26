import unittest
from engine import Mesh
from impact import impact, conflicts
class TestImpact(unittest.TestCase):
 def test_transitive(self):
  m=Mesh(':memory:'); _,a=m.add('A','runtime','old','prod','2026-12-01','log',.8); _,b=m.add('A','package','legacy','prod','2026-12-01','test',.8,[a]); _,c=m.add('A','release','ready','prod','2026-12-01','report',.8,[b]); before=m.facts(); self.assertEqual(impact(before,a)[1]['depth'],2); self.assertEqual(m.facts(),before); m.add('A','runtime','new','prod','2026-12-02','log',.9); self.assertEqual([r['status'] for r in m.facts()[1:3]],['review','review'])
 def test_temporal_pairs(self):
  m=Mesh(':memory:'); m.add('A','runtime','old','prod','2026-12-01','log',.8); m.add('A','runtime','new','prod','2026-12-02','log',.9); m.add('A','runtime','other','prod','2026-12-02','report',.7); self.assertEqual(len(conflicts(m.facts(),'2026-12-01')),0); self.assertEqual(len(conflicts(m.facts(),'2026-12-02')),1)
