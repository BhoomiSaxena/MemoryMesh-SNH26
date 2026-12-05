import unittest
from cloud_storage import CloudStore, CloudError, mutate, key_id
from engine import Mesh
class Fake(CloudStore):
    def __init__(self): self.rows={}
    def request(self,method,query='',body=None):
        if method=='POST': self.rows[body['id']]=body.copy(); return [body]
        ident=query.split('id=eq.')[1].split('&')[0]; row=self.rows.get(ident)
        if not row: return []
        if method=='GET': return [row.copy()]
        if row['revision']!=int(query.split('revision=eq.')[1]): return []
        row.update(body); return [row.copy()]
class CloudTests(unittest.TestCase):
    def test_roundtrip(self):
        c=Fake(); k,m,r=c.create(); m.add('A','price','10','retail','2026-12-01','notice',.9); c.save(k,m,r); n,r=c.load(k); self.assertEqual(n.facts(),m.facts()); self.assertEqual(n.events(),m.events()); self.assertEqual(r,1)
    def test_isolation(self):
        c=Fake(); k,m,r=c.create(); k2,n,r2=c.create(); self.assertNotEqual(k,k2); m.add('A','price','10','retail','2026-12-01','notice',.9); c.save(k,m,r); self.assertEqual(c.load(k2)[0].facts(),[])
    def test_conflict_rollback(self):
        c=Fake(); k,m,r=c.create(); c.save(k,m,r); before=m.facts();
        with self.assertRaises(CloudError): mutate(m,lambda:m.add('A','price','10','retail','2026-12-01','notice',.9),lambda:c.save(k,m,r))
        self.assertEqual(m.facts(),before); self.assertEqual(m.events(),[])
    def test_invalid_key(self):
        with self.assertRaises(CloudError): key_id('guess')
