import pathlib,json,unittest,contextlib,io,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import judge
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class OOPBank(unittest.TestCase):
 def test_answers(self):
  questions=[q for q in bank['questions'] if q.get('origin')=='academy-oop-adapted']
  self.assertEqual(len(questions),416)
  output={q['family']:q['answer'] for q in questions if q['kind']=='output'}
  for q in questions:
   if q['kind']=='tf' and not q['code']:continue
   with self.subTest(q=q['id']):
    code=q['code'].replace('___',q['answer'],1) if q['kind']=='missing' else q['code']
    f=io.StringIO()
    with contextlib.redirect_stdout(f):exec(compile(code,q['id'],'exec'),{})
    actual=f.getvalue().removesuffix('\n')
    if q['topic'] not in (76,77,78):self.assertEqual(judge.Runner('').run(code),actual)
    if q['kind'] in ('output','missing'):self.assertEqual(actual,output[q['family']])
    elif q['kind']=='multi':self.assertEqual(q['answer'],[f'{i+1}-qator: '+json.dumps(line,ensure_ascii=False) for i,line in enumerate(actual.split('\n'))])
    else:
     claim=json.loads(q['prompt'].split('chiqaradi: ',1)[1].rsplit('. Rostmi?',1)[0]);self.assertEqual(q['answer'],'Rost' if actual==claim else 'Yolg‘on')
 def test_bounds(self):
  for code in ['class X:\n def f(self): return self.__class__\nX().f()', 'class X:\n def f(self): return self.f()\nX().f()', 'class X(list): pass','from os import system','class X:\n def __getattribute__(self,n): pass']:
   with self.subTest(code=code),self.assertRaises(judge.Invalid):judge.Runner('').run(code)
 def test_abstract(self):
  with self.assertRaises(TypeError):judge.Runner('').run('from abc import ABC,abstractmethod\nclass A(ABC):\n @abstractmethod\n def f(self): pass\nA()')
if __name__=='__main__':unittest.main()
