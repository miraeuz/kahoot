import pathlib,json,unittest,contextlib,io,sys,types
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import judge
import unittest.mock
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class ModulesBank(unittest.TestCase):
 def test_answers(self):
  questions=[q for q in bank['questions'] if q.get('origin')=='academy-modules-adapted']
  self.assertEqual(len(questions),192)
  output={q['family']:q['answer'] for q in questions if q['kind']=='output'}
  for q in questions:
   if q['kind']=='tf' and not q['code']:continue
   with self.subTest(q=q['id']):
    code=q['code'].replace('___',q['answer'],1) if q['kind']=='missing' else q['code']
    f=io.StringIO()
    package=types.ModuleType('arena_demo');package.__path__=[]
    catalog=types.ModuleType('arena_demo.catalog');catalog.PRICE=7;package.catalog=catalog
    with unittest.mock.patch.dict(sys.modules,{'arena_demo':package,'arena_demo.catalog':catalog}):
     with contextlib.redirect_stdout(f):exec(compile(code,q['id'],'exec'),{'__name__':'__main__','__package__':'arena_demo'})
    actual=f.getvalue().removesuffix('\n')
    if q['topic'] not in (82,83):self.assertEqual(judge.Runner('').run(code),actual)
    if q['kind'] in ('output','missing'):self.assertEqual(actual,output[q['family']])
    elif q['kind']=='multi':self.assertEqual(q['answer'],[f'{i+1}-qator: '+json.dumps(line,ensure_ascii=False) for i,line in enumerate(actual.split('\n'))])
    else:
     claim=json.loads(q['prompt'].split('chiqaradi: ',1)[1].rsplit('. Rostmi?',1)[0]);self.assertEqual(q['answer'],'Rost' if actual==claim else 'Yolg‘on')
 def test_bounds(self):
  for code in ['import sys','import os','from math import __dict__','import math as m\nprint(m.__dict__)','from .catalog import PRICE','class X: pass\nprint(getattr(X(),"__class__"))','print(dir())']:
   with self.subTest(code=code),self.assertRaises(judge.Invalid):judge.Runner('').run(code)
 def test_public_names(self):
  self.assertEqual(judge.Runner('').run('class X:\n a=1\n def f(self): return 2\nx=X()\nx.b=3\nx._private=4\nprint(dir(x))'),"['a', 'b', 'f']")
  self.assertEqual(judge.Runner('').run('import math as m\nprint(m.sqrt(81))\nfrom math import gcd as g\nprint(g(12,18))'),'9.0\n6')
if __name__=='__main__':unittest.main()
