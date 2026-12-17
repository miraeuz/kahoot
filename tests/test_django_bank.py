import json,pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import judge
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class DjangoBank(unittest.TestCase):
 def test_counts(self):
  q=[x for x in bank['questions'] if x['sectionId']==13]
  p=[x for x in bank['problems'] if x['sectionId']==13]
  self.assertEqual(len(q),288)
  self.assertEqual(len(p),27)
  self.assertEqual(sum(len(x['tests']) for x in p),81)
  for key in ('topics','sections','questions','problems'):
   self.assertEqual(len(bank[key]),len({x['id'] for x in bank[key]}))
  for t in range(122,131):
   self.assertEqual(sum(x['topic']==t for x in p),3)
   self.assertEqual(len({x['family'] for x in q if x['topic']==t}),16)
   for k in ('tf','multi','output','missing'):
    self.assertEqual(sum(x['topic']==t and x['kind']==k for x in q),8)
 def test_questions(self):
  q=[x for x in bank['questions'] if x['sectionId']==13]
  for x in q:
   if x['kind'] not in ('output','missing'):continue
   with self.subTest(question=x['id']):
    out=next(y for y in q if y['family']==x['family'] and y['kind']=='output')
    code=x['code'].replace('___',x['answer'],1) if x['kind']=='missing' else x['code']
    self.assertEqual(judge.Runner('').run(code),out['answer'])
 def test_coding(self):
  for p in bank['problems']:
   if p['sectionId']==13:
    with self.subTest(problem=p['id']):
     self.assertTrue(judge.check(p['solution'],p)['passed'])
 def test_import_boundaries(self):
  for c in ['import django','from django.conf import settings','import sqlite3','import subprocess','import os','import socket','open("settings.py")']:
   with self.subTest(code=c),self.assertRaises(judge.Invalid):
    judge.Runner('').run(c)
if __name__=='__main__':unittest.main()
