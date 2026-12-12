"""Local low-corner demand in the all-double, two-share case."""
from spare_b import Tall,contacts,PAIR
from local import *
from functools import cache
from four_links import rows
from pathlib import Path
import sys,time

class Double(Tall):
 @cache
 def strong(self,e):
  x,i=e
  return self.AND([super().strong(e)]+[self.OR([-self.z(q),self.deficit(q,e)]) for q in adj(e)]+[self.OR([-self.o(e,j),self.t(E(flip(x,j),i))[0]])for j in range(8)if j!=i])
def build(waste,trim=0,ratio=6):
 r=Double()
 for x in range(256):r.add(r.thresholds([-r.edge(E(x,j))for j in range(8)],2)[1])
 for i in range(8):r.add((-1 if i<4 else 1)*r.edge((0,i)))
 r.paid_root(waste)
 if trim>=1:
  for x in range(256):r.add(-r.thresholds([-r.edge(E(x,j))for j in range(8)],5)[4])
 table=[]
 for _,d,n,row in rows():
  if d>12-waste:continue
  if any((a,t,b)==(3,2,3)and row[i-1][0]==3 for i,(a,t,b)in enumerate(row)):continue
  if (trim&2) and any(t==3 and b>0 for a,t,b in row):continue
  table.append((row,d,12*d//n))
 assert max(t for w,d,h in table for a,t,b in w)<=3
 assert max(b for w,d,h in table for a,t,b in w)<=5
 touch={};group={};raw=[];fee=[];r.qset=[]
 for i,j in PAIR:
  q=(0,i,j);G=es(q);U=G[1],G[0],G[3],G[2]
  r.qset.append(q);prices={};direct={}
  for row,d,c in table:
   marks=[z for (s,t,b),x,e in zip(row,vs(q),U)for z in(r.r(x)[s],r.tval(e)[t],r.bval(e)[b])]
   v=r.AND(marks)
   prices.setdefault(c,[]).append(v);direct.setdefault(d,[]).append(v)
  p={k:r.OR(u)for k,u in prices.items()}
  z={k:r.OR(u)for k,u in direct.items()}
  r.add(-r.z(q),*z.values())
  raw.extend(r.AND([r.z(q),r.OR(v for a,v in z.items()if a>=k)])for k in range(1,13-waste))
  fee.extend(r.AND([r.z(q),r.OR(v for a,v in p.items()if a>=k)])for k in range(1,12*(12-waste)+1))
  users={}
  contacts(r,q,users,False)
  counts=r.thresholds([r.r(v)[4] for v in vs(q)],4)
  for e,g in users.items():
   touch.setdefault(e,[]).extend(g)
   need=r.OR(g)
   group.setdefault(e,[]).append([need]+[r.AND([need,-counts[v]])for v in (3,2,1)])

 r.add(-r.thresholds(raw,13-waste)[-1])
 r.waste=waste
 r.raw=[raw[j:j+12-waste] for j in range(0,len(raw),12-waste)]if waste<12 else []
 # sum D/a+4V < n/2. n counts distinct partner edges with some exceptional contact at x.
 r.touch=[r.OR(touch[e])for e in sorted(touch)]
 r.keys=sorted(touch)
 if ratio==4:r.add(*(r.AND([r.floater(e),m])for e,m in zip(r.keys,r.touch)))
 F=r.thresholds(fee,12*(12-waste))
 if trim&4:
  bills=[];r.weigh=[];r.F=F
  for e in sorted(group):
   for l,u in zip(zip(*group[e]),(3,1,2,6)):
    root=r.OR(l);bills.extend([root]*u);r.weigh.extend([(root,e)]*u)
  B=r.thresholds(bills,49);r.allB=B
  for a in range(49):
   b=ratio*a-12*waste+int(ratio==4)
   if b<=0:r.add(B[a])
   elif b<=len(F):r.add(B[a],-F[b-1])
  from four_links import masks
  ok={n for n,e,t,v in masks()}
  for n in range(64):
   if n not in ok:r.add(*(r.z(q)*(-1 if n>>i&1 else 1)for i,q in enumerate(r.qset)))
  return r
 K=r.thresholds(r.touch,5)
 for k in range(5):
  a=36*k-12*waste
  if a<=0:r.add(K[k])
  elif a<=len(F):r.add(K[k],-F[a-1])
 return r
def run(waste,trim=0,lim=70000):
 t=time.monotonic();r=build(waste,trim)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('case',waste,trim,ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model());print('n',sum(v in M for v in r.touch))
   r.show(M,r.qset)
   Path('isolated/G%d_%d.hex'%(waste,trim)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':run(*map(int,sys.argv[1:]))
