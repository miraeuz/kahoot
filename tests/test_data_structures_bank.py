import pathlib,json,unittest,contextlib,io,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import judge
bank=json.loads((pathlib.Path(__file__).resolve().parents[1]/'bank.json').read_text())
class DataStructuresBank(unittest.TestCase):
 def test_answers(self):
  questions=[q for q in bank['questions'] if q.get('origin')=='arena-v4-data-structures']
  self.assertEqual(len(questions),448)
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
  for code in ['from collections import namedtuple','from array import *','a=[]\nfor i in range(1000): a.extend(range(1000))','x=[i for i in range(1000) for j in range(1000)]','from collections import Counter\nc=Counter()\nc.update({1:1000000000})\nprint(c.elements())']:
   with self.subTest(code=code),self.assertRaises(judge.Invalid):judge.Runner('').run(code)
 def test_collections(self):
  for code,expected in [('a=[1,2,3]\na[0]=4\na.sort(reverse=True)\nprint(*a)','4 3 2'),('a={x:x*x for x in range(3)}\nprint(a[2])','4'),('a,*b,c=[1,2,3,4]\nprint(a,b,c)','1 [2, 3] 4'),('print(*sorted([3,-1,2],key=lambda x:abs(x)))','-1 2 3')]:
   self.assertEqual(judge.Runner('').run(code),expected)
if __name__=='__main__':unittest.main()
