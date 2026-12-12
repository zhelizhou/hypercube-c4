"""Probe the allocation when every empty square contains at most one low corner of degree four."""
from marked_pay import Repay
from idle_star import insist
from coalition import *
from chain import price
class Near(Repay):
 @cache
 def degmiss(self,x):
  return self.thresholds([-self.edge(E(x,i)) for i in range(8)],6)
 @cache
 def m(self,e):
  return self.AND([super().m(e),self.isfive(e[0]),self.isfive(flip(*e))])
 @cache
 def small(self,e,q):
  zero,little=super().small(e,q)
  # with one low on a four-shared square the other O must be away from the low vertex.
  block=[]
  for f in es(q):
   if f==e:continue
   block.append(self.OR([-self.OR(self.b(f)),-self.OR([self.degmiss(f[0])[3],self.degmiss(flip(*f))[3]])]))
  return zero,self.AND([little,*block])
 @cache
 def odd(self,e):
  a=self.thresholds(self.b(e),7)+[-self.one]
  return self.OR(self.AND([v,-w])for v,w in zip(a[::2],a[1::2]))
 @cache
 def angle(self,x,q):
  f,g=[E(x,j)for j in q[1:]]
  a=self.t(f)[1];b=self.t(g)[1]
  c=self.odd(f);d=self.odd(g);low=self.degmiss(x)[3]
  one=self.AND([low,self.OR([-a,-b,c,d])])
  two=self.AND([low,self.OR([self.AND([-a,-b]),self.AND([a,-c,-b]),self.AND([b,-a,-d])])])
  return [one,two]
 @cache
 def amount(self,q):
  out=[]
  for f in es(q):out.extend(self.pay(f,q))
  for x in vs(q):out.extend(self.angle(x,q)*3)
  return self.thresholds(out,30)[12:]
 def surroundings(self,limit):
  for x in range(256):
   self.add(-self.degmiss(x)[4])
   self.add(self.degmiss(x)[0])
  if limit:self.add(-self.thresholds([self.degmiss(x)[3]for x in range(256)],limit+1)[-1])
  if limit!=1:
   for i,j in combinations(range(8),2):
    for x in range(256):
     if (x>>i|x>>j)&1:continue
     q=(x,i,j)
     for y,z in combinations(vs(q),2):self.add(-self.z(q),-self.degmiss(y)[3],-self.degmiss(z)[3])
 def activate(self,s):
  e=(0,0);self.level=1;self.scheme=3;self.choice=1;self.inactive=1;self.refine=True
  self.add(self.m(e));self.add(self.strong(e));self.add(self.alive(e))
  for h in (3,4,5):self.add(self.o(e,h))
  for k in (1,2):self.add(self.z((0,0,k)))
  q=(0,0,1);u=(0,0,2)
  self.add(self.small(e,q)[0])
  for x in (0,1):self.add(-self.edge(E(2+x,6+x)))
  a,b=self.small(e,u)
  self.add(a if s==0 else -a)
  if s:self.add(b if s==1 else -b)
  self.add(self.lowclient(e)if s==1 else self.high(e))
  self.qset=[((1<<h,0),Q(1<<h,0,k),h)for h in (3,4,5)for k in range(3,8)if h!=k]
 def score(self,s,cap):
  share=5 if s==1 else 16;limit=cap+1
  self.data=[];seq=[]
  for e,q,h in self.qset:
   k=q[2];p=self.amount(q)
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
        z=4*i
        val=share*z//total
        if k<=5:val=max(val,min(share*17//16,share*z//rw))
        elif rw:val=min(val,max(0,share*(z*16-rw*17)//(16*(total-rw))))
        if val>=limit:self.add(*f,-b);break
        if val:self.add(*f,-b,score[val-1])
   for a,b in zip(score,score[1:]):self.add(-b,a)
   seq.extend(score)
   self.data.append((e,q,p,cnts,score))
  self.add(-self.thresholds(seq,limit)[-1])
def build(s,k,pos,n=1,idle=-1,cap=-1):
 r=Near();r.surroundings(n);r.activate(s)
 q=Q(8,0,k);r.add(r.z(q));v=vs(q)[pos];r.add(r.degmiss(v)[3])
 r.score(s,cap if cap>=0 else 4 if s==1 else 15)
 if idle>=0:insist(r,idle)
 return r
def bench(s,k,pos,n=1,idle=-1,cap=-1,lim=50000):
 t=time.monotonic();r=build(s,k,pos,n,idle,cap)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(lim);ok=sol.solve_limited()
  print('case',s,k,pos,n,idle,cap,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model())
   name='isolated/'+''.join(map(str,[s,k,pos,n,idle,cap]))+'.hex'
   Path(name).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
   print(name,'low',[(x,) for x in range(256) if r.degmiss(x)[3]in M])
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),[sum(v in M for v in c)for c in cs],sum(v in M for v in score))
if __name__=='__main__':bench(*map(int,sys.argv[1:]))
