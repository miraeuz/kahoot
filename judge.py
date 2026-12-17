"""Bounded AST interpreter for Python fundamentals, operators and control flow.
Never compiles or executes submitted Python; evaluates explicitly allowed AST nodes.
"""
import ast,json,sys,operator as op,math,io,tokenize,inspect
B={ast.Add:op.add,ast.Sub:op.sub,ast.Mult:op.mul,ast.Div:op.truediv,ast.FloorDiv:op.floordiv,ast.Mod:op.mod,ast.Pow:op.pow,ast.BitAnd:op.and_,ast.BitOr:op.or_,ast.BitXor:op.xor,ast.LShift:op.lshift,ast.RShift:op.rshift}
C={ast.Eq:op.eq,ast.NotEq:op.ne,ast.Lt:op.lt,ast.LtE:op.le,ast.Gt:op.gt,ast.GtE:op.ge,ast.In:lambda a,b:a in b,ast.NotIn:lambda a,b:a not in b,ast.Is:op.is_,ast.IsNot:op.is_not}
BUILT={f.__name__:f for f in (int,float,str,bool,abs,len,min,max,round,pow,divmod,ord,chr,type,sum,complex)}
METHODS=set('upper lower title capitalize swapcase strip lstrip rstrip find count startswith endswith replace split join isdigit isalpha isupper islower'.split())
MATH={k:getattr(math,k) for k in ('sqrt','ceil','floor','gcd','fabs','pi')}
class Invalid(Exception): pass
class LoopBreak(Exception): pass
class LoopContinue(Exception): pass
class Returned(Exception):
 def __init__(self,value):self.value=value
class Frame:
 def __init__(self,parent=None,local=None,glob=None,nonlocal_=None):self.parent=parent;self.values={};self.local=local or set();self.glob=glob or set();self.nonlocal_=nonlocal_ or set()
class UserFunction:
 def __init__(self,node,frame,sig,local,glob,nonlocal_,generator):self.node=node;self.frame=frame;self.sig=sig;self.local=local;self.glob=glob;self.nonlocal_=nonlocal_;self.generator=generator
class UserGenerator:
 def __init__(self,runner,flow,frame):self.runner=runner;self.flow=flow;self.frame=frame;self.depth=0;self.active=False;self.count=0
 def __iter__(self):return self
 def __next__(self):
  if self.active:raise Invalid('Generator band')
  if self.count>=1000:raise Invalid('Generator chegarasi')
  r=self.runner;r.tick();old,depth=r.frame,r.loop_depth;r.frame=self.frame;r.loop_depth=self.depth;self.active=True
  try:
   value=next(self.flow);self.count+=1;return r.guard(value)
  except Returned:raise StopIteration
  finally:self.depth=r.loop_depth;r.frame=old;r.loop_depth=depth;self.active=False
