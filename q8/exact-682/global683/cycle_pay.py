from split_pay import construct
from local import *
import sys,time
from pathlib import Path
def cycle(same,k):
 r=construct(2,6)
 for h in (4,5):r.add(r.z(Q(1<<h,0,k)))
 for x in (0,1):
  for h in (3,4,5):
   l=3+(h-3+(1 if x==0 or same else 2))%3
   r.add(-r.edge(E(flip(x,h),l)))
 return r
def trial(same,k,lim=150000):
 t=time.monotonic();r=cycle(same,k)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(lim);ok=sol.solve_limited()
  print('case',same,k,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model())
   r.show(M,[q for e,q,h in r.qset])
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),[sum(v in M for v in c)for c in cs],sum(v in M for v in score))
   Path('qualities/C%d%d.hex'%(same,k)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':trial(*map(int,sys.argv[1:]))
