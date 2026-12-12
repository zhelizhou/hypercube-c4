"""Positive components of four-degree corners when G-U=3."""
from quota import Double,Tall,contacts
from local import *
from four_links import rows,graphs,price
from functools import cache
from pathlib import Path
import time,sys
@cache
def menu():
 out={}
 for _,d,n,w in rows():
  if d>12:continue
  low=tuple(r==4 for r,t,b in w)
  rr,tt,bb=zip(*w)
  exc=sum(bb)>max(0,11-sum(rr)+sum(tt)-min(tt))
  m=[k for k,(r,t,b)in enumerate(w)if r==3 and t==2 and b==3 and rr[k-1]==3]
  out.setdefault(low,[]).append((d,w,exc,m))
 return out
def debit(r,x,D,limit):
 # Six times 4V at x.
 z=[r.z(Q(x,D[i],D[j])) for i,j in combinations(range(4),2)]
 tab={n:r.new()for n in (0,3,6,9,12) if n<=limit}
 r.add(*tab.values());r.add(-r.thresholds(list(tab.values()),2)[1])
 for mask,(J,t)in enumerate(graphs(4)):
  absent=[-m if mask>>k&1 else m for k,m in enumerate(z)]
  for f in product(*(range(3 if u==2 else 1)for u in t)):
   pay=sum(price(4,t[i],t[j],3 if f[i]else 4,3 if f[j]else 4,f[i],f[j])for i,j in J)
   r.add(*absent,*[-r.label(x,D[i],f[i])for i in range(4)if t[i]==2],tab.get(24-pay,-r.one))
 return [r.OR(v for n,v in tab.items()if n>=u)for u in range(1,limit+1)]
def square(r,q,C,limit):
 x=next(v for v in vs(q)if v in C)
 i,j=q[1:]
 vertices=x,flip(x,i),flip(flip(x,i),j),flip(x,j)
 incoming=E(x,j),E(x,i),E(flip(x,i),j),E(flip(x,j),i)
 kinds=tuple(v in C for v in vertices)
 scores={}
 for d,w,exc,m in menu().get(kinds,[]):
  if d>limit:continue
  bits=[z for (s,t,b),v,e in zip(w,vertices,incoming)for z in (r.r(v)[s],r.tval(e)[t],r.bval(e)[b])]
  mark=r.AND([r.z(q),*bits])
  scores.setdefault(d,[]).append(mark)
  if exc and m:
   for k in m:
    tr=r.AND([mark,-r.bad(incoming[k],q)])
    if d+12>limit:r.add(-tr)
    else:scores.setdefault(d+12,[]).append(tr)
 flags={d:r.OR(S)for d,S in scores.items()}
 r.add(-r.z(q),*flags.values())
 seq=[r.OR(m for d,m in flags.items()if d>=u)for u in range(1,limit+1)]
 ps=r.OR(r.AND([r.z(q),r.centre(e),-r.bad(e,q)])for e in incoming)
 return seq,ps
def build(C,amount,link=0,rule=0):
 r=Double();qty=6*amount
 base={};total=[];support={}
 for x,D in C.items():
  for i in range(8):r.add((-1 if i in D else 1)*r.edge(E(x,i)))
  local=debit(r,x,D,qty-3*(len(C)-1));base[x]=local
  total+=local;support[x]=local*12
 qs=sorted({Q(x,i,j)for x,D in C.items()for i,j in combinations(D,2)});r.qset=qs
 if 1 in C and len(C)==2:
  for k in set(C[0]).intersection(C[1])-{0}:
   r.add((1 if k<=link else -1)*r.z((0,0,k)))
 if 3 in C and len(C)==2:r.add(r.z((0,0,1)))
 needs={};claims=[]
 for q in qs:
  n=sum(y in C for y in vs(q))
  lim=qty-3*(len(C)-n)
  seq,ps=square(r,q,C,lim)
  for x in vs(q):
   if x in C:support[x]+=seq*(12//n)
  total+=seq
  contacts(r,q,needs,False)
  claims.append(ps)
  if qty==12 and lim>=12:claims.append(r.AND([ps,seq[11]]))
 for x,s in support.items():r.add(r.thresholds(s,36)[-1])
 cnt=r.thresholds(total,qty+1);r.add(cnt[qty-1]);r.add(-cnt[-1])
 r.claims=claims
 r.used={e:r.OR(u)for e,u in needs.items()}
 hi=amount+1
 claims=r.thresholds(claims,amount)[-1];uses=r.thresholds(list(r.used.values()),hi)[-1]
 if rule==1:r.add(claims)
 elif rule==2:r.add(uses)
 else:r.add(claims,uses)
 return r
def pair(y,p):
 X=(0,1,2,3)
 Y=(0,)+tuple(range(1,p+1))+tuple(range(4,7-p)) if y==1 else (0,1)+tuple(range(2,p+2))+tuple(range(4,6-p))
 return {0:X,y:Y}
def simple(key):
 a,y,p,t=map(int,key[:4])
 return build(pair(y,p)if y else {0:(0,1,2,3)},a,t,int(key[4:])if len(key)>4 else 0)
def task(key,limit=85000):
 t=time.monotonic();r=simple(key)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(limit);ok=s.solve_limited()
  print(key,r.n,len(r.cls),ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model())
   print(key,'pass',sum(k in M for k in r.claims),'used',[e for e,u in r.used.items()if u in M],flush=True)
   Path('isolated/B'+key+'.hex').write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
def small():
 yield '1000'
 for a in (1,2):
  for y in (1,3):
   for p in (range(1,4)if y==1 else range(3)):
    for t in (range(1,p+1)if y==1 else (1,)):yield '%d%d%d%d'%(a,y,p,t)
if __name__=='__main__':
 import multiprocessing as mp
 menu()
 with mp.get_context('fork').Pool(4,maxtasksperchild=1)as pool:
  pool.map(task,sys.argv[1:]or list(small()),chunksize=1)
