"""U and D constraints for the whole cube, around a deficient face."""
from qualifier import *
def insist(r,upper):
 occ=[]
 for x in range(256):
  for i in range(8):
   if x>>i&1:continue
   a=(x,i)
   r.add(r.edge(a),*(r.AND([r.edge(f)for f in es(q)if f!=a])for q in adj(a)))
   occ.extend(r.AND([b,-r.t(a)[0]])for b in r.b(a))
 r.add(-r.thresholds(occ,upper+1)[-1])
def star(idle=2,scope=0):
 r=TestStar()
 r.qset=list(root(r))
 for x in range(256):
  r.pure(x)
  for i in range(8):r.add(*[-r.edge(E(x,j))for j in range(8)if i!=j])
 for x in (0,1):r.add(-r.edge(E(2+x,6+x)))
 for k in [1,2]:r.add(-r.p((0,0,k))[3])
 insist(r,idle)
 qs=sorted({u for _,u,_ in r.qset})
 if scope>=1:
  qs=sorted({u for v in [(0,0,k)for k in (1,2)]+qs for f in es(v)for u in adj(f)})
 if scope>=2:
  qs=sorted({u for x in range(256)if x.bit_count()<=scope-1 for i,j in combinations(range(8),2)for u in [Q(x,i,j)]})
 raw=[]
 for u in qs:
  d=r.thresholds(r.p(u,13)+[r.m(f)for f in es(u)],13)[4:]
  raw.extend(r.AND([r.z(u),t])for t in d)
 r.add(-r.thresholds(raw,9)[-1])
 return r
def mk(key):
 if len(key)==2:return star(*map(int,key))
 from share_check import formula
 r=formula(key[:3])
 if key.endswith('a'):
  from propagate import augment
  augment(r,key)
 insist(r,2)
 return r
def run(key,lim):
 t=time.monotonic();r=mk(key)
 print(key,'size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(lim);ok=sol.solve_limited()
  print('case',key,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model())
   r.show(M,[q for e,q,h in r.qset])
   Path('qualities/I'+key+'.hex').write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]))
