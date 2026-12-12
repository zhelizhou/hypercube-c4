from reciprocal import *
def makel(pure=0,k=1):
 total=[]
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
  total=r.merge(total,r.net(q),max(1,6*k+1))
  r.p(q)
 r.add(-total[6*k]);return r

if __name__=='__main__':
 for pure in (1,0):
  for k in range(1,7):
   r=makel(pure,k)
   with Solver(name='cadical195',bootstrap_with=r.cls)as s:
    s.conf_budget(180000); ok=s.solve_limited();print('sat',pure,k,ok,s.accum_stats())
    if ok:
     r.show(s.get_model(),[Q(1<<a,0,3) for a in (4,5)])
     break
