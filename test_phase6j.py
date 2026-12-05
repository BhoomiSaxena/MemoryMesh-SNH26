import unittest, tempfile
from pathlib import Path
from engine import Mesh
from language import extract
from answers import answer,summarize
class Phase6J(unittest.TestCase):
    def test_official(self):
        m=Mesh(':memory:')
        for sentence,day in [('Server A uses Python 3.10.','2026-12-01'),('Server A migrated to Python 3.12.','2026-12-02')]:
            r=extract(sentence,day); action,_=m.add(r['entity'],r['predicate'],r['value'],'production',day,'test',.9)
        self.assertEqual(action,'replace')
        self.assertEqual(m.retrieve('',asof='2026-12-01')[0]['value'],'Python 3.10')
        self.assertEqual(m.retrieve('',asof='2026-12-02')[0]['value'],'Python 3.12')
    def test_later_conflict(self):
        m=Mesh(':memory:'); _,i=m.add('A','runtime','Python 3.10','prod','2026-12-01','test',.9)
        m.add('A','readiness','yes','prod','2026-12-01','test',.9,[i]); m.add('A','runtime','Python 3.12','prod','2026-12-03','test',.6)
        self.assertEqual({r['status'] for r in m.retrieve('',asof='2026-12-02')},{'valid'})
        self.assertEqual({r['status'] for r in m.retrieve('',asof='2026-12-03')},{'conflict','review'})
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            p=str(Path(d)/'memory.db'); m=Mesh(p); m.add('A','price','10','general','2026-12-01','test',.9); m.db.close(); m=Mesh(p); self.assertEqual(len(m.facts()),1); m.db.close()
    def test_variants(self):
        for verb in ('now uses','upgraded to','switched to','now runs'):
            self.assertEqual(extract('Server A '+verb+' Python 3.12.')['entity'],'Server A')
