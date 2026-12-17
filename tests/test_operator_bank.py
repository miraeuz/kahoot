import pathlib,json,unittest,contextlib,io
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class OperatorBank(unittest.TestCase):
 def test_answers(self):
  questions=[q for q in bank['questions'] if q.get('origin')=='arena-v4-operators']
  self.assertEqual(len(questions),320)
  output={q['family']:q['answer'] for q in questions if q['kind']=='output'}
  for q in questions:
   if q['kind']=='tf' and not q['code']:continue
   with self.subTest(q=q['id']):
    code=q['code'].replace('___',q['answer'],1) if q['kind']=='missing' else q['code']
    f=io.StringIO()
    with contextlib.redirect_stdout(f):exec(compile(code,q['id'],'exec'),{})
    actual=f.getvalue().removesuffix('\n')
    if q['kind'] in ('output','missing'):self.assertEqual(actual,output[q['family']])
    elif q['kind']=='multi':self.assertEqual(q['answer'],[f'{i+1}-qator: '+json.dumps(line,ensure_ascii=False) for i,line in enumerate(actual.split('\n'))])
    else:
     claim=json.loads(q['prompt'].split('chiqaradi: ',1)[1].rsplit('. Rostmi?',1)[0]);self.assertEqual(q['answer'],'Rost' if actual==claim else 'Yolg‘on')
if __name__=='__main__':unittest.main()
