"""Three positive four-degree vertices sharing a component, and the half-share test."""
from component import *
def half(v):
 r=Double();X=(0,1,2,3)
 for i in range(8):r.add((-1 if i<4 else 1)*r.edge((0,i)))
 r.paid_root(v)
 term=[];touch={}
 for i,j in combinations(X,2):
  q=(0,i,j);V=vs(q);G=[E(0,j),E(0,i),E(1<<i,j),E(1<<j,i)]
  costs={}
  for kind,items in menu().items():
   n=sum(kind)
   for d,w,exc,m in items:
    c=12*d//n
    if c>36-12*v:continue
    match=r.AND([r.z(q)]+[k for (a,t,b),x,e in zip(w,V,G)for k in(r.r(x)[a],r.tval(e)[t],r.bval(e)[b])])
    costs.setdefault(c,[]).append(match)
  ff={c:r.OR(L)for c,L in costs.items()}
  r.add(-r.z(q),*ff.values())
  for x in V[1:]:touch.setdefault(x,[]).append(r.AND([r.r(x)[4],r.z(q)]))
  term.extend(r.OR(m for c,m in ff.items()if c>=k)for k in range(1,37-12*v))
 if not v:
  z=r.thresholds(term,37);r.add(z[35]);r.add(-z[36])
 r.add(r.thresholds([r.OR(a)for a in touch.values()],2)[1])
 return r
def flexible(key):
 if key.startswith('h'):return half(int(key[1:]))
 y,z=map(int,key.split('-'));C={0,y,z}
 r=Double()
 for i in range(8):r.add((-1 if i<4 else 1)*r.edge((0,i)))
 for x in C:r.add(r.r(x)[4])
 for x in (y,z):
  r.add(*(r.z((0,i,j))for i,j in combinations(range(4),2)if x in vs((0,i,j))))
 qs=sorted({Q(x,i,j)for x in C for i,j in combinations(range(8),2)if (0 not in vs(Q(x,i,j)) or j<4)})
 needs={};claims=[];total=[]
 paid={x:[]for x in C};support={x:[]for x in C}
 for q in qs:
  n=sum(v in C for v in vs(q))
  lim=3+3*n
  x=next(v for v in vs(q)if v in C)
  i,j=q[1:]
  V=x,flip(x,i),flip(flip(x,i),j),flip(x,j)
  G=E(x,j),E(x,i),E(flip(x,i),j),E(flip(x,j),i)
  scores={};money={v:{}for v in V if v in C}
  for d,w,exc,m in menu()[tuple(v in C for v in V)]:
   if d>lim:continue
   match=r.AND([r.z(q)]+[k for (a,t,b),v,e in zip(w,V,G)for k in(r.r(v)[a],r.tval(e)[t],r.bval(e)[b])])
   if exc and m:
    # A missing subtraction would make 6L at least 12; here n<=2 and lim<=9.
    assert lim<12
    for k in m:r.add(-match,r.bad(G[k],q))
   scores.setdefault(d,[]).append(match)
   for k,v in enumerate(V):
    if v not in C:continue
    before=w[k-1];a,t,b=w[k];f,u,c=w[(k+1)%4]
    h=price(a,t,u,before[0],f,b,c)
    money[v].setdefault(h,[]).append(match)
  flags={d:r.OR(T)for d,T in scores.items()}
  r.add(-r.z(q),*flags.values())
  bill=[r.OR(m for d,m in flags.items()if d>=u)for u in range(1,lim+1)]
  total+=bill
  for v,a in money.items():
   w={k:r.OR(T)for k,T in a.items()}
   paid[v].extend(r.OR(m for d,m in w.items()if d>=u)for u in range(1,13))
   support[v]+=bill*(12//n)
  contacts(r,q,needs,False)
  claims.append(r.OR(r.AND([r.z(q),r.centre(e),-r.bad(e,q)])for e in G))
 for x in C:
  waste=[-v for v in reversed(r.thresholds(paid[x],24))]
  r.add(-waste[6])
  total+=waste[:6];support[x]+=waste[:6]*12
  r.add(r.thresholds(support[x],36)[-1])
 a=r.thresholds(total,13)
 r.add(a[11]);r.add(-a[12])
 r.add(r.thresholds(claims,2)[1],r.thresholds([r.OR(T)for T in needs.values()],3)[2])
 return r
def run(key):
 t=time.monotonic();r=flexible(key)
 print('size',key,r.n,len(r.cls),time.monotonic()-t,flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(70000);ok=s.solve_limited()
  print('%s %s %d %.2f'%(key,ok,s.accum_stats()['conflicts'],time.monotonic()-t),flush=True)
if __name__=='__main__':
 import multiprocessing as mp
 menu()
 with mp.get_context('fork').Pool(4,maxtasksperchild=1)as pool:pool.map(run,sys.argv[1:] or ['h3','h0','1-2','1-3','1-6','3-5','3-12'],chunksize=1)
