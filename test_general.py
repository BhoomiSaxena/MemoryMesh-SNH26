import unittest
from language import extract
from answers import answer
from engine import Mesh
class GeneralTests(unittest.TestCase):
 def test_patterns(self):
  for sentence,expected in [('The DBMS exam is scheduled for December 5, 2026, according to the university notice.',('DBMS exam','exam date','December 5, 2026')),('Company A moved its headquarters from Delhi to Noida on December 2, 2026, according to the official announcement.',('Company A','headquarters','Noida')),('The price of Laptop A changed from Rs 50000 to Rs 45000 on December 2, 2026, according to the price list.',('Laptop A','price','Rs 45000')),('Rahul prefers coffee over tea.',('Rahul','preference','coffee'))]:
   d=extract(sentence,'2026-12-01'); self.assertEqual(tuple(d[k] for k in ('entity','predicate','value')),expected)
 def test_update(self):
  m=Mesh(':memory:')
  for text,day in [('The DBMS exam is scheduled for December 5, 2026','2026-12-01'),('The DBMS exam has been postponed to December 8, 2026','2026-12-02')]:
   d=extract(text,day); self.assertFalse(d['date_explicit']); m.add(d['entity'],d['predicate'],d['value'],'education',day,'notice',.9)
  for day,value in [('2026-12-01','December 5, 2026'),('2026-12-02','December 8, 2026')]:
   state,groups=answer(m,'When is the DBMS exam?','education',day); self.assertEqual(state,'ok'); self.assertEqual(groups[0][0]['value'],value)
