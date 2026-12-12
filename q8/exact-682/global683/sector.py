"""Canonical incidences for a double or single deficit, with 6:1 payments."""
from fifth import *
class Dry(Fifth):
 # Used only when every contact of this one root is pure.
 @cache
 def rawface(self,q):
  return [v for v in self.thresholds(self.p(q,11)+[self.m(f)for f in es(q)],11)[4:]for _ in range(6)]
 @cache
 def balance(self,x,allowed=255):
  return [-self.one]*24
def axis(r,key):
 R=[r.z(q)for e,q,h in r.qset if q[2]<=5]
 if key[0]=='C':
  for v in R:r.add(-v)
  r.add(r.z(Q(8,0,6)))
  for h in (4,5):r.add(r.z(Q(1<<h,0,int(key[1]))))
  for x in (0,1):
   for h in (3,4,5):
    l=3+(h-3+(1 if x==0 or int(key[2]) else 2))%3
    r.add(-r.edge(E(flip(x,h),l)))
 if key[0]=='R':
  k=int(key[1])
  r.add(r.z(Q(8,0,4)))
  if k==2:r.add(r.thresholds(R,2)[1])
  elif k:
   r.add(-r.thresholds(R,2)[1])
   r.add(r.z(Q(16,0,6)));r.add(r.z(Q(32,0,k)))
 if key[0]=='M':
  k=int(key[1]);i=int(key[2]);q=Q(8,0,k)
  r.add(r.z(q));r.add(r.low(vs(q)[i]))
  if len(key)>3:
   if key[3]=='r':r.add(*R)
   elif key[3]=='c':
    for v in R:r.add(-v)
   elif key[3]=='s':r.add(-r.edge(E(4,6)))
   elif key[3]=='d':r.add(-r.edge(E(4,7)))
def build_sector(key):
 s=int(key[0]);n=int(key[1]);pure=key[2]!='M'
 r=Dry()if pure else Fifth()
 for x in range(256):
  d=r.degmiss(x);r.add(d[1]);r.add(-d[4])
 if n:r.add(-r.thresholds([r.low(x)for x in range(256)],n+1)[-1])
 r.activate(s)
 if pure:
  for _,q,_ in r.qset:
   for x in vs(q):r.add(-r.z(q),-r.low(x))
 axis(r,key[2:])
 r.award5(s,6 if s else 37)
 if not key.endswith('x'):insist(r,3 if n>3 or n==0 else 2)
 return r
def probe(key,budget):
 t=time.monotonic();r=build_sector(key)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(budget);ok=sol.solve_limited()
  print('case',key,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model());r.show(M,[q for _,q,_ in r.qset])
   for e,q,p,cnt,score,fees in r.data:
    if r.z(q)in M:print('score',q,sum(m in M for m in p),[sum(m in M for m in t)for t in cnt],sum(m in M for m in score),'fees',sum(m in M for m in fees))
   fn='isolated/sector'+str(key)+'.hex'
   Path(fn).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
   print(fn)
if __name__=='__main__':probe(sys.argv[1],int(sys.argv[2]))
