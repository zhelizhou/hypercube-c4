"""Allocation with one unit of prepayment. Only active double deficits request."""
from grant import *
class Unit(Customer):
 @cache
 def zero(self,e,q):
  return self.AND([self.z(q)]+[self.isfive(x)for x in vs(q)]+[-v for f in es(q)if f!=e for v in self.b(f)])
 @cache
 def dual(self,e):
  return self.AND([self.m(e),self.alive(e),self.strong(e)]+[self.OR([-self.z(q),self.zero(e,q)])for q in adj(e)])
 @cache
 def contenders(self,e,q):
  x,i=e;k=next(a for a in q[1:]if a!=i)
  t=[];r=[]
  for j in range(8):
   if j in q[1:]:continue
   a=E(flip(x,j),i)
   f=self.AND([self.o(e,j),self.dual(a)])
   t.append(f);r.append(self.AND([f,-self.edge(E(flip(a[0],k),i))]))
  return self.OR(t),self.OR(r)
 @cache
 def income(self,e,q):
  # A positive side pays 1 if the other is zero, half if both are positive.
  a=self.rawedge(e);who=self.AND([self.m(e),self.alive(e),-self.zero(e,q)])
  both=self.AND([who,self.OR(self.zero(e,v)for v in adj(e)if v!=q)])
  return a[:18]+[self.AND([v,-f])for v,f in zip(a[18:24],[both]*3+[who]*3)]+a[24:]
 def award1(self,limit,special=13):
  self.data=[];seq=[]
  for e,q,h in self.qset:
   k=q[2];p=self.combine([self.income(f,q)for f in es(q)]+[self.angles(x,q)for x in vs(q)],24+2*limit)[24:]
   rivals=[self.contenders(f,q)for f in es(q)if f!=e]
   cnts=[self.thresholds(l,3)for l in zip(*rivals)]
   score=[self.new()for _ in range(limit)]
   for tot in range(4):
    for rt in range(tot+1):
     f=[-self.z(q)]+[v[t]for t,v in zip([tot,rt],cnts)if t<3]
     for i,b in enumerate(p,1):
      z=2*i;val=z//(1+tot)
      if k<=5:val=max(val,min(special,z//(rt+1)))
      elif rt:val=min(val,max(0,(z-rt*special)//(tot+1-rt)))
      if val>=limit:self.add(*f,-b);break
      if val:self.add(*f,-b,score[val-1])
   for a,b in zip(score,score[1:]):self.add(-b,a)
   seq.append(score)
   self.data.append((e,q,p,cnts,score))
  for h in (3,4,5):
   for u in (0,1):
    x=flip(u,h)
    seq.append(self.balance(x,249-(1<<h))[:limit])
  self.add(-self.combine(seq,limit)[-1])
def prepare1(k,mask,n=5,limit=13,idle=-1,special=13):
 r=Unit()
 for x in range(256):
  d=r.degmiss(x);r.add(d[1]);r.add(-d[4])
 if n:r.add(-r.thresholds([r.low(x)for x in range(256)],n+1)[-1])
 r.activate(0)
 if k:
  q=Q(8,0,k);r.add(r.z(q))
  if mask==0:
   for _,q,_ in r.qset:
    for x in vs(q):r.add(-r.z(q),-r.low(x))
  elif mask<0:r.add(r.low(vs(q)[-1-mask]))
  else:
   for i,x in enumerate(vs(q)):r.add((1 if mask>>i&1 else -1)*r.low(x))
 r.award1(limit,special)
 if idle>=0:insist(r,idle)
 return r
def probe1(k,mask,n=5,limit=13,idle=-1,special=13,budget=100000):
 t=time.monotonic();r=prepare1(k,mask,n,limit,idle,special)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(budget);ok=sol.solve_limited()
  print('case',k,mask,n,limit,idle,special,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model());r.show(M,[q for _,q,_ in r.qset])
   for e,q,p,cnt,score in r.data:
    if r.z(q)in M:print('score',q,sum(m in M for m in p),[sum(m in M for m in t)for t in cnt],sum(m in M for m in score))
   fn='isolated/unit'+('_'.join(map(str,(k,mask,n,limit,idle,special))))+'.hex'
   Path(fn).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
   print(fn)
if __name__=='__main__':probe1(*map(int,sys.argv[1:]))
