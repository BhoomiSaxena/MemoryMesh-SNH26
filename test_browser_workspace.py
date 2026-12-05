import unittest
from test_cloud_storage import Fake
from cloud_storage import CloudError
import secrets
class BrowserWorkspaceTests(unittest.TestCase):
    def test_reopen(self):
        c=Fake(); k=secrets.token_urlsafe(32); m,r=c.open_browser(k)
        m.add('A','price','10','retail','2026-12-01','notice',.9); c.save(k,m,r)
        n,r=c.open_browser(k); self.assertEqual(n.facts(),m.facts()); self.assertEqual(r,1); self.assertEqual(len(c.rows),1)
    def test_isolated(self):
        c=Fake(); c.open_browser(secrets.token_urlsafe(32)); n,r=c.open_browser(secrets.token_urlsafe(32)); self.assertEqual(n.facts(),[]); self.assertEqual(len(c.rows),2)
    def test_invalid(self):
        with self.assertRaises(CloudError): Fake().open_browser('bad')
