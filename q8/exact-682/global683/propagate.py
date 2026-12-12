"""Local consequences of low payment, for the pure weighted star."""
from share_check import *
from local import *
def augment(r,key,depth=0):
 raw=[];net=[]
 for (T,q,h),(_,u,c,cs,score) in zip(r.qset,r.data):
  assert q==u
  z=r.z(q);side=es(q)
  full=[];occ=[]
  for j in range(8):
   if j in q[1:]:continue
   f=r.AND(r.edge(E(x,j))for x in vs(q))
   full.append(f)
   O=[r.o(e,j)for e in side];occ+=O
   r.add(-z,-f,*O)
  shared=r.thresholds([r.t(e)[1]for e in side],4)
  t=r.t(T)[1]
  fs=r.thresholds(full,6)
  ct=r.thresholds(occ,10)
  other=[f for f in side if f!=T]
  multi=r.thresholds([r.m(f)for f in side],4)
  d=r.thresholds(r.p(q,13)+[r.m(f)for f in side],13)[4:]
  raw.extend(r.AND([z,v])for v in d)
  for l in range(6):
   r.add(-z,-fs[l],ct[l])
   if l<3:r.add(-z,-shared[l],fs[2+l])
   if l<2:r.add(-z,fs[l])
   if l>=2:r.add(-z,-fs[l],shared[0],d[2*l-3])
  for l in range(5):
   r.add(-z,-ct[l+4],d[l])
   r.add(-z,-ct[l+3],t,d[l])
  # t=1 and D<=1 is a fully linked incidence. An R incidence on a
  # nonshared side needs at least two unless M lies on the square.
  r.add(-z,-multi[1],d[3]);r.add(-z,-multi[2],d[7])
  r.add(-z,-multi[0],-multi[1],c[3])
  r.add(-z,-d[0],multi[0],c[2]);r.add(-z,-d[1],multi[0],c[5])
  for i in range(1,7):
   r.add(-z,-d[i-1],multi[0],c[3*i-1])
   if i>=2:r.add(-z,-d[i-1],multi[1],c[3*i-5])
  if q[2]<=5:
   r.add(-z,d[0]);r.add(-z,t,d[1])
  # zero through a non-centre: D=0 iff the net vanishes unless a D=1 centre is paid.
  r.add(-z,-d[1],c[1])
  r.add(-z,-d[0],c[0],multi[0])
  r.add(-z,-d[0],c[0],t)
  r.add(-z,-d[0],c[0],-r.m(T),-r.high(T))
  # every O must be unique and fully connected if D=0, or D=1 and T has t=1
  for j,f in zip((j for j in range(8)if j not in q[1:]),full):
   O=[r.o(e,j)for e in side]
   ok=r.AND([r.OR([f,-r.OR(O)]),-r.thresholds(O,2)[1]])
   r.add(-z,d[0],ok)
   r.add(-z,t,d[1],ok)
  for i,v in enumerate(cs[0]):
   r.add(-z,-v,ct[i+1])
  for f in side:
   x,i=f
   for j in range(8):
    if j in q[1:]:continue
    a=E(flip(x,j),i)
    trigger=r.AND([z,r.o(f,j),r.high(a),r.alive(a)])
    for pa in adj(a):
     l=next(y for y in pa[1:]if y!=i)
     if l==j:continue
     for e1 in es(Q(x,i,l)):
      if e1!=f:r.add(-trigger,-r.z(pa),r.edge(e1))
    if depth:
     # a is fully marked: the remaining D is at most 8.
     for pa in adj(a):
      r.add(-trigger,-r.z(pa),-r.p(pa,12)[11])
 r.add(-r.thresholds(raw,9)[8])
 return r
def trial(key,lim,depth=0):
 t=time.monotonic();r=augment(formula(key),key,depth)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(lim);ok=sol.solve_limited()
  print('case',key,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model())
   r.show(M,[q for e,q,h in r.qset])
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),[sum(v in M for v in c)for c in cs],sum(v in M for v in score))
   Path('qualities/B'+key+'.hex').write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':trial(sys.argv[1],*map(int,sys.argv[2:]))
