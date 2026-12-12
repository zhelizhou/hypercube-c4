"""Measure the per-user score under general fourth-degree incidence. Exploratory."""
from angle_flow import *
from coalition import *
from idle_star import insist
class Customer(General):
 @cache
 def small(self,e,q):
  # A single M has D<=1 on a pure face by the O criterion.
  from review.starflow import Hall
  z,l=Hall.small(self,e,q)
  pure=self.AND(self.isfive(v)for v in vs(q))
  ok=self.AND([self.t(f)[1] for f in es(q)]+[self.OR([-self.OR(self.b(f)),-self.OR([self.low(f[0]),self.low(flip(*f))])])for f in es(q)if f!=e])
  return self.AND([z,pure]),self.AND([l,self.OR([pure,ok])])
 def award(self,s,limit,mode):
  share=5 if s==1 else 16
  self.data=[];seq=[]
  for e,q,h in self.qset:
   k=q[2];p=self.amount(q) if mode&1 else self.rawface(q)
   if mode&2:
    rivals=[self.win(f,q)for f in es(q)if f!=e]
    cnts=[self.thresholds(l,3)for l in zip(*rivals)]
    score=[self.new()for _ in range(limit)]
    for tot in range(4):
     for dbl in range(tot+1):
      for rt in range(tot+1):
       for rd in range(max(rt+dbl-tot,0),min(dbl,rt)+1):
        f=[-self.z(q)]+[v[t]for t,v in zip([tot,dbl,rt,rd],cnts)if t<3]
        total=share+tot*5+dbl*11
        rw=(share if k<=5 else 0)+rt*5+rd*11
        for i,b in enumerate(p,1):
         z=2*i
         val=share*z//total
         if k<=5:val=max(val,min(share*17//16,share*z//rw))
         elif rw:val=min(val,max(0,share*(z*16-rw*17)//(16*(total-rw))))
         if val>=limit:self.add(*f,-b);break
         if val:self.add(*f,-b,score[val-1])
    for a,b in zip(score,score[1:]):self.add(-b,a)
   else:
    cnts=[];score=[self.AND([self.z(q),v]) for v in p for rep in range(2)][:limit]
   seq.append(score)
   self.data.append((e,q,p,cnts,score))
  if mode&4:
   for h in (3,4,5):
    for u in (0,1):
     x=flip(u,h)
     seq.append(self.balance(x,249-(1<<h))[:limit])
  if mode&8:
   # only used with a fixed low corner budget cap
   for v in sorted({x for _,q,_ in self.qset for x in vs(q)if (x>>1).bit_count()>1}):
    seq.append(self.balance(v)[:limit])
  self.add(-self.combine(seq,limit)[-1])
def prepare(s,k,mask,limit,mode,n=0,idle=-1):
 r=Customer()
 for x in range(256):
  d=r.degmiss(x);r.add(d[1]);r.add(-d[4])
 if n:r.add(-r.thresholds([r.low(x)for x in range(256)],n+1)[-1])
 r.activate(s)
 q=Q(8,0,k);r.add(r.z(q))
 for i,x in enumerate(vs(q)):r.add((1 if mask>>i&1 else -1)*r.low(x))
 r.award(s,limit,mode)
 if idle>=0:insist(r,idle)
 return r
def probe(s,k,mask,limit,mode,n=0,idle=-1,budget=40000):
 t=time.monotonic();r=prepare(s,k,mask,limit,mode,n,idle)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(budget);ok=sol.solve_limited()
  print('case',s,k,mask,limit,mode,n,idle,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model());r.show(M,[q for _,q,_ in r.qset])
   for e,q,p,cnt,score in r.data:
    if r.z(q)in M:print('score',q,sum(m in M for m in p),[sum(m in M for m in t)for t in cnt],sum(m in M for m in score))
   fn='isolated/U'+('_'.join(map(str,(s,k,mask,limit,mode,n,idle))))+'.hex'
   Path(fn).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
   print(fn)
if __name__=='__main__':probe(*map(int,sys.argv[1:]))
