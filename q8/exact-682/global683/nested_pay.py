from propagate import *
def split(key):
 op=key[3:];base=key[:3]
 r=augment(formula(base),base)
 h=3;k=int(key[2])if base[0]=='S' else 6
 curr=Q(8,0,k)
 T=(8,0)
 for e,q,p,cs,score in r.data:
  if q==curr:break
 else:assert False
 own=(0,0,2)
 raw=[]
 for v in {a for a,b,c in r.qset}:
  r.add(-r.t(v)[1],*[-r.edge(E(y,j)) for y in (v[0],v[0]+1)for j in (6,7,3,4,5)if y!=1<<j])
 for u in [own]+[q for e,q,h in r.qset]:
  d=r.thresholds(r.p(u,13)+[r.m(f)for f in es(u)],13)[4:]
  raw.extend(r.AND([r.z(u),t])for t in d)
 r.add(-r.thresholds(raw,9)[-1])
 if op[0]=='X':
  for l,m in zip((3,4,5),op[1:]):
   y=Q(1<<l,0,6 if l==3 else 7)
   r.add(r.amount(y)[0]if m=='1'else -r.amount(y)[0])
 if op[0]=='Y':
  t=int(op[1]);S=es(curr)
  marks=[r.AND([r.m(f),-r.thin(f)[0]])for f in S]
  if t<4:
   r.add(marks[t])
  else:
   for a in marks:r.add(-a)
   if t>4:
    f=S[t-4];x,i=f
    r.add(*(r.AND([r.o(f,j),r.high(E(flip(x,j),i)),r.alive(E(flip(x,j),i)),-r.thin(E(flip(x,j),i))[0]])for j in range(8)if j not in curr[1:]))
 if op[0]=='Z':
  mask=int(op[1])
  # additional R contacts of the root
  zs=[r.z(u)for _,u,h in r.qset if u[2]<=5 and u!=curr]
  seq=r.thresholds(zs,2)
  if mask:r.add(seq[mask-1])
  if mask<2:r.add(-seq[mask])
 return r
def bench(key,lim=80000):
 t=time.monotonic();r=split(key)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(lim);ok=sol.solve_limited()
  print('case',key,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model())
   r.show(M,[q for e,q,h in r.qset])
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),[sum(v in M for v in c)for c in cs],sum(v in M for v in score))
   Path('qualities/'+key+'.hex').write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':bench(sys.argv[1],int(sys.argv[2]))
