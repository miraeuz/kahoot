# Execute only trusted repository-authored fixtures, never student submissions.
import contextlib, io, json, pathlib, unittest
BANK=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text(encoding='utf-8'))
class QuestionBankTests(unittest.TestCase):
 def test_new_output_missing_multi(self):
  questions=[q for q in BANK['questions'] if q.get('origin')=='arena-phase1']
  self.assertEqual(len(questions),512)
  count=0
  for q in questions:
   if q['kind'] not in ('output','missing','multi'): continue
   with self.subTest(id=q['id']):
    code=q['code'].replace('___',q['answer'],1) if q['kind']=='missing' else q['code']
    f=io.StringIO()
    with contextlib.redirect_stdout(f): exec(compile(code,q['id'],'exec'),{})
    actual=f.getvalue().removesuffix('\n')
    if q['kind']=='output': self.assertEqual(actual,q['answer'])
    elif q['kind']=='missing':
     expected=next(a['answer'] for a in questions if a['family']==q['family'] and a['kind']=='output')
     self.assertEqual(actual,expected)
    else:
     lines=actual.split('\n');self.assertEqual(len(lines),2)
     self.assertEqual(q['answer'],[f'{i+1}-qator: '+json.dumps(line,ensure_ascii=False) for i,line in enumerate(lines)])
    count+=1
  self.assertEqual(count,384)
if __name__=='__main__':unittest.main()
