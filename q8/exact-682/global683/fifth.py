"""A 6:1 division of receipts for m' <=5. Units are 1/30."""
from unit import *
class Fifth(Unit):
 @cache
 def ready(self,e):
  zeros=[];ones=[]
  for q in adj(e):
   z=self.zero(e,q)
   f=[a for a in es(q)if a!=e]
   two=self.thresholds([v for a in f for v in self.b(a)],2)[1]
   valid=self.AND([self.z(q),-two]+[self.isfive(x)for x in vs(q)]+[self.OR([self.t(a)[1],-self.OR(self.b(a))])for a in f])
   zeros.append(z);ones.append(self.OR([-self.z(q),valid]))
  thin=self.AND([self.strong(e),self.alive(e),self.OR(zeros),*ones])
  return thin,self.AND([thin,self.thresholds(zeros,2)[1]])
 @cache
 def candidates(self,e,q):
  x,i=e;k=next(a for a in q[1:]if a!=i)
  z=[[]for _ in range(4)]
  for j in range(8):
   if j in q[1:]:continue
   a=E(flip(x,j),i)
   act,dub=self.ready(a);o=self.o(e,j)
   f=-self.edge(E(flip(a[0],k),i))
   for ar,b in zip(z,([act],[dub],[act,f],[dub,f])):ar.append(self.AND([o]+b))
  return tuple(self.OR(v)for v in z)
 @cache
 def deduct(self,e,q):
  use=self.AND([self.m(e),self.alive(e)])
  extra=self.AND([use,self.OR(self.zero(e,u)for u in adj(e)if u!=q)])
  return use,extra
 def award5(self,s,limit,special=37):
  self.data=[];seq=[];share=1 if s else 6
  for e,q,h in self.qset:
   k=q[2];p=self.rawface(q)
   fees=self.thresholds([y for f in es(q) for y in self.deduct(f,q)],8)
   rivals=[self.candidates(f,q)for f in es(q)if f!=e]
   cnts=[self.thresholds(l,3)for l in zip(*rivals)]
   score=[self.new()for _ in range(limit)]
   # Guarantee the score at each possible upper bound on fees and competition.
   # Make a unary list of the net face payments.
   upto=4*special
   amounts=[self.new()for _ in range(upto)]
   for j in range(9):
    clause=[-self.z(q)]+([fees[j]]if j<8 else [])
    for i,v in enumerate(p,1):
     t=min(upto,5*i-18*j)
     if t>0:self.add(*clause,-v,amounts[t-1])
   for a,b in zip(amounts,amounts[1:]):self.add(-b,a)
   for tot in range(4):
    for dbl in range(tot+1):
     for rt in range(tot+1):
      for rd in range(max(rt+dbl-tot,0),min(dbl,rt)+1):
       f=[v[t]for t,v in zip([tot,dbl,rt,rd],cnts)if t<3]
       total=share+tot+dbl*5;rw=(share if k<=5 else 0)+rt+rd*5
       prev=0
       for z,b in enumerate(amounts,1):
        val=share*z//total
        if k<=5:val=max(val,min(share*special//6,share*z//rw))
        elif rw:val=min(val,max(0,share*(z*6-rw*special)//(6*(total-rw))))
        if val>=limit:self.add(*f,-b);break
        if val>prev:self.add(*f,-b,score[val-1]);prev=val
   for a,b in zip(score,score[1:]):self.add(-b,a)
   seq.append(score)
   self.data.append((e,q,p,cnts,score,fees))
  for h in (3,4,5):
   for u in (0,1):
    x=flip(u,h);bal=self.balance(x,249-(1<<h))
    seq.append([bal[(2*i-1)//5]for i in range(1,limit+1)])
  self.add(-self.combine(seq,limit)[-1])
def prepare5(s,k,mask,n=3,limit=0,idle=-1,special=37):
 r=Fifth()
 for x in range(256):
  d=r.degmiss(x);r.add(d[1]);r.add(-d[4])
 if n:r.add(-r.thresholds([r.low(x)for x in range(256)],n+1)[-1])
 r.activate(s)
 if k:
  q=Q(8,0,k);r.add(r.z(q))
  if mask==0:
   for _,q,_ in r.qset:
    for x in vs(q):r.add(-r.z(q),-r.low(x))
  elif mask<0:r.add(r.low(vs(q)[-1-mask]))
  else:
   for i,x in enumerate(vs(q)):r.add((1 if mask>>i&1 else -1)*r.low(x))
 r.award5(s,limit or (6 if s else 37),special)
 if idle>=0:insist(r,idle)
 return r
def probe5(s,k,mask,n=3,limit=0,idle=2,special=37,budget=90000):
 t=time.monotonic();r=prepare5(s,k,mask,n,limit,idle,special)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(budget);ok=sol.solve_limited()
  print('case',s,k,mask,n,limit,idle,special,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model());r.show(M,[q for _,q,_ in r.qset])
   for e,q,p,cnt,score,fees in r.data:
    if r.z(q)in M:print('score',q,sum(m in M for m in p),[sum(m in M for m in t)for t in cnt],sum(m in M for m in score),'fees',sum(m in M for m in fees))
   fn='isolated/fifth'+('_'.join(map(str,(s,k,mask,n,limit,idle,special))))+'.hex'
   Path(fn).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
   print(fn)
if __name__=='__main__':probe5(*map(int,sys.argv[1:]))
