"""Bounded interpreter for the straight-line Python subset taught in the unit.
Never compiles or executes submitted Python; evaluates explicitly allowed AST nodes.
"""
import ast,json,sys,operator as op,math,io,tokenize
B={ast.Add:op.add,ast.Sub:op.sub,ast.Mult:op.mul,ast.Div:op.truediv,ast.FloorDiv:op.floordiv,ast.Mod:op.mod,ast.Pow:op.pow,ast.BitAnd:op.and_,ast.BitOr:op.or_,ast.BitXor:op.xor,ast.LShift:op.lshift,ast.RShift:op.rshift}
C={ast.Eq:op.eq,ast.NotEq:op.ne,ast.Lt:op.lt,ast.LtE:op.le,ast.Gt:op.gt,ast.GtE:op.ge,ast.In:lambda a,b:a in b,ast.NotIn:lambda a,b:a not in b,ast.Is:op.is_,ast.IsNot:op.is_not}
BUILT={f.__name__:f for f in (int,float,str,bool,abs,len,min,max,round,pow,divmod,ord,chr,type,sum,complex)}
METHODS=set('upper lower title capitalize swapcase strip lstrip rstrip find count startswith endswith replace split join isdigit isalpha isupper islower'.split())
MATH={k:getattr(math,k) for k in ('sqrt','ceil','floor','gcd','fabs','pi')}
class Invalid(Exception): pass
class Runner:
 def __init__(self,inp): self.vars={};self.lines=iter(inp.splitlines());self.out='';self.steps=0
 def guard(self,v):
  if type(v) is int and v.bit_length()>4096:raise Invalid('Son juda katta')
  if isinstance(v,(str,list,tuple)) and len(v)>8192:raise Invalid('Qiymat juda katta')
  return v
 def calc(self,o,a,b):
  if isinstance(o,(ast.LShift,ast.RShift)) and (type(a) is not int or type(b) is not int or b<0 or b>4096 or (isinstance(o,ast.LShift) and a.bit_length()+b>4096)):raise Invalid('Bit siljitish chegarasi')
  if isinstance(o,ast.Pow) and (not isinstance(b,(int,float)) or abs(b)>1000):raise Invalid('Daraja chegarasi')
  if isinstance(o,ast.Mult) and ((isinstance(a,(str,list,tuple)) and isinstance(b,int) and len(a)*max(b,0)>8192) or (isinstance(b,(str,list,tuple)) and isinstance(a,int) and len(b)*max(a,0)>8192)):raise Invalid('Takrorlash chegarasi')
  if isinstance(o,ast.Mod) and isinstance(a,str):raise Invalid('Eski formatlash qo‘llanmaydi')
  if type(o) not in B:raise Invalid('Amal qo‘llanmaydi')
  return self.guard(B[type(o)](a,b))
 def expr(self,n):
  self.steps+=1
  if self.steps>3000:raise Invalid('Amallar chegarasi')
  e=self.expr
  if isinstance(n,ast.Constant):return self.guard(n.value)
  if isinstance(n,ast.Name):
   if n.id in self.vars:return self.vars[n.id]
   if n.id in ('int','float','str','bool','complex'):return BUILT[n.id]
   raise Invalid('Noma’lum nom: '+n.id)
  if isinstance(n,(ast.List,ast.Tuple)):return self.guard((list if isinstance(n,ast.List) else tuple)(e(x) for x in n.elts))
  if isinstance(n,ast.BinOp):return self.calc(n.op,e(n.left),e(n.right))
  if isinstance(n,ast.UnaryOp):return {ast.UAdd:op.pos,ast.USub:op.neg,ast.Not:op.not_,ast.Invert:op.invert}[type(n.op)](e(n.operand))
  if isinstance(n,ast.IfExp):return e(n.body) if e(n.test) else e(n.orelse)
  if isinstance(n,ast.BoolOp):
   v=e(n.values[0])
   for x in n.values[1:]:
    if (isinstance(n.op,ast.And) and not v) or (isinstance(n.op,ast.Or) and v):return v
    v=e(x)
   return v
  if isinstance(n,ast.Compare):
   a=e(n.left)
   for o,x in zip(n.ops,n.comparators):
    b=e(x)
    if not C[type(o)](a,b):return False
    a=b
   return True
  if isinstance(n,ast.Slice):return slice(*(e(x) if x is not None else None for x in (n.lower,n.upper,n.step)))
  if isinstance(n,ast.Subscript):
   a=e(n.value)
   if type(a) not in (str,list,tuple):raise Invalid('Indeks faqat satr yoki ketma-ketlik uchun')
   return self.guard(a[e(n.slice)])
  if isinstance(n,ast.JoinedStr):return self.guard(''.join(str(e(x)) for x in n.values))
  if isinstance(n,ast.FormattedValue):
   v=e(n.value); spec=e(n.format_spec) if n.format_spec else ''
   if len(spec)>20 or any(len(x)>3 or int(x)>200 for x in __import__('re').findall(r'\d+',spec)):raise Invalid('Format chegarasi')
   if n.conversion==114:v=repr(v)
   elif n.conversion==115:v=str(v)
   elif n.conversion==97:v=ascii(v)
   return self.guard(format(v,spec))
  if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='math' and n.attr=='pi' and self.vars.get('math')=='math':return math.pi
  if isinstance(n,ast.Attribute) and n.attr in ('real','imag'):
   v=e(n.value)
   if type(v) in (int,float,complex):return getattr(v,n.attr)
  if isinstance(n,ast.Call):
   if any(k.arg is None for k in n.keywords):raise Invalid('**argument qo‘llanmaydi')
   args=[e(x) for x in n.args];kw={k.arg:e(k.value) for k in n.keywords}
   if isinstance(n.func,ast.Name):
    name=n.func.id
    if name=='input':
     if args or kw:raise Invalid('input() izohsiz ishlatilsin')
     return next(self.lines)
    if name=='print':
     if set(kw)-{'sep','end'}:raise Invalid('print faqat sep/end')
     sep=kw.get('sep',' ');end=kw.get('end','\n')
     self.out=self.guard(self.out+sep.join(map(str,args))+end);return None
    if name=='pow':
     if len(args)!=2 or kw:raise Invalid('pow(a,b) ishlating')
     return self.calc(ast.Pow(),*args)
    if name=='isinstance' and len(args)==2 and args[1] in (int,float,str,bool,complex):return isinstance(*args)
    if name in BUILT:return self.guard(BUILT[name](*args,**kw))
   if isinstance(n.func,ast.Attribute):
    attr=n.func.attr
    if isinstance(n.func.value,ast.Name) and n.func.value.id=='math' and self.vars.get('math')=='math' and attr in MATH and callable(MATH[attr]):return self.guard(MATH[attr](*args,**kw))
    v=e(n.func.value)
    if type(v) is str and attr in METHODS:
     if attr=='replace' and len(args)>=2 and len(v)*max(1,len(args[1]))>200000:raise Invalid('Almashtirish chegarasi')
     return self.guard(getattr(v,attr)(*args,**kw))
   raise Invalid('Funksiya ruxsat etilmagan')
  raise Invalid('Qo‘llanmaydigan ifoda: '+type(n).__name__)
 def assign(self,t,v):
  if isinstance(t,ast.Name) and not t.id.startswith('_'):self.vars[t.id]=v
  elif isinstance(t,(ast.Tuple,ast.List)) and len(t.elts)==len(v):
   for a,b in zip(t.elts,v):self.assign(a,b)
  else:raise Invalid('Qiymat berish shakli qo‘llanmaydi')
 def run(self,code):
  tree=ast.parse(code)
  if len(list(ast.walk(tree)))>1000:raise Invalid('Kod juda uzun')
  for n in tree.body:
   if isinstance(n,ast.Assign):
    v=self.expr(n.value)
    for t in n.targets:self.assign(t,v)
   elif isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name):self.assign(n.target,self.calc(n.op,self.expr(n.target),self.expr(n.value)))
   elif isinstance(n,ast.Expr):self.expr(n.value)
   elif isinstance(n,ast.Import) and len(n.names)==1 and n.names[0].name=='math' and n.names[0].asname is None:self.vars['math']='math'
   else:raise Invalid('Faqat chiziqli kod; qo‘llanmaydigan buyruq: '+type(n).__name__)
  return self.out.removesuffix('\n')
