import unittest,tempfile,json
from pathlib import Path
from engine import Mesh
from storage import export,restore
from semantic import search
class StorageTests(unittest.TestCase):
    def test_restart_and_backup(self):
        with tempfile.TemporaryDirectory() as d:
            p=str(Path(d)/'test.db'); m=Mesh(p); m.add('Server A','runtime','Python 3.12','production','2026-12-02','report',.9); m.db.close(); m=Mesh(p)
            n=Mesh(':memory:'); restore(n,export(m)); self.assertEqual(m.facts(),n.facts()); self.assertEqual(m.events(),n.events()); m.db.close(); n.db.close()
    def test_invalid(self):
        m=Mesh(':memory:'); self.assertRaises(ValueError,restore,m,b'{}'); self.assertEqual(m.facts(),[])
    def test_search(self):
        m=Mesh(':memory:'); m.add('Server A','runtime','Python 3.12','production','2026-12-02','report',.9); self.assertEqual(search(m,'pythn','production','2026-12-02')[0]['value'],'Python 3.12'); self.assertEqual(search(m,'python','staging','2026-12-02'),[])
