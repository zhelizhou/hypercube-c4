from spare import *
from four_zero import Zero
from itertools import combinations
from functools import cache
class Tall(Zero):
 @cache
 def bval(self,e):return self.exact(tuple(self.b(e)),5)
@cache
def smallrows():
 a=[s for s in lowrows() if s[2]<=6]
 assert max(b for row,n,p,v in a for r,t,b in row)<=5 and min(p for _,_,p,_ in a)==0
 return a
def contacts(r,q,touched,precise=True):
 i,j=q[1:]
 for e in es(q):
  x,a=e;k=i if a==j else j
  for h in range(8):
   if h in (i,j):continue
   A=E(flip(x,h),a)
   use=r.AND([r.z(q),r.o(e,h),r.strong(A)])
   if precise:r.add(-use,-r.strong(e))
   if not x:
    flag7=r.AND(r.edge(g)for g in es(Q(A[0],a,k))if g!=A)
    others=r.AND([r.r(v)[3]for v in vs(q)if v])
    clear=r.AND([r.tval(e)[2],others,flag7]+[-r.centre(g)for g in es(q)])
    use=r.AND([use,-clear])
   touched.setdefault(e,[]).append(use)
def root(typ,goal,waste=0,extra=0):
 # zero: allow W=0 even with some D(w)=2. Y: X0=0, V=0; d=2 no rebate allowed once
 # one: allow W=1 no Y, no D=2 unless D0 opposite, D1 other <=1; q mixed cost.
 r=Tall()
 for i in range(8):r.add((-1 if i<4 else 1)*r.edge((0,i)))
 r.paid_root(waste)
 touched={};cm=[];wa=[];wb=[];ha=[];cc=[]
 for i,j in PAIR:
  q=(0,i,j);V=vs(q);G=es(q);U=G[1],G[0],G[3],G[2]
  extraM={}
  for e in es(q):
   m=r.AND([r.z(q),r.centre(e)])
   passing=r.AND([m,-r.bad(e,q)])
   high=r.OR(r.deficit(w,e) for w in adj(e) if w!=q)
   extraM[e]=high
   if typ in ('one','y','zero'):
    # no Y, opposite must have at most one.
    for w in adj(e):
     if w==q:continue
     # y: d1 may pair high; only demand this condition if q=D2
     small=r.AND(r.t(f)[1]for f in es(q))
     gate=small if typ!='one'else -r.one
     if typ=='zero':continue
     others=[f for f in es(w)if f!=e]
     r.add(-m,-r.z(w),gate,-r.thresholds([v for f in others for v in r.b(f)],2)[1])
     r.add(-m,-r.z(w),gate,r.AND(r.r(x)[3]for x in vs(w)),r.AND(r.t(f)[1]for f in es(w)))
     for f in es(w):
      if f!=e:r.add(-m,-r.z(w),gate,-r.OR(r.b(f)),r.t(f)[1])
   if goal=='pair':passing=r.AND([passing]+[-r.r(v)[4]for v in V if v])
   cm.append(passing)
   cm.append(r.AND([passing,high]))
  cs={};ms={}
  for row,n,p,v in smallrows():
   if typ=='zero' and p:continue
   if typ=='y' and p and not(v and p==6 and not v[1]):continue
   if typ=='one' and v and p and not v[1]:continue
   if typ=='one' and p>6-waste:continue
   if goal=='cost' and 12*p//n>=36:continue
   if goal=='solo' and n>1:continue
   if goal=='pair' and (n>2 or n==1 and p):continue
   cond=[z for (s,t,b),x,e in zip(row,V,U)for z in(r.r(x)[s],r.tval(e)[t],r.bval(e)[b])]
   if v:cond.append(extraM[U[v[0]]]*(2*v[1]-1))
   mark=r.AND(cond);cs.setdefault(p,[]).append(mark);ms.setdefault(12*p//n,[]).append(mark)
  flags={c:r.OR(l)for c,l in cs.items()}
  r.add(-r.z(q),*flags.values())
  # All marked rows have positive t on each side, but q might be absent
  wa.extend(r.AND([r.z(q),r.OR(w for c,w in flags.items() if c>=z)])for z in range(1,7))
  if goal=='cost':
   fees={c:r.OR(l)for c,l in ms.items()}
   wb.extend(r.AND([r.z(q),r.OR(w for c,w in fees.items()if c>=z)])for z in range(1,36))
  if goal=='pair':
   cc.extend(r.AND([r.z(q),r.r(v)[4]])for v in vs(q)if v)
  if goal not in ('share','cost'):contacts(r,q,touched)
 r.add(-r.thresholds(wa,7-waste)[-1])
 if goal=='pair':
  nodes={v:r.r(v)[4]for i,j in PAIR for v in vs((0,i,j))if v}
  links=[r.AND([d,r.OR(r.z((0,i,j))for i,j in PAIR if v in vs((0,i,j)))])for v,d in nodes.items()]
  r.add(-r.thresholds(links,2)[-1])
  if waste==0:r.add(r.thresholds(wa,6)[-1])
  else:r.add(-r.thresholds(wa,1)[0])
 if goal=='share':shared_violation(r)
 elif goal=='cost':
  a=r.thresholds(wb,36);r.add(a[0]);r.add(-a[-1])
 else:
  if goal=='pair':
   r.add(*cc)
   plus=[]
   for e in sorted(touched):
    shared=r.OR(r.AND([r.z(q),r.OR(r.r(v)[4]for v in vs(q)if v)]) for q in adj(e)if q[0]==0 and q[2]<4)
    plus.append(r.AND([r.OR(touched[e]),-shared]))
   # units: 1 per T on shared q, 2 for other T
  else:plus=[r.OR(touched[e])for e in sorted(touched)]
  ct=r.thresholds(plus+[r.OR(touched[e])for e in sorted(touched)],16)
  m=r.thresholds(cm,16)
  r.add(*(r.AND([a,-b]) for a,b in zip(ct[extra:],m)))
 return r
def trial(typ,goal,waste=0,extra=0,lim=100000):
 r=root(typ,goal,int(waste),int(extra))
 print(typ,goal,waste,extra,r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(int(lim));ok=s.solve_limited()
  print('SAT',ok,s.accum_stats(),flush=True)
  if ok:r.show(s.get_model(),[(0,i,j)for i,j in PAIR])
if __name__=='__main__':trial(*sys.argv[1:])
