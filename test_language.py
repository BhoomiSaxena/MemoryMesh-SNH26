import unittest
from language import extract,evidence_weight,expand_query
from engine import Mesh
class TestLanguage(unittest.TestCase):
 def test_migration(self):
  d=extract('Server A migrated from Python 3.10 to Python 3.12 in production on December 2, 2026, according to deployment report')
  self.assertEqual((d['entity'],d['predicate'],d['value'],d['context'],d['start'],d['source']),('Server A','runtime','Python 3.12','production','2026-12-02','deployment report'))
  m=Mesh(':memory:');m.add('Server A','runtime','Python 3.10','production','2026-12-01','inventory',.8)
  self.assertEqual(m.add(d['entity'],d['predicate'],d['value'],d['context'],d['start'],d['source'],evidence_weight('verified record',True,True))[0],'replace')
 def test_missing(self):
  d=extract('Server A uses Python 3.12','2026-12-02');self.assertFalse(d['date_explicit']);self.assertEqual(d['source'],'');self.assertEqual(d['context'],'')
 def test_unsupported(self):
  with self.assertRaises(ValueError): extract('maybe something changed')
 def test_weights(self):
  self.assertLess(evidence_weight('unverified claim',True,True),evidence_weight('verified record',True,True))
 def test_query(self): self.assertIn('runtime',expand_query('version'))
