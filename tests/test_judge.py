import sys,json,pathlib,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import judge
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class TestJudge(unittest.TestCase):
 def test_reference(self):
  self.assertEqual(len(bank['problems']),268)
  for p in bank['problems']:
   with self.subTest(p=p['id']):self.assertTrue(judge.check(p['solution'],p)['passed'])
 def test_restrictions(self):
  p=bank['problems'][0]
  for c in ['import os','open("/etc/passwd")','print((1).__class__)','while True: pass','print("x"*1000000000)','print(2**1000000000)','__import__("os")','print(f"{1:999999999}")','print(pow(2,3,4))','print(1<<1000000000)','for i in range(1000000000): pass','while True:\n pass','import subprocess','def f():\n return f()\nf()']:
   with self.subTest(c=c):self.assertFalse(judge.check(c,p)['passed'])
 def test_exact(self):
  p=bank['problems'][1];self.assertFalse(judge.check('print("A/B/C")',p)['passed']);self.assertTrue(judge.check('print("A/B/C")',p,True)['passed'])
 def test_comment(self):self.assertFalse(judge.check('ism=input()\nprint("Salom,",ism)',bank['problems'][3])['passed'])
if __name__=='__main__':unittest.main()
