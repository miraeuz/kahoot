import json,pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import judge
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class StandardLibraryBank(unittest.TestCase):
 def test_counts_and_ids(self):
  q=[x for x in bank['questions'] if x['sectionId']==10]
  p=[x for x in bank['problems'] if x['sectionId']==10]
  self.assertEqual(len(q),640)
  self.assertEqual(len(p),60)
  self.assertEqual(sum(len(x['tests']) for x in p),180)
  for key in ('questions','problems','topics','sections'):
   self.assertEqual(len(bank[key]),len({x['id'] for x in bank[key]}))
  for t in range(86,106):
   self.assertEqual(sum(x['topic']==t for x in q),32)
   self.assertEqual(sum(x['topic']==t for x in p),3)
   self.assertEqual({x['kind'] for x in q if x['topic']==t},{'tf','multi','output','missing'})
 def test_code_questions(self):
  for t in range(86,106):
   qs=[q for q in bank['questions'] if q['topic']==t]
   out=next(q for q in qs if q['kind']=='output')
   missing=next(q for q in qs if q['kind']=='missing')
   with self.subTest(topic=t):
    self.assertEqual(judge.Runner('').run(out['code']),out['answer'])
    self.assertEqual(judge.Runner('').run(missing['code'].replace('___',missing['answer'],1)),out['answer'])
 def test_coding_tasks(self):
  for p in bank['problems']:
   if p['sectionId']==10:
    with self.subTest(problem=p['id']):
     self.assertTrue(judge.check(p['solution'],p)['passed'])
 def test_restrictions(self):
  for code in ['import pathlib','import subprocess','import pickle','import sqlite3','import smtplib','open("test")']:
   with self.subTest(code=code),self.assertRaises(judge.Invalid):
    judge.Runner('').run(code)
if __name__=='__main__':unittest.main()
