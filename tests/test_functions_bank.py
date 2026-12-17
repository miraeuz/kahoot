import pathlib,json,unittest,contextlib,io,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import judge
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class FunctionsBank(unittest.TestCase):
 def test_answers(self):
  questions=[q for q in bank['questions'] if q.get('origin')=='arena-v4-functions']
  self.assertEqual(len(questions),352)
  output={q['family']:q['answer'] for q in questions if q['kind']=='output'}
  for q in questions:
   if q['kind']=='tf' and not q['code']:continue
   with self.subTest(q=q['id']):
    code=q['code'].replace('___',q['answer'],1) if q['kind']=='missing' else q['code']
    f=io.StringIO()
    with contextlib.redirect_stdout(f):exec(compile(code,q['id'],'exec'),{})
    actual=f.getvalue().removesuffix('\n')
    self.assertEqual(judge.Runner('').run(code),actual)
    if q['kind'] in ('output','missing'):self.assertEqual(actual,output[q['family']])
    elif q['kind']=='multi':self.assertEqual(q['answer'],[f'{i+1}-qator: '+json.dumps(line,ensure_ascii=False) for i,line in enumerate(actual.split('\n'))])
    else:
     claim=json.loads(q['prompt'].split('chiqaradi: ',1)[1].rsplit('. Rostmi?',1)[0]);self.assertEqual(q['answer'],'Rost' if actual==claim else 'Yolg‘on')
 def test_bounds(self):
  for code in ['def f():\n return f()\nf()', 'def g():\n while True: yield 1\nfor x in g(): pass','def f():\n import os\nf()','def f():\n return (1).__class__\nf()']:
   with self.subTest(code=code),self.assertRaises(judge.Invalid):judge.Runner('').run(code)
 def test_lazy_and_scope(self):
  code='def g():\n print("start")\n yield 2\n print("end")\nx=g()\nprint("before")\nprint(next(x))\nprint(next(x,0))'
  self.assertEqual(judge.Runner('').run(code),'before\nstart\n2\nend\n0')
  self.assertEqual(judge.Runner('').run('def f(x):\n return lambda y:x+y\ng=f(2)\nprint(g(3))'),'5')
if __name__=='__main__':unittest.main()
