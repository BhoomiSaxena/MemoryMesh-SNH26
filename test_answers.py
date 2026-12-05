import unittest
from engine import Mesh
from answers import answer,summarize
class AnswersTest(unittest.TestCase):
    def setUp(self):
        self.m=Mesh(':memory:')
        for v,c,w in [('Python 3.12','production',.95),('Python 3.11','production',.6),('Python 3.9','staging',.9)]: self.m.add('Server A','runtime',v,c,'2026-12-02',v,w)
    def test_conflict(self):
        state,groups=answer(self.m,'What Python version does Server A use in production?','','2026-12-02'); self.assertEqual(state,'ok'); self.assertEqual(len(groups[0]),2); self.assertTrue(summarize(groups[0])[0].startswith('Disputed'))
    def test_context(self):
        _,groups=answer(self.m,'Server A runtime in staging','','2026-12-02'); self.assertEqual(groups[0][0]['value'],'Python 3.9')
    def test_unknown(self): self.assertEqual(answer(self.m,'Server B runtime','','2026-12-02')[0],'clarify')
    def test_date(self): self.assertEqual(answer(self.m,'Server A runtime','','2026-12-01')[0],'missing')
    def test_empty(self): self.assertEqual(answer(self.m,'','','2026-12-02')[0],'empty')
