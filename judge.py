"""Bounded AST interpreter for Python fundamentals, operators and control flow.
Never compiles or executes submitted Python; evaluates explicitly allowed AST nodes.
"""
import ast,json,sys,operator as op,math,io,tokenize,inspect
from collections import Counter,defaultdict,deque
from array import array
COLLECTIONS=(list,tuple,dict,set,Counter,defaultdict,deque,array)
FACTORIES={'collections':{'Counter':Counter,'defaultdict':defaultdict,'deque':deque},'array':{'array':array},'io':{'StringIO':io.StringIO}}
ERROR_TYPES=(Exception,ArithmeticError,ZeroDivisionError,OverflowError,ValueError,TypeError,LookupError,IndexError,KeyError,AttributeError,NameError,AssertionError,EOFError,RuntimeError,StopIteration)
CATCHABLE=(ArithmeticError,ValueError,TypeError,LookupError,AttributeError,NameError,AssertionError,EOFError,RuntimeError,StopIteration)
COL_METHODS={list:set('append extend insert remove pop clear index count sort reverse copy'.split()),tuple:{'count','index'},dict:set('get keys values items update pop popitem clear copy setdefault'.split()),set:set('add remove discard pop clear copy union intersection difference symmetric_difference issubset issuperset isdisjoint update'.split()),Counter:set('get keys values items update most_common elements total'.split()),defaultdict:set('get keys values items update pop clear setdefault'.split()),deque:set('append appendleft pop popleft clear extend extendleft rotate reverse count index'.split()),array:set('append extend insert remove pop count index reverse tolist'.split())}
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
class UserClass:
 def __init__(self,name,bases,fields):self.name=name;self.bases=bases;self.fields=fields;self.order=[self];self.abstract=set()
class UserObject:
 def __init__(self,cls):self.cls=cls;self.fields={}
class Bound:
 def __init__(self,fn,args):self.fn=fn;self.args=args
class Descriptor:
 def __init__(self,kind,fn,setter=None):self.kind=kind;self.fn=fn;self.setter=setter
class ParentRef:
 def __init__(self,obj,owner):self.obj=obj;self.owner=owner
ABC_MARKER=object()
ABC_METHOD=object()
class SafeMath:
 pass