class Runner:
 def __init__(self,inp): self.root=Frame();self.frame=self.root;self.call_depth=0;self.lines=iter(inp.splitlines());self.out='';self.steps=0;self.loop_depth=0
 def guard(self,v):
  if type(v) is int and v.bit_length()>4096:raise Invalid('Son juda katta')
  if isinstance(v,(str,list,tuple,dict)) and len(v)>8192:raise Invalid('Qiymat juda katta')
  return v
 def calc(self,o,a,b):
  if isinstance(o,(ast.LShift,ast.RShift)) and (type(a) is not int or type(b) is not int or b<0 or b>4096 or (isinstance(o,ast.LShift) and a.bit_length()+b>4096)):raise Invalid('Bit siljitish chegarasi')
  if isinstance(o,ast.Pow) and (not isinstance(b,(int,float)) or abs(b)>1000):raise Invalid('Daraja chegarasi')
  if isinstance(o,ast.Mult) and ((isinstance(a,(str,list,tuple)) and isinstance(b,int) and len(a)*max(b,0)>8192) or (isinstance(b,(str,list,tuple)) and isinstance(a,int) and len(b)*max(a,0)>8192)):raise Invalid('Takrorlash chegarasi')
  if isinstance(o,ast.Mod) and isinstance(a,str):raise Invalid('Eski formatlash qo‘llanmaydi')
  if type(o) not in B:raise Invalid('Amal qo‘llanmaydi')
  return self.guard(B[type(o)](a,b))
 def tick(self):
  self.steps+=1
  if self.steps>12000:raise Invalid('Amallar chegarasi')
 def iterable(self,v):
  if type(v) is UserGenerator:return v
  if type(v) not in (str,list,tuple,range,dict):raise Invalid('Iterable qo‘llanmaydi')
  if len(v)>1000:raise Invalid('Iterable chegarasi')
  return v
 def sequence(self,v):
  it=self.iterable(v)
  return list(it) if type(it) is UserGenerator else it
 def target_frame(self,name):
  if name in self.frame.glob:return self.root
  if name in self.frame.nonlocal_:
   f=self.frame.parent
   while f is not None and f is not self.root:
    if name in f.local:return f
    f=f.parent
   raise Invalid('nonlocal nom topilmadi')
  return self.frame
 def lookup(self,name):
  f=self.frame
  while f is not None:
   if name in f.glob:f=self.root
   elif name in f.nonlocal_:
    f=f.parent
    while f is not None and f is not self.root and name not in f.local:f=f.parent
    if f is None or f is self.root:raise Invalid('nonlocal nom topilmadi')
   if name in f.values:return f.values[name]
   if name in f.local:raise Invalid('Mahalliy nomga qiymat berilmagan: '+name)
   f=f.parent
  if name in ('int','float','str','bool','complex'):return BUILT[name]
  raise Invalid('Noma’lum nom: '+name)
 def defined(self,name):
  try:return self.lookup(name)
  except Invalid:return None
 def function(self,n):
  a=n.args
  if isinstance(n,ast.FunctionDef) and (n.returns or any(x.annotation for x in a.posonlyargs+a.args+a.kwonlyargs) or (a.vararg and a.vararg.annotation) or (a.kwarg and a.kwarg.annotation)):raise Invalid('Annotatsiyalar hozircha qo‘llanmaydi')
  pars=[];pos=a.posonlyargs+a.args;defaults=[inspect.Parameter.empty]*(len(pos)-len(a.defaults))+[self.expr(x) for x in a.defaults]
  for i,(arg,d) in enumerate(zip(pos,defaults)):pars.append(inspect.Parameter(arg.arg,inspect.Parameter.POSITIONAL_ONLY if i<len(a.posonlyargs) else inspect.Parameter.POSITIONAL_OR_KEYWORD,default=d))
  if a.vararg:pars.append(inspect.Parameter(a.vararg.arg,inspect.Parameter.VAR_POSITIONAL))
  for arg,d in zip(a.kwonlyargs,a.kw_defaults):pars.append(inspect.Parameter(arg.arg,inspect.Parameter.KEYWORD_ONLY,default=self.expr(d) if d is not None else inspect.Parameter.empty))
  if a.kwarg:pars.append(inspect.Parameter(a.kwarg.arg,inspect.Parameter.VAR_KEYWORD))
  if any(p.name.startswith('_') for p in pars):raise Invalid('Parametr nomi ruxsat etilmagan')
  local={p.name for p in pars};glob=set();nonlocal_=set();gen=False
  def visit(x):
   nonlocal gen
   if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
    local.add(x.name);return
   if isinstance(x,(ast.Lambda,ast.GeneratorExp)):return
   if isinstance(x,ast.Global):glob.update(x.names)
   elif isinstance(x,ast.Nonlocal):nonlocal_.update(x.names)
   elif isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store):local.add(x.id)
   elif isinstance(x,(ast.Yield,ast.YieldFrom)):gen=True
   for c in ast.iter_child_nodes(x):visit(c)
  if isinstance(n,ast.FunctionDef):
   for x in n.body:visit(x)
  return UserFunction(n,self.frame,inspect.Signature(pars),local-glob-nonlocal_,glob,nonlocal_,gen)
 def invoke(self,fn,args,kw):
  if type(fn) is not UserFunction:raise Invalid('Faqat foydalanuvchi funksiyasi')
  self.tick()
  if self.call_depth>=32:raise Invalid('Rekursiya chegarasi')
  b=fn.sig.bind(*args,**kw);b.apply_defaults()
  frame=Frame(fn.frame,fn.local,fn.glob,fn.nonlocal_);frame.values.update(b.arguments)
  if fn.generator:return UserGenerator(self,self.flow(fn.node.body),frame)
  old,depth=self.frame,self.loop_depth;self.frame=frame;self.loop_depth=0;self.call_depth+=1
  try:
   if isinstance(fn.node,ast.Lambda):return self.expr(fn.node.body)
   self.block(fn.node.body);return None
  except Returned as r:return r.value
  finally:self.frame=old;self.loop_depth=depth;self.call_depth-=1
 def genexpr(self,n):
  if len(n.generators)!=1 or n.generators[0].is_async:raise Invalid('Bitta generator sikli qo‘llanadi')
  g=n.generators[0];source=self.iterable(self.expr(g.iter));frame=Frame(self.frame)
  def generate():
   for value in source:
    self.tick();self.assign(g.target,value)
    if all(self.expr(x) for x in g.ifs):yield self.expr(n.elt)
  return UserGenerator(self,generate(),frame)
 def expr(self,n):
  self.tick()
  e=self.expr
  if isinstance(n,ast.Constant):return self.guard(n.value)
  if isinstance(n,ast.Name):return self.lookup(n.id)
  if isinstance(n,ast.Lambda):return self.function(n)
  if isinstance(n,ast.GeneratorExp):return self.genexpr(n)
  if isinstance(n,ast.Dict):
   if any(k is None for k in n.keys):raise Invalid('Lug‘at yoyish qo‘llanmaydi')
   return self.guard({e(k):e(v) for k,v in zip(n.keys,n.values)})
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
   if type(a) not in (str,list,tuple,dict,range):raise Invalid('Indeks faqat satr yoki ketma-ketlik uchun')
   return self.guard(a[e(n.slice)])
  if isinstance(n,ast.JoinedStr):return self.guard(''.join(str(e(x)) for x in n.values))
  if isinstance(n,ast.FormattedValue):
   v=e(n.value); spec=e(n.format_spec) if n.format_spec else ''
   if len(spec)>20 or any(len(x)>3 or int(x)>200 for x in __import__('re').findall(r'\d+',spec)):raise Invalid('Format chegarasi')
   if n.conversion==114:v=repr(v)
   elif n.conversion==115:v=str(v)
   elif n.conversion==97:v=ascii(v)
   return self.guard(format(v,spec))
  if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='math' and n.attr=='pi' and self.defined('math')=='math':return math.pi
  if isinstance(n,ast.Attribute) and n.attr in ('real','imag'):
   v=e(n.value)
   if type(v) in (int,float,complex):return getattr(v,n.attr)
  if isinstance(n,ast.Call):
   args=[];kw={}
   for x in n.args:
    if isinstance(x,ast.Starred):args.extend(self.sequence(e(x.value)))
    else:args.append(e(x))
    if len(args)>1000:raise Invalid('Argumentlar chegarasi')
   for k in n.keywords:
    vals=e(k.value)
    pairs=vals.items() if k.arg is None and type(vals) is dict else [(k.arg,vals)]
    for key,value in pairs:
     if type(key) is not str or key in kw:raise Invalid('Kalitli argument xatosi')
     kw[key]=value
     if len(kw)>1000:raise Invalid('Argumentlar chegarasi')
   if not isinstance(n.func,(ast.Name,ast.Attribute)):return self.invoke(e(n.func),args,kw)
   if isinstance(n.func,ast.Name):
    name=n.func.id
    fn=self.defined(name)
    if type(fn) is UserFunction:return self.invoke(fn,args,kw)
    if name=='next':
     if kw or not 1<=len(args)<=2 or type(args[0]) is not UserGenerator:raise Invalid('next argumentlari')
     try:return next(args[0])
     except StopIteration:
      if len(args)==2:return args[1]
      raise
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
    if name=='range':
     if kw or not 1<=len(args)<=3 or any(type(a) is not int for a in args):raise Invalid('range argumentlari')
     return self.sequence(range(*args))
    if name=='enumerate':
     if kw or not 1<=len(args)<=2 or (len(args)==2 and type(args[1]) is not int):raise Invalid('enumerate argumentlari')
     return self.guard(list(enumerate(self.sequence(args[0]),*args[1:])))
    if name=='zip':
     if kw or len(args)>4:raise Invalid('zip argumentlari')
     return self.guard(list(zip(*(self.sequence(a) for a in args))))
    if name=='sorted':
     if len(args)!=1 or set(kw)-{'reverse'} or ('reverse' in kw and type(kw['reverse']) is not bool):raise Invalid('sorted argumentlari')
     return self.guard(sorted(self.sequence(args[0]),**kw))
    if name in ('list','tuple'):
     if kw or len(args)>1:raise Invalid('Iterable argumentlari')
     return self.guard((list if name=='list' else tuple)(self.sequence(args[0]) if args else ()))
    if name in ('sum','min','max') and args and type(args[0]) is UserGenerator:args[0]=self.sequence(args[0])
    if name in BUILT:return self.guard(BUILT[name](*args,**kw))
   if isinstance(n.func,ast.Attribute):
    attr=n.func.attr
    if isinstance(n.func.value,ast.Name) and n.func.value.id=='math' and self.defined('math')=='math' and attr in MATH and callable(MATH[attr]):return self.guard(MATH[attr](*args,**kw))
    v=e(n.func.value)
    if type(v) is str and attr in METHODS:
     if attr=='replace' and len(args)>=2 and len(v)*max(1,len(args[1]))>200000:raise Invalid('Almashtirish chegarasi')
     return self.guard(getattr(v,attr)(*args,**kw))
   raise Invalid('Funksiya ruxsat etilmagan')
  raise Invalid('Qo‘llanmaydigan ifoda: '+type(n).__name__)
 def assign(self,t,v):
  if isinstance(t,ast.Name) and not t.id.startswith('_'):self.target_frame(t.id).values[t.id]=self.guard(v)
  elif isinstance(t,(ast.Tuple,ast.List)) and len(t.elts)==len(v):
   for a,b in zip(t.elts,v):self.assign(a,b)
  else:raise Invalid('Qiymat berish shakli qo‘llanmaydi')
 def match(self,p,v):
  self.tick()
  if isinstance(p,ast.MatchValue) and isinstance(p.value,(ast.Constant,ast.UnaryOp)):return v==self.expr(p.value)
  if isinstance(p,ast.MatchSingleton):return v is p.value
  if isinstance(p,ast.MatchAs) and p.pattern is None and p.name is None:return True
  if isinstance(p,ast.MatchOr):return any(self.match(x,v) for x in p.patterns)
  raise Invalid('Faqat literal, | va _ match naqshlari')
 def block(self,nodes):
  for value in self.flow(nodes):raise Invalid('yield faqat generator ichida')
 def flow(self,nodes):
  for n in nodes:
   self.tick()
   if isinstance(n,ast.Assign):
    v=self.expr(n.value)
    for t in n.targets:self.assign(t,v)
   elif isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name):self.assign(n.target,self.calc(n.op,self.expr(n.target),self.expr(n.value)))
   elif isinstance(n,ast.Expr) and isinstance(n.value,ast.Yield):yield self.expr(n.value.value) if n.value.value else None
   elif isinstance(n,ast.Expr):self.expr(n.value)
   elif isinstance(n,ast.FunctionDef):
    decorators=[self.expr(d) for d in n.decorator_list];fn=self.function(n)
    for d in reversed(decorators):fn=self.invoke(d,[fn],{})
    self.assign(ast.Name(id=n.name),fn)
   elif isinstance(n,ast.Return):
    if self.frame is self.root:raise Invalid('return funksiya ichida ishlatiladi')
    raise Returned(self.expr(n.value) if n.value else None)
   elif isinstance(n,(ast.Global,ast.Nonlocal)):pass
   elif isinstance(n,ast.Import) and len(n.names)==1 and n.names[0].name=='math' and n.names[0].asname is None:self.target_frame('math').values['math']='math'
   elif isinstance(n,ast.Pass):pass
   elif isinstance(n,ast.If):yield from self.flow(n.body if self.expr(n.test) else n.orelse)
   elif isinstance(n,ast.Match):
    v=self.expr(n.subject)
    for c in n.cases:
     if self.match(c.pattern,v) and (c.guard is None or self.expr(c.guard)):
      yield from self.flow(c.body);break
   elif isinstance(n,(ast.For,ast.While)):
    self.loop_depth+=1
    stopped=False
    try:
     if isinstance(n,ast.For):
      for v in self.iterable(self.expr(n.iter)):
       self.tick();self.assign(n.target,v)
       try:yield from self.flow(n.body)
       except LoopContinue:continue
       except LoopBreak:stopped=True;break
     else:
      while self.expr(n.test):
       self.tick()
       try:yield from self.flow(n.body)
       except LoopContinue:continue
       except LoopBreak:stopped=True;break
    finally:self.loop_depth-=1
    if not stopped:yield from self.flow(n.orelse)
   elif isinstance(n,ast.Break) and self.loop_depth:raise LoopBreak()
   elif isinstance(n,ast.Continue) and self.loop_depth:raise LoopContinue()
   else:raise Invalid('Qo‘llanmaydigan buyruq: '+type(n).__name__)
 def run(self,code):
  tree=ast.parse(code)
  if len(list(ast.walk(tree)))>1000:raise Invalid('Kod juda uzun')
  self.block(tree.body)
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