def check(code,problem,visible=False):
 results=[]
 if problem['id']=='P04' and not any(t.type==tokenize.COMMENT for t in tokenize.generate_tokens(io.StringIO(code).readline)):return {'passed':False,'error':'Kamida bitta izoh yozing.','cases':[]}
 for i,t in enumerate(problem['tests'][:1] if visible else problem['tests']):
  try: actual=Runner(t['input']).run(code);ok=actual==t['output']; result={'passed':ok}
  except Exception as exc:result={'passed':False,'error':str(exc)[:180] or type(exc).__name__};actual=''
  if i==0:result.update(input=t['input'],expected=t['output'],actual=actual)
  else:result.pop('error',None)
  results.append(result)
 return {'passed':all(r['passed'] for r in results),'cases':results}
if __name__=='__main__':
 try:
  import resource
  resource.setrlimit(resource.RLIMIT_AS,(128*1024*1024,128*1024*1024))
  resource.setrlimit(resource.RLIMIT_CPU,(2,2))
 except (ImportError,ValueError,OSError):pass
 try:
  payload=json.load(sys.stdin);print(json.dumps(check(payload['code'],payload['problem'],payload.get('visible',False)),ensure_ascii=False))
 except Exception as e:print(json.dumps({'passed':False,'error':str(e)[:180],'cases':[]}))