class Runner:
 def __init__(self,inp): self.root=Frame();self.frame=self.root;self.call_depth=0;self.error_types=set(ERROR_TYPES);self.class_count=0;self.method_stack=[];self.lines=iter(inp.splitlines());self.out='';self.steps=0;self.loop_depth=0
 def guard(self,v):
  if type(v) is int and v.bit_length()>4096:raise Invalid('Son juda katta')
  if isinstance(v,(str,)+COLLECTIONS) and len(v)>8192:raise Invalid('Qiymat juda katta')
  return v
 def calc(self,o,a,b):
  if type(a) is UserObject:
   name={ast.Add:'__add__',ast.Sub:'__sub__',ast.Mult:'__mul__'}.get(type(o))
   if name:
    ok,v=self.special(a,name,[b])
    if ok:return v
   raise Invalid('Obyekt operatori')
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
  if type(v) not in (str,range)+COLLECTIONS:raise Invalid('Iterable qo‘llanmaydi')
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
  if name=='__name__':return '__main__'
  if name in ('int','float','str','bool','complex','abs'):return BUILT[name]
  for typ in ERROR_TYPES:
   if name==typ.__name__:return typ
  if name in ('list','tuple','dict','set'):return {'list':list,'tuple':tuple,'dict':dict,'set':set}[name]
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
   elif isinstance(x,ast.ExceptHandler) and x.name:local.add(x.name)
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
  old,depth=self.frame,self.loop_depth;self.frame=frame;self.loop_depth=0;self.call_depth+=1;self.method_stack.append((getattr(fn,'owner',None),args[0] if args else None))
  try:
   if isinstance(fn.node,ast.Lambda):return self.expr(fn.node.body)
   self.block(fn.node.body);return None
  except Returned as r:return r.value
  finally:self.frame=old;self.loop_depth=depth;self.call_depth-=1;self.method_stack.pop()
 def class_lookup(self,cls,name,after=None):
  order=cls.order
  if after is not None:
   if after not in order:raise Invalid('super sinfi')
   order=order[order.index(after)+1:]
  for owner in order:
   if name in owner.fields:return owner,owner.fields[name]
  return None,None
 def attr(self,v,name):
  self.tick()
  if name.startswith('__') and name not in ('__name__','__init__'):raise Invalid('Atribut ruxsat etilmagan')
  if type(v) is ParentRef:
   obj=v.obj;cls=obj.cls if type(obj) is UserObject else obj
   owner,field=self.class_lookup(cls,name,v.owner)
  elif type(v) is UserObject:
   obj=v;cls=v.cls;owner,field=self.class_lookup(cls,name)
   if type(field) is Descriptor and field.kind=='property':return self.invoke(field.fn,[obj],{})
   if name in v.fields:return v.fields[name]
  elif type(v) is UserClass:
   if name=='__name__':return v.name
   obj=v;cls=v;owner,field=self.class_lookup(cls,name)
  else:raise Invalid('Obyekt atributi ruxsat etilmagan')
  if owner is None:raise AttributeError(name)
  if type(field) is Descriptor:
   if field.kind=='static':return Bound(field.fn,[])
   if field.kind=='class':return Bound(field.fn,[cls])
   if field.kind=='property':return field
   if field.kind=='abstract':raise TypeError('Abstrakt metod')
  if type(field) is UserFunction:return Bound(field,[obj] if type(obj) is UserObject else [])
  return field
 def setattr_user(self,obj,name,value):
  if name.startswith('__'):raise Invalid('Atribut ruxsat etilmagan')
  if type(obj) is UserObject:
   owner,field=self.class_lookup(obj.cls,name)
   if type(field) is Descriptor and field.kind=='property':
    if field.setter is None:raise AttributeError(name)
    self.invoke(field.setter,[obj,value],{});return
   slots=[c.fields['__slots__'] for c in obj.cls.order if '__slots__' in c.fields]
   if slots and all('__slots__' in c.fields for c in obj.cls.order) and name not in {x for s in slots for x in s}:raise AttributeError(name)
   obj.fields[name]=value;self.guard(obj.fields);return
  if type(obj) is UserClass:obj.fields[name]=value;self.guard(obj.fields);return
  raise Invalid('Atribut qiymati ruxsat etilmagan')
 def special(self,obj,name,args):
  if type(obj) is not UserObject:return False,None
  owner,fn=self.class_lookup(obj.cls,name)
  if owner is None:return False,None
  if type(fn) is not UserFunction:raise Invalid('Maxsus metod')
  return True,self.invoke(fn,[obj]+args,{})
 def display(self,v,rep=False):
  if type(v) is UserObject:
   ok,s=self.special(v,'__repr__' if rep else '__str__',[])
   if not ok and not rep:ok,s=self.special(v,'__repr__',[])
   if ok:
    if type(s) is not str:raise TypeError('Matn talab qilinadi')
    return self.guard(s)
   return '<'+v.cls.name+' object>'
  return repr(v) if rep else str(v)
 def call_user(self,v,args,kw):
  if type(v) is Bound:return self.invoke(v.fn,v.args+args,kw)
  if type(v) is UserFunction:return self.invoke(v,args,kw)
  if type(v) is UserClass:
   if v.abstract:raise TypeError('Abstrakt sinf')
   obj=UserObject(v);owner,fn=self.class_lookup(v,'__init__')
   if owner is not None:
    if type(fn) is not UserFunction:raise Invalid('Konstruktor')
    if self.invoke(fn,[obj]+args,kw) is not None:raise TypeError('Konstruktor None qaytarishi kerak')
   elif args or kw:raise TypeError('Konstruktor argumentlari')
   return obj
  if type(v) is UserObject:
   owner,fn=self.class_lookup(v.cls,'__call__')
   if owner is not None and type(fn) is UserFunction:return self.invoke(fn,[v]+args,kw)
  raise Invalid('Chaqiruv ruxsat etilmagan')
 def make_class(self,n,bases):
  if n.keywords or n.decorator_list or n.name.startswith('_') or self.class_count>=64:raise Invalid('Sinf chegarasi')
  if any(type(b) is not UserClass and b is not ABC_MARKER for b in bases):raise Invalid('Bazaviy sinf ruxsat etilmagan')
  self.class_count+=1;bases=[b for b in bases if b is not ABC_MARKER]
  if len(bases)>4 or len(set(bases))!=len(bases):raise Invalid('Vorislik chegarasi')
  cls=UserClass(n.name,bases,{})
  seqs=[list(b.order) for b in bases]+[list(bases)]
  while any(seqs):
   cand=next((s[0] for s in seqs if s and all(s[0] not in x[1:] for x in seqs)),None)
   if cand is None:raise TypeError('MRO xatosi')
   cls.order.append(cand)
   for s in seqs:
    if s and s[0] is cand:s.pop(0)
  for item in n.body:
   self.tick()
   if isinstance(item,ast.Pass) or isinstance(item,ast.Expr) and isinstance(item.value,ast.Constant) and type(item.value.value) is str:continue
   if isinstance(item,ast.Assign) and all(isinstance(t,ast.Name) for t in item.targets):
    value=self.expr(item.value)
    for t in item.targets:
     if t.id.startswith('__') and t.id!='__slots__':raise Invalid('Sinf atributi')
     if t.id=='__slots__' and (type(value) not in (tuple,list) or any(type(x) is not str or x.startswith('__') for x in value)):raise Invalid('slots')
     cls.fields[t.id]=value
   elif isinstance(item,ast.FunctionDef):
    allowed={'__init__','__str__','__repr__','__eq__','__lt__','__len__','__add__','__sub__','__mul__','__call__','__contains__','__getitem__','__bool__'}
    if item.name.startswith('__') and item.name not in allowed:raise Invalid('Maxsus metod ruxsat etilmagan')
    fn=self.function(item);fn.owner=cls
    if not item.decorator_list:cls.fields[item.name]=fn
    elif len(item.decorator_list)==1:
     d=item.decorator_list[0]
     if isinstance(d,ast.Name) and d.id in ('staticmethod','classmethod','property','abstractmethod'):
      cls.fields[item.name]=Descriptor({'staticmethod':'static','classmethod':'class','property':'property','abstractmethod':'abstract'}[d.id],fn)
     elif isinstance(d,ast.Attribute) and isinstance(d.value,ast.Name) and d.attr=='setter' and type(cls.fields.get(d.value.id)) is Descriptor and cls.fields[d.value.id].kind=='property':
      cls.fields[d.value.id].setter=fn
     else:raise Invalid('Metod dekoratori')
    else:raise Invalid('Metod dekoratori')
   elif isinstance(item,ast.ClassDef):
    cls.fields[item.name]=self.make_class(item,[self.expr(b) for b in item.bases])
   else:raise Invalid('Sinf tanasi ruxsat etilmagan')
  for c in cls.order:
   for name in c.fields:
    _,field=self.class_lookup(cls,name)
    if type(field) is Descriptor and field.kind=='abstract':cls.abstract.add(name)
  return cls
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
   d={}
   for k,v in zip(n.keys,n.values):
    if k is None:
     src=e(v)
     if type(src) not in (dict,Counter,defaultdict):raise Invalid('** uchun lug‘at kerak')
     d.update(src)
    else:d[e(k)]=e(v)
    self.guard(d)
   return d
  if isinstance(n,ast.Set):return self.guard(set(e(x) for x in n.elts))
  if isinstance(n,(ast.ListComp,ast.SetComp,ast.DictComp)):
   old=self.frame;self.frame=Frame(old);result={} if isinstance(n,ast.DictComp) else set() if isinstance(n,ast.SetComp) else []
   def visit(i):
    self.tick()
    if i==len(n.generators):
     if isinstance(n,ast.DictComp):result[e(n.key)]=e(n.value)
     elif isinstance(n,ast.SetComp):result.add(e(n.elt))
     else:result.append(e(n.elt))
     self.guard(result);return
    g=n.generators[i]
    if g.is_async:raise Invalid('Async qo‘llanmaydi')
    for value in self.iterable(e(g.iter)):
     self.tick();self.assign(g.target,value)
     if all(e(c) for c in g.ifs):visit(i+1)
   try:visit(0);return result
   finally:self.frame=old
  if isinstance(n,(ast.List,ast.Tuple)):
   items=[]
   for x in n.elts:
    if isinstance(x,ast.Starred):items.extend(self.sequence(e(x.value)))
    else:items.append(e(x))
    self.guard(items)
   return items if isinstance(n,ast.List) else tuple(items)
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
    if type(a) is UserObject and type(o) in (ast.Eq,ast.NotEq,ast.Lt):
     ok,result=self.special(a,'__lt__' if type(o) is ast.Lt else '__eq__',[b]);result=(a is b) if not ok else result
     if type(o) is ast.NotEq:result=not result
    elif type(b) is UserObject and type(o) in (ast.In,ast.NotIn):
     ok,result=self.special(b,'__contains__',[a])
     if not ok:raise Invalid('Obyekt a’zoligi')
     if type(o) is ast.NotIn:result=not result
    else:result=C[type(o)](a,b)
    if not result:return False
    a=b
   return True
  if isinstance(n,ast.Slice):return slice(*(e(x) if x is not None else None for x in (n.lower,n.upper,n.step)))
  if isinstance(n,ast.Subscript):
   a=e(n.value)
   if type(a) is UserObject:
    ok,v=self.special(a,'__getitem__',[e(n.slice)])
    if ok:return v
    raise Invalid('Obyekt indeksi')
   if type(a) not in (str,list,tuple,dict,range,Counter,defaultdict,deque,array):raise Invalid('Indeks faqat satr yoki ketma-ketlik uchun')
   return self.guard(a[e(n.slice)])
  if isinstance(n,ast.JoinedStr):return self.guard(''.join(str(e(x)) for x in n.values))
  if isinstance(n,ast.FormattedValue):
   v=e(n.value); spec=e(n.format_spec) if n.format_spec else ''
   if len(spec)>20 or any(len(x)>3 or int(x)>200 for x in __import__('re').findall(r'\d+',spec)):raise Invalid('Format chegarasi')
   if n.conversion==114:v=repr(v)
   elif n.conversion==115:v=str(v)
   elif n.conversion==97:v=ascii(v)
   return self.guard(format(v,spec))
  if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and type(self.defined(n.value.id)) is SafeMath:
   if n.attr in MATH:return MATH[n.attr]
   raise Invalid('math atributi ruxsat etilmagan')
  if isinstance(n,ast.Attribute) and n.attr in ('args','__name__','closed'):
   v=e(n.value)
   if n.attr=='args' and type(v) in self.error_types:return self.guard(v.args)
   if n.attr=='__name__' and isinstance(v,type) and v in self.error_types:return v.__name__
   if n.attr=='closed' and type(v) is io.StringIO:return v.closed
   raise Invalid('Atribut ruxsat etilmagan')
  if isinstance(n,ast.Attribute) and n.attr in ('real','imag'):
   v=e(n.value)
   if type(v) in (int,float,complex):return getattr(v,n.attr)
  if isinstance(n,ast.Attribute):return self.attr(e(n.value),n.attr)
  if isinstance(n,ast.Call):
   args=[];kw={}
   for x in n.args:
    if isinstance(x,ast.Starred):args.extend(self.sequence(e(x.value)))
    else:args.append(e(x))
    if len(args)>1000:raise Invalid('Argumentlar chegarasi')
   for k in n.keywords:
    vals=e(k.value)
    pairs=vals.items() if k.arg is None and type(vals) in (dict,Counter,defaultdict) else [(k.arg,vals)]
    for key,value in pairs:
     if type(key) is not str or key in kw:raise Invalid('Kalitli argument xatosi')
     kw[key]=value
     if len(kw)>1000:raise Invalid('Argumentlar chegarasi')
   if not isinstance(n.func,(ast.Name,ast.Attribute)):return self.call_user(e(n.func),args,kw)
   if isinstance(n.func,ast.Name):
    name=n.func.id
    fn=self.defined(name)
    if any(fn is x for x in MATH.values() if callable(x)):return self.guard(fn(*args,**kw))
    if name in ('getattr','hasattr'):
     if kw or len(args) not in ((2,3) if name=='getattr' else (2,)) or type(args[0]) not in (UserObject,UserClass) or type(args[1]) is not str:raise Invalid('Ochiq obyekt atributi kerak')
     obj,key=args[:2]
     if key.startswith('_'):raise Invalid('Ichki atribut ruxsat etilmagan')
     try:value=self.attr(obj,key)
     except AttributeError:
      if name=='hasattr':return False
      if len(args)==3:return args[2]
      raise
     return True if name=='hasattr' else value
    if name=='dir':
     if kw or len(args)!=1 or type(args[0]) not in (UserObject,UserClass,SafeMath):raise Invalid('dir faqat ruxsat etilgan obyektlar')
     obj=args[0]
     if type(obj) is SafeMath:return sorted(MATH)
     cls=obj.cls if type(obj) is UserObject else obj
     names={k for c in cls.order for k in c.fields if not k.startswith('_')}
     if type(obj) is UserObject:names.update(k for k in obj.fields if not k.startswith('_'))
     return self.guard(sorted(names))
    if name=='callable' and len(args)==1 and not kw:return type(args[0]) in (UserFunction,UserClass,Bound) or any(args[0] is x for x in MATH.values() if callable(x)) or (type(args[0]) is UserObject and self.class_lookup(args[0].cls,'__call__')[0] is not None)
    if type(fn) in (UserFunction,UserClass,UserObject,Bound):return self.call_user(fn,args,kw)
    if name=='super':
     if args or kw or not self.method_stack:raise Invalid('super argumentlari')
     owner,obj=self.method_stack[-1]
     if owner is None or type(obj) not in (UserObject,UserClass):raise Invalid('super konteksti')
     return ParentRef(obj,owner)
    if name in ('str','repr') and len(args)==1 and not kw and (type(args[0]) is UserObject or name=='repr'):return self.display(args[0],name=='repr')
    if name=='type' and len(args)==1 and not kw and type(args[0]) is UserObject:return args[0].cls
    if name=='len' and len(args)==1 and not kw and type(args[0]) is UserObject:
     ok,result=self.special(args[0],'__len__',[])
     if not ok or type(result) is not int or result<0:raise TypeError('Obyekt uzunligi')
     return result
    if isinstance(fn,type) and fn in self.error_types:
     if kw or len(args)>16:raise Invalid('Istisno argumentlari')
     return fn(*args)
    if fn is io.StringIO:
     if kw or len(args)>1 or (args and type(args[0]) is not str):raise Invalid('StringIO argumentlari')
     return io.StringIO(self.guard(args[0]) if args else '')
    if fn in (Counter,defaultdict,deque,array) and any(fn is v for m in FACTORIES.values() for v in m.values()):
     if fn is array:
      if kw or not 1<=len(args)<=2 or args[0] not in ('b','B','h','H','i','I','l','L','q','Q','f','d'):raise Invalid('array tur kodi')
      return self.guard(array(args[0],self.sequence(args[1]) if len(args)==2 else []))
     if fn is defaultdict:
      if kw or not 1<=len(args)<=2 or args[0] not in (int,list,set,dict,None):raise Invalid('defaultdict factory')
      return self.guard(defaultdict(args[0],self.sequence(args[1]) if len(args)==2 else {}))
     if kw or len(args)>1:raise Invalid('Collection argumentlari')
     return self.guard(fn(self.sequence(args[0]) if args else []))
    if name in ('map','filter'):
     if kw or len(args)!=2:raise Invalid('map/filter argumentlari')
     f,source=args;source=self.iterable(source)
     def apply(v):
      if type(f) is UserFunction:return self.invoke(f,[v],{})
      if f in (int,float,str,bool,abs):return self.guard(f(v))
      if f is None and name=='filter':return v
      raise Invalid('map/filter funksiyasi')
     def generate():
      for v in source:
       self.tick();result=apply(v)
       if name=='map':yield result
       elif result:yield v
     return UserGenerator(self,generate(),self.frame)
    if name=='next':
     if kw or not 1<=len(args)<=2 or type(args[0]) is not UserGenerator:raise Invalid('next argumentlari')
     try:return next(args[0])
     except StopIteration:
      if len(args)==2:return args[1]
      raise
    if name=='input':
     if args or kw:raise Invalid('input() izohsiz ishlatilsin')
     try:return next(self.lines)
     except StopIteration:raise EOFError('Kiritish tugadi')
    if name=='print':
     if set(kw)-{'sep','end'}:raise Invalid('print faqat sep/end')
     sep=kw.get('sep',' ');end=kw.get('end','\n')
     self.out=self.guard(self.out+sep.join(self.display(x) for x in args)+end);return None
    if name=='pow':
     if len(args)!=2 or kw:raise Invalid('pow(a,b) ishlating')
     return self.calc(ast.Pow(),*args)
    if name=='isinstance' and len(args)==2 and not kw:
     allowed=self.error_types|{int,float,str,bool,complex,list,tuple,dict,set};k=args[1] if type(args[1]) is tuple else (args[1],)
     if any(not isinstance(x,type) or x not in allowed for x in k):raise Invalid('isinstance turi')
     return isinstance(args[0],args[1])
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
     if len(args)!=1 or set(kw)-{'reverse','key'} or ('reverse' in kw and type(kw['reverse']) is not bool):raise Invalid('sorted argumentlari')
     return self.guard(sorted(self.sequence(args[0]),**self.sort_kw(kw)))
    if name in ('list','tuple','set','dict'):
     if len(args)>1 or (kw and name!='dict'):raise Invalid('Iterable argumentlari')
     typ={'list':list,'tuple':tuple,'set':set,'dict':dict}[name]
     return self.guard(typ(self.sequence(args[0]) if args else (),**kw))
    if name in ('sum','min','max') and args and type(args[0]) is UserGenerator:args[0]=self.sequence(args[0])
    if name in BUILT:return self.guard(BUILT[name](*args,**kw))
   if isinstance(n.func,ast.Attribute):
    attr=n.func.attr
    if isinstance(n.func.value,ast.Name) and type(self.defined(n.func.value.id)) is SafeMath:
     if attr not in MATH or not callable(MATH[attr]):raise Invalid('math funksiyasi ruxsat etilmagan')
     return self.guard(MATH[attr](*args,**kw))
    v=e(n.func.value)
    if type(v) in (UserObject,UserClass,ParentRef):return self.call_user(self.attr(v,attr),args,kw)
    if type(v) is io.StringIO and attr in ('read','readline','tell','seek','close'):
     if kw or len(args)>1 or (args and (type(args[0]) is not int or abs(args[0])>8192)):raise Invalid('Oqim chegarasi')
     return self.guard(getattr(v,attr)(*args))
    if type(v) in COL_METHODS and attr in COL_METHODS[type(v)]:
     if attr in ('extend','extendleft','update','union','intersection','difference','symmetric_difference') and args:args=[self.sequence(x) for x in args]
     if attr=='sort':kw=self.sort_kw(kw)
     if attr=='rotate' and args and (type(args[0]) is not int or abs(args[0])>100000):raise Invalid('rotate chegarasi')
     if attr=='elements':
      if args or kw or sum(max(0,x) for x in v.values())>1000:raise Invalid('Counter elements chegarasi')
      return list(v.elements())
     result=getattr(v,attr)(*args,**kw)
     self.guard(v)
     if attr in ('keys','values','items'):return self.guard(list(result))
     return self.guard(result)
    if type(v) is str and attr in METHODS:
     if attr=='replace' and len(args)>=2 and len(v)*max(1,len(args[1]))>200000:raise Invalid('Almashtirish chegarasi')
     return self.guard(getattr(v,attr)(*args,**kw))
   raise Invalid('Funksiya ruxsat etilmagan')
  raise Invalid('Qo‘llanmaydigan ifoda: '+type(n).__name__)
 def sort_kw(self,kw):
  if set(kw)-{'key','reverse'} or ('reverse' in kw and type(kw['reverse']) is not bool):raise Invalid('sort argumentlari')
  result=dict(kw);key=result.get('key')
  if key is not None:
   if type(key) is UserFunction:result['key']=lambda x:self.invoke(key,[x],{})
   elif key not in (int,float,str,bool,abs):raise Invalid('sort key funksiyasi')
  return result
 def assign(self,t,v):
  if isinstance(t,ast.Name) and not t.id.startswith('_'):self.target_frame(t.id).values[t.id]=self.guard(v)
  elif isinstance(t,(ast.Tuple,ast.List)):
   values=list(self.sequence(v));stars=[i for i,x in enumerate(t.elts) if isinstance(x,ast.Starred)]
   if not stars:
    if len(t.elts)!=len(values):raise Invalid('Unpacking uzunligi')
    for a,b in zip(t.elts,values):self.assign(a,b)
   elif len(stars)==1 and len(values)>=len(t.elts)-1:
    k=stars[0];tail=len(t.elts)-k-1
    for a,b in zip(t.elts[:k],values[:k]):self.assign(a,b)
    self.assign(t.elts[k].value,values[k:len(values)-tail])
    if tail:
     for a,b in zip(t.elts[k+1:],values[-tail:]):self.assign(a,b)
   else:raise Invalid('Unpacking shakli')
  elif isinstance(t,ast.Attribute):self.setattr_user(self.expr(t.value),t.attr,v)
  elif isinstance(t,ast.Subscript):
   obj=self.expr(t.value);key=self.expr(t.slice)
   if type(obj) not in (list,dict,Counter,defaultdict,array,deque):raise Invalid('O‘zgarmas qiymat')
   if isinstance(key,slice):
    if type(obj) is not list:raise Invalid('Slice assignment faqat list')
    v=list(self.sequence(v))
   obj[key]=v;self.guard(obj)
  else:raise Invalid('Qiymat berish shakli qo‘llanmaydi')
 def match(self,p,v):
  self.tick()
  if isinstance(p,ast.MatchValue) and isinstance(p.value,(ast.Constant,ast.UnaryOp)):return v==self.expr(p.value)
  if isinstance(p,ast.MatchSingleton):return v is p.value
  if isinstance(p,ast.MatchAs) and p.pattern is None and p.name is None:return True
  if isinstance(p,ast.MatchOr):return any(self.match(x,v) for x in p.patterns)
  raise Invalid('Faqat literal, | va _ match naqshlari')
 def is_user_error(self,exc):
  return type(exc) in self.error_types or isinstance(exc,CATCHABLE) and not isinstance(exc,(Invalid,LoopBreak,LoopContinue,Returned))
 def exception_value(self,value):
  if isinstance(value,type) and value in self.error_types:return value()
  if type(value) in self.error_types:return value
  raise Invalid('Istisno turi ruxsat etilmagan')
 def handler_matches(self,h,exc):
  if h.type is None:return True
  val=self.expr(h.type);types=val if type(val) is tuple else (val,)
  if any(not isinstance(t,type) or t not in self.error_types for t in types):raise Invalid('except turi ruxsat etilmagan')
  return isinstance(exc,types)
 def block(self,nodes):
  for value in self.flow(nodes):raise Invalid('yield faqat generator ichida')
 def flow(self,nodes):
  for n in nodes:
   self.tick()
   if isinstance(n,ast.Assign):
    v=self.expr(n.value)
    for t in n.targets:self.assign(t,v)
   elif isinstance(n,ast.AugAssign) and isinstance(n.target,(ast.Name,ast.Subscript,ast.Attribute)):self.assign(n.target,self.calc(n.op,self.expr(n.target),self.expr(n.value)))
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
   elif isinstance(n,ast.Import):
    for x in n.names:
     if x.name!='math':raise Invalid('Import ruxsat etilmagan')
     self.assign(ast.Name(id=x.asname or x.name),SafeMath())
   elif isinstance(n,ast.ImportFrom) and n.level==0 and n.module=='math':
    for x in n.names:
     if x.name not in MATH:raise Invalid('math importi ruxsat etilmagan')
     self.assign(ast.Name(id=x.asname or x.name),MATH[x.name])
   elif isinstance(n,ast.ImportFrom) and n.level==0 and n.module=='abc':
    for x in n.names:
     if x.name not in ('ABC','abstractmethod'):raise Invalid('ABC importi')
     self.assign(ast.Name(id=x.asname or x.name),ABC_MARKER if x.name=='ABC' else ABC_METHOD)
   elif isinstance(n,ast.ImportFrom) and n.level==0 and n.module in FACTORIES:
    for x in n.names:
     if x.name not in FACTORIES[n.module]:raise Invalid('Import ruxsat etilmagan')
     self.assign(ast.Name(id=x.asname or x.name),FACTORIES[n.module][x.name])
   elif isinstance(n,ast.ClassDef):
    bases=[self.expr(b) for b in n.bases]
    if len(bases)==1 and isinstance(bases[0],type) and bases[0] in self.error_types:
     if n.keywords or n.decorator_list or n.name.startswith('_') or not all(isinstance(x,ast.Pass) for x in n.body) or len(self.error_types)>=48:raise Invalid('Faqat sodda istisno sinfi')
     cls=type(n.name,(bases[0],),{});self.error_types.add(cls)
    else:cls=self.make_class(n,bases)
    self.assign(ast.Name(id=n.name),cls)
   elif isinstance(n,ast.Assert):
    if not self.expr(n.test):raise AssertionError(self.expr(n.msg)) if n.msg else AssertionError()
   elif isinstance(n,ast.Raise):
    if n.exc is None:
     exc=sys.exc_info()[1]
     if exc is None or not self.is_user_error(exc):raise Invalid('Faol istisno yo‘q')
     raise exc
    exc=self.exception_value(self.expr(n.exc))
    if n.cause is not None:
     cause=self.expr(n.cause)
     raise exc from (None if cause is None else self.exception_value(cause))
    raise exc
   elif isinstance(n,ast.Try):
    fatal=False
    try:
     try:yield from self.flow(n.body)
     except Exception as exc:
      if not self.is_user_error(exc):raise
      handled=False
      for h in n.handlers:
       if self.handler_matches(h,exc):
        handled=True
        if h.name:self.assign(ast.Name(id=h.name),exc)
        try:yield from self.flow(h.body)
        finally:
         if h.name:self.target_frame(h.name).values.pop(h.name,None)
        break
      if not handled:raise
     else:yield from self.flow(n.orelse)
    except Invalid:fatal=True;raise
    finally:
     if not fatal:yield from self.flow(n.finalbody)
   elif isinstance(n,ast.With):
    streams=[]
    try:
     for item in n.items:
      stream=self.expr(item.context_expr)
      if type(stream) is not io.StringIO:raise Invalid('Faqat xotira oqimi ruxsat etilgan')
      stream.__enter__();streams.append(stream)
      if item.optional_vars:self.assign(item.optional_vars,stream)
     yield from self.flow(n.body)
    finally:
     for stream in reversed(streams):stream.close()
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
