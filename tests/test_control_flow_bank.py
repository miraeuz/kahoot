import pathlib,json,unittest,contextlib,io,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import judge
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class ControlFlowBank(unittest.TestCase):
 def test_answers(self):
  questions=[q for q in bank['questions'] if q.get('origin')=='arena-v4-control-flow']
  self.assertEqual(len(questions),256)
  output={q['family']:q['answer'] for q in questions if q['kind']=='output'}
  for q in questions:
   if q['kind']=='tf' and not q['code']:continue
   with self.subTest(q=q['id']):
    code=q['code'].replace('___',q['answer'],1) if q['kind']=='missing' else q['code']
    f=io.StringIO()
    # Only trusted repository fixtures, not student submissions.
    with contextlib.redirect_stdout(f):exec(compile(code,q['id'],'exec'),{})
    actual=f.getvalue().removesuffix('\n')
    self.assertEqual(judge.Runner('').run(code),actual)
    if q['kind'] in ('output','missing'):self.assertEqual(actual,output[q['family']])
    elif q['kind']=='multi':self.assertEqual(q['answer'],[f'{i+1}-qator: '+json.dumps(line,ensure_ascii=False) for i,line in enumerate(actual.split('\n'))])
    else:
     claim=json.loads(q['prompt'].split('chiqaradi: ',1)[1].rsplit('. Rostmi?',1)[0]);self.assertEqual(q['answer'],'Rost' if actual==claim else 'Yolg‘on')
 def test_loop_budget(self):
  for code in ['while True: pass','for i in range(1001): pass','for i in range(1000):\n for k in range(1000): pass']:
   with self.subTest(code=code),self.assertRaises(judge.Invalid):judge.Runner('').run(code)
 def test_control_semantics(self):
  for code,expected in [('for i in range(3):\n if i==1: break\nelse: print("bad")\nprint(i)','1'),('for i in range(3):\n if i==1: continue\n print(i)\nelse: print("OK")','0\n2\nOK'),('x=3\nmatch x:\n case 1|2: print("bad")\n case _: print("OK")','OK')]:
   self.assertEqual(judge.Runner('').run(code),expected)
if __name__=='__main__':unittest.main()
