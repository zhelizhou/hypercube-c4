from reciprocal import *
def make0(pure=0):
 r=Bid();r.refine=True
 x=(0,0);y=(8,0)
 for e,J in [(x,(1,2)),(y,(6,7))]:
  r.add(r.m(e))
  for j in J:
   q=Q(e[0],0,j)
   r.add(r.z(q));r.add(-r.failed(e,q))
  for j in (3,4,5):r.add(r.o(e,j));r.add(r.t((e[0]^(1<<j),0))[0])
  for v in (e[0],e[0]+1):r.add(r.isfive(v))
 for a in (4,5):
  q=Q(1<<a,0,3)
  r.add(r.z(q))
  if pure:
   for v in vs(q):r.pure(v)
  r.add(-r.net(q)[0])
  r.p(q)
 return r
def study(pure):
 r=make0(pure)
 print(pure,r.n,len(r.cls))
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  ok=s.solve();print('sat',ok,s.accum_stats())
  if ok:
   M=set(s.get_model())
   r.show(M,[Q(1<<a,0,3) for a in (4,5)])
if __name__=='__main__':
 for j in (1,0):study(j)
