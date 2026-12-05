import unittest,json
from engine import Mesh
from storage import export,restore
class FinalTests(unittest.TestCase):
    def test_session_isolation(self):
        a,b=Mesh(':memory:'),Mesh(':memory:')
        a.add('A','runtime','Python','prod','2026-12-02','demo',.8)
        self.assertEqual(b.facts(),[])
        self.assertTrue(a.db.serialize())
        restore(b,export(a)); self.assertEqual(a.facts(),b.facts())
        a.db.close(); b.db.close()
    def test_restore_nonempty(self):
        a=Mesh(':memory:'); a.add('A','runtime','Python','prod','2026-12-02','demo',.8)
        before=export(a); self.assertRaises(ValueError,restore,a,before); self.assertEqual(before,export(a)); a.db.close()
    def test_malformed_event(self):
        a=Mesh(':memory:'); self.assertRaises(ValueError,restore,a,json.dumps({'version':1,'facts':[],'events':[None]})); self.assertEqual(a.facts(),[]); a.db.close()
