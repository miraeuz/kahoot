import pathlib,json,unittest,contextlib,io,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import judge
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class ExceptionsBank(unittest.TestCase):
 def test_answers(self):
  questions=[q for q in bank['questions'] if q.get('origin')=='academy-exceptions-adapted']
  self.assertEqual(len(questions),224)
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
  for code in ['try:\n open("x")\nexcept Exception: print("bad")','try:\n while True: pass\nexcept: print("bad")','def f():\n try: open("x")\n finally: return 1\nprint(f())','from io import FileIO','class X(Exception):\n def f(self): pass','with "x": pass']:
   with self.subTest(code=code),self.assertRaises(judge.Invalid):judge.Runner('').run(code)
 def test_semantics(self):
  for code,expected in [('try:\n print(1)\nexcept ValueError: print(2)\nelse: print(3)\nfinally: print(4)','1\n3\n4'),('def f():\n try: return 1\n finally: print("end")\nprint(f())','end\n1'),('from io import StringIO\nf=StringIO("abc")\nwith f as s: print(s.read(2))\nprint(f.closed)','ab\nTrue'),('class X(ValueError): pass\ntry: raise X("x")\nexcept ValueError as e: print(type(e).__name__,str(e))','X x'),('try:\n try: raise ValueError("x")\n except ValueError: raise\nexcept ValueError: print("OK")','OK')]:
   self.assertEqual(judge.Runner('').run(code),expected)
if __name__=='__main__':unittest.main()
