import sys
sys.path.insert(0,'review')
from starflow import Hall
from local import *
from functools import cache
class FullStar(Hall):
 @cache
 def failed(self,e,q):
  x,i=e;k=next(j for j in q[1:]if j!=i)
  return self.OR([super().failed(e,q)]+[self.AND([self.o(e,h),-self.edge(E(flip(v,k),h))])for h in range(8)if h not in (k,i)for v in(x,flip(x,i))])
def free(mode,lim=70000,n=2):
 r=FullStar() if mode>=2 else Hall()
 for k in range(1,8):
  if k<=2:r.add(r.z((0,0,k)))
  if k in (3,4,5):
   r.add(r.o((0,0),k));r.add(r.t((1<<k,0))[0])
   for i in (1,2):
    for x in (0,1):r.add(r.edge(E(x^(1<<k),i)))
    for x in (0,1):r.add(r.edge(E(x^(1<<i),k)))
    r.add(r.edge(E(1<<k|1<<i,0)))
  if k in (6,7):
   for x in (0,1):r.add(r.edge(E(x,k)))
   r.add(r.edge(E(1<<k,0)))
 for i in (1,2):
  for x in vs((0,0,i)):r.pure(x)
 qs=r.qs={Q(1<<a,0,k) for a in (3,4,5)for k in range(3,8)if k!=a}
 terms=[]
 for q in sorted(qs):
  for x in vs(q):r.pure(x)
  if mode:
   for e in es(q):
    for s in adj(e):
     for x in vs(s):r.pure(x)
   v=r.charge(q)
  else:v=r.thresholds(r.p(q)+[r.m(e)for e in es(q)],6)[4:]
  terms.extend(r.AND([r.z(q),h])for h in v)
 r.add(-r.thresholds(terms,n)[-1]);print(r.n,len(r.cls))
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print(mode,ok,s.accum_stats())
  if ok:r.show(s.get_model(),qs)
if __name__=='__main__':free(*map(int,sys.argv[1:]))
