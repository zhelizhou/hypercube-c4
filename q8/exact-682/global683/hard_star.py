"""Directional split. Check only one m' or both with the 31/37 lower bounds."""
from transverse import *
def hard(key):
 # mode 0 dry, 1 mixed. Tier 4,5 or 9 for joint.
 wet,tier=int(key[0]),int(key[1]);pattern=key[2:]
 loc=pattern[:3]if pattern[0]=='C'else pattern[:4]
 r=Mixed()if wet else Dry()
 for x in range(256):
  d=r.degmiss(x);r.add(d[1]);r.add(-d[4])
 heavy=r.new() # true on m'=4
 if tier==4:r.add(heavy)
 if tier==5:r.add(-heavy)
 counts=r.thresholds([r.low(x)for x in range(256)],6)
 r.add(-counts[-1]);r.add(heavy,-counts[3])
 r.activate(0)
 active=[]
 for e,q,h in r.qset:
  if q[2]<=5:r.add(-r.z(q))
  elif wet:active.append(r.AND([r.z(q),r.OR(r.low(x)for x in vs(q))]))
  else:
   for x in vs(q):r.add(-r.z(q),-r.low(x))
 if wet:r.add(*active)
 if loc[0]=='C':
  axis(r,loc)
  for x in (8,9,16,17,32,33):r.add(-r.low(x))
 elif loc[0]=='T':
  u=int(loc[1]);r.add(r.low(8+u));r.add(r.z(Q(8,0,6)))
  for h,k in zip([4,5],map(int,loc[2:])):r.add(r.z(Q(1<<h,0,k)))
 else:raise ValueError
 marked=pattern[len(loc):]
 if 'a'in marked:r.add(-r.edge(E(4,6)))
 if 'b'in marked:r.add(-r.edge(E(4,7)))
 r.award5(0,37)
 seq=[];seen=set()
 for e,q,h in r.qset:
  if q[2]<=5:continue
  z=r.z(q);seq.append([r.AND([z,v])for v in r.rawface(q)])
  for f in es(q):
   r.add(-heavy,-z,-r.m(f),r.strong(f));seen.add(f)
 for h in (3,4,5):
  for j in (0,1):seq.append(r.balance(flip(j,h),249-(1<<h)))
 t=r.combine(seq,37)
 r.add(-t[36]);r.add(-heavy,-t[24])
 fin=r.combine([v[4]for v in r.data],31)
 r.add(-heavy,-fin[30])
 if 'g'in marked:
  # active L, J contribute 1, 2 respectively
  c=[]
  for e in sorted(seen):
   a,b=r.ready(e)
   for f in (a,b):c.append(r.AND([r.m(e),r.alive(e),-f]))
  tt=r.thresholds(c,5)
  r.add(-tt[4]);r.add(-heavy,-tt[2])
 if 'x'not in marked:
  occ=[]
  for x in range(256):
   for i in range(8):
    if x>>i&1:continue
    a=(x,i)
    r.add(r.edge(a),*(r.AND([r.edge(f)for f in es(q)if f!=a])for q in adj(a)))
    occ.extend(r.AND([b,-r.t(a)[0]])for b in r.b(a))
  ids=r.thresholds(occ,4)
  r.add(-ids[3]);r.add(heavy,-ids[2])
 return r
if __name__=='__main__':
 probe.__globals__['build_sector']=hard
 probe(sys.argv[1],int(sys.argv[2]))
