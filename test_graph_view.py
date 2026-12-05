import unittest
from graph_view import display_status,graph_dot
class GraphTests(unittest.TestCase):
    def test_dates(self):
        r={'start':'2026-12-01','end':'2026-12-02','status':'valid'}
        self.assertEqual(display_status(r,'2026-11-30'),'future')
        self.assertEqual(display_status(r,'2026-12-02'),'historical')
    def test_edges(self):
        r={'id':1,'entity':'A','predicate':'runtime','value':'Python','context':'prod','start':'2026-12-01','end':None,'status':'valid','depends':'[]'}
        s=dict(r,id=2,depends='[1]')
        self.assertIn('"1" -> "2"',graph_dot([r,s],'2026-12-02'))
        self.assertNotIn('"1" -> "2"',graph_dot([s],'2026-12-02'))
