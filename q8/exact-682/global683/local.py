from itertools import combinations,product
from functools import lru_cache as memo
def Solver(*args,**kwargs):
 # Certificate replay uses only the standard library. Generation requires python-sat.
 from pysat.solvers import Solver as Backend
 return Backend(*args,**kwargs)
from collections import Counter
def flip(x,i):return x^(1<<i)
def E(x,i):return (x&~(1<<i),i)
def Q(x,i,j):return (x&~(1<<i|1<<j),min(i,j),max(i,j))
def es(q):
 x,i,j=q;return E(x,i),E(x,j),E(flip(x,j),i),E(flip(x,i),j)
def vs(q):
 x,i,j=q;return x,flip(x,i),flip(flip(x,i),j),flip(x,j)
def adj(e):
 x,i=e;return [Q(x,i,j) for j in range(8) if i!=j]
class Test:
 def __init__(self):
  self.cls=[];self.n=0;self.one=self.new();self.add(self.one)
  for x in range(256):
   for i in range(8):
    for j in range(i):
     if x&(1<<i|1<<j)==0:
      self.add(*[-self.edge(e) for e in es((x,j,i))])
 def new(self):self.n+=1;return self.n
 def add(self,*r):
  if self.one in r and self.cls:return
  self.cls.append([s for s in r if s!=-self.one])
 def AND(self,a):
  a=set(a)
  if -self.one in a:return -self.one
  a.discard(self.one)
  if len(a)==0:return self.one
  if len(a)==1:return next(iter(a))
  v=self.new()
  for b in a:self.add(-v,b)
  self.add(v,*[-b for b in a])
  return v
 def OR(self,a):return -self.AND([-v for v in a])
 def thresholds(self,ar,n):
  b=[self.one]+[-self.one]*n
  for a in ar:b=[self.one]+[self.OR([b[i],self.AND([a,b[i-1]])]) for i in range(1,n+1)]
  return b[1:]
 @memo(None)
 def edge(self,e):return self.new()
 @memo(None)
 def z(self,q):return self.AND(-self.edge(e) for e in es(q))
 @memo(None)
 def o(self,e,a):
  x,i=e;return self.AND([-self.edge(e),-self.edge(E(flip(x,a),i)),self.edge(E(x,a)),self.edge(E(flip(x,i),a))])
 @memo(None)
 def t(self,e):return self.thresholds([self.z(q) for q in adj(e)],2)
 @memo(None)
 def b(self,e):return [self.o(e,j) for j in range(8) if j!=e[1]]
 @memo(None)
 def pure(self,x):
  for a in combinations(range(8),4):self.add(*(self.edge(E(x,i)) for i in a))
 @memo(None)
 def p(self,q,n=8):
  # exact in quarter units when pure
  seq=[]
  for e in es(q):
   a,t=self.t(e)
   for v in self.b(e):
    seq+=[v,self.AND([v,-t])]
  return self.thresholds(seq,n)
 def price(self,q):
  for x in vs(q):self.pure(x)
  return self.p(q)
 def start(self,both=True):
  for k in range(1,8):
   if k<=2:
    q=(0,0,k);self.add(self.z(q));self.price(q)
    if k==1 or both:self.add(-self.p(q)[3])
   elif k<=5:self.add(self.o((0,0),k))
   else:self.add(self.edge(E(1<<k,0)))
 def near(self,lim=4):
  qs=set()
  for k in range(3,6):
   e=(1<<k,0);self.add(self.t(e)[0])
   for q in adj(e):
    if k in q[1:]:continue
    self.add(-self.z(q),-self.price(q)[lim]);qs.add(q)
  return sorted(qs)
 def show(self,model,qs):
  M=set(model)
  def lab(x):return ''.join(str(i) for i in range(8) if x>>i&1) or '*'
  def miss(x):return ''.join(str(i) for i in range(8) if self.edge(E(x,i)) not in M)
  def hist(e):
   x,i=e
   return ''.join(str(sum((v in M)<<k for k,v in enumerate([self.edge(E(x,j)),self.edge(E(flip(x,i),j)),self.edge(E(flip(x,j),i))]))) if j!=i else '.' for j in range(8))
  for q in [(0,0,1),(0,0,2)]+list(qs):
   if self.z(q) in M:print(lab(q[0]),q[1:],sum(v in M for v in self.p(q)),*(miss(x) for x in vs(q)),*(hist(e) for e in es(q)))
 def run(self,qs):
  print(self.n,len(self.cls),flush=True)
  with Solver(name='cadical195',bootstrap_with=self.cls) as s:
   ok=s.solve();print(ok,s.accum_stats(),flush=True)
   if ok:self.show(s.get_model(),qs)
   return ok
if __name__=='__main__':
 for both in (True,False):
  for lim in (4,5,6):
   r=Test();r.start(both);qs=r.near(lim)
   if r.run(qs):break
