import unittest
from engine import Mesh
class TestMesh(unittest.TestCase):
 def test_flow(self):
  m=Mesh(':memory:'); _,i=m.add('A','runtime','3.10','prod','2026-12-01','inventory',.8)
  _,j=m.add('A','package','legacy','prod','2026-12-01','test',.8,[i])
  self.assertEqual(m.add('A','runtime','3.12','prod','2026-12-02','migration',.9)[0],'replace')
  self.assertEqual(m.facts()[1]['status'],'review')
  self.assertEqual(m.retrieve('runtime','prod','2026-12-01')[0]['value'],'3.10')
  self.assertEqual(m.add('A','runtime','3.12','prod','2026-12-02','second',.9)[0],'modify')
  self.assertEqual(m.add('A','runtime','3.11','prod','2026-12-02','rumor',.1)[0],'reject')
  self.assertEqual(m.add('A','runtime','3.9','staging','2026-12-02','inventory',.8)[0],'coexist')
  self.assertEqual(m.add('A','runtime','3.11','prod','2026-12-02','report',.7)[0],'coexist')
  self.assertTrue(any(r['status']=='conflict' for r in m.retrieve('runtime','prod','2026-12-02')))
if __name__=='__main__': unittest.main()
