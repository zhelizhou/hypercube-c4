"""Pure incident budget, measured in units of 4/12 of a share."""
from partial import *
class Repay(Pool):
 @cache
 def high(self,e):
  thin,two=self.thin(e)
  # Call a marked strong centre a full client.
  if not self.scheme:return self.AND([thin,two])
  if self.scheme==1:return self.strong(e)
  if self.scheme==2:return self.AND([self.strong(e),self.OR([two,-thin])])
  if self.scheme==3:return self.AND([self.strong(e),self.OR([self.small(e,q)[0]for q in adj(e)]),self.OR([two,-thin])])
  if self.scheme==4:
   first=self.OR(self.small(e,q)[0]for q in adj(e))
   cheap=self.AND(self.OR([-self.z(q),-self.p(q,6)[5]])for q in adj(e))
   return self.AND([self.strong(e),first,self.OR([two,self.AND([-thin,cheap])])])
 @cache
 def lowclient(self,e):
  return self.AND([self.thin(e)[0],-self.high(e)])
 @cache
 def alive(self,e):
  x,i=e
  return self.AND([self.OR([-self.o(e,j),self.t(E(flip(x,j),i))[0]]) for j in range(8) if j!=i])
 @cache
 def win(self,e,q):
  x,i=e;k=next(a for a in q[1:]if a!=i)
  A=[];B=[];C=[];D=[]
  for j in range(8):
   if j in q[1:]:continue
   a=E(flip(x,j),i)
   d=self.high(a)
   v=self.AND([self.OR([d,self.lowclient(a)]),self.o(e,j),self.alive(a)])
   f=-self.edge(E(flip(a[0],k),i))
   A.append(v);B.append(self.AND([v,d]));C.append(self.AND([v,f]));D.append(self.AND([v,d,f]))
  return tuple(self.OR(x)for x in (A,B,C,D))
 @cache
 def pay(self,e,q):
  m=self.m(e)
  other=self.OR(self.small(e,u)[0]for u in adj(e)if u!=q)
  oh=self.OR(self.small(e,u)[1]for u in adj(e)if u!=q)
  small,one=self.small(e,q)
  p=self.thresholds([v for a in self.b(e)for v in (a,self.AND([a,-self.t(e)[1]]))],10)
  high=self.high(e)
  low=self.lowclient(e)
  # cost units of 4. zero ->0. low ->3. high ->0.
  # non-requester both positive: 2+2; exclusive with a deficit:4.
  who=self.AND([m,-high,-small])
  if self.inactive:who=self.AND([who,self.alive(e)])
  if not self.choice:
   fees=[who,who,self.AND([who,self.OR([low,other])]),self.AND([who,other,-low])]
  else:
   fees=[who,self.AND([who,self.OR([one,other,-oh])]),self.AND([who,self.OR([one,other])]),self.AND([who,other,-low])]
  vals=[v for v in p for _ in range(3)]
  for j,u in enumerate(fees):
   # index 11-j
   i=11-j
   vals[i]=self.OR([self.AND([m,-u]),self.AND([-m,vals[i]])])
  return vals
 @cache
 def amount(self,q):
  out=[]
  for f in es(q):out.extend(self.pay(f,q))
  return self.thresholds(out,30)[12:]
def build(single=0,scheme=0,choice=0,inactive=0,budget=0):
 demand=5;w=17
 r=Repay();r.level=1;r.scheme=scheme;r.choice=choice;r.inactive=inactive
 r.qset=list(root(r))
 for x in range(256):
  if scheme>=3:
   r.pure(x)
   for i in range(8):r.add(*[-r.edge(E(x,j))for j in range(8)if i!=j])
   continue
  trig=r.OR([r.z(Q(x,i,j)) for i,j in combinations(range(8),2)])
  for group in combinations(range(8),4):r.add(-trig,*(r.edge(E(x,i))for i in group))
 if single==2:
  for x in (0,1):r.add(-r.edge(E(2+x,6+x)))
  r.add(-r.p((0,0,1))[3])
 if single<=1:
  for x in (0,1):r.add(-r.edge(E(2+x,6+x)))
  r.add(-r.p((0,0,1))[3])
  q=(0,0,2)
  if single:r.add(r.p(q)[3]);r.add(-r.p(q)[4])
  else:r.add(-r.p(q)[3])
  r.add(r.lowclient((0,0))if single and scheme!=1 else r.high((0,0)))
 else:
  r.add(r.high((0,0)));r.add(-r.thin((0,0))[0])
 if scheme==1 or single==2:single=0
 bit=[];r.data=[]
 # demand weights 16,5 or scale, budget is strict upper bound
 n=(demand if single else 16)-1 if budget==0 else budget
 share=demand if single else 16
 for e,q,h in r.qset:
  k=q[2];p=r.amount(q)
  rivals=[r.win(f,q)for f in es(q)if f!=e]
  cnts=[r.thresholds(l,3)for l in zip(*rivals)]
  score=[r.new()for _ in range(n+1)]
  for tot in range(4):
   for dbl in range(tot+1):
    for rt in range(tot+1):
     for rd in range(max(rt+dbl-tot,0),min(dbl,rt)+1):
      if demand==0 and (tot!=dbl or rd!=rt):continue
      f=[-r.z(q)]+[v[t] for t,v in zip([tot,dbl,rt,rd],cnts)if t<3]
      # when demand zero ignore cnts A,C (single bidders) by using B,D only
      if demand==0:f=[-r.z(q)]+[v[t] for t,v in zip([dbl,rd],cnts[1::2])if t<3]
      total=share+tot*demand+dbl*(16-demand)
      rw=(share if k<=5 else 0)+rt*demand+rd*(16-demand)
      for units,b in enumerate(p,1):
       z=4*units
       val=share*z//total
       if k<=5:val=max(val,min(share*w//16,share*z//rw))
       elif rw:val=min(val,max(0,share*(z*16-rw*w)//(16*(total-rw))))
       if val>n:r.add(*f,-b);break
       if val:r.add(*f,-b,score[val-1])
  for a,b in zip(score,score[1:]):r.add(-b,a)
  bit+=score
  r.data.append((e,q,p,cnts,score))
 r.add(-r.thresholds(bit,n+1)[-1])
 if scheme in (3,4):
  # Witnesses of a self-paid centre acting as requester or on a touched face
  seen={}
  rootz=r.AND([r.m((0,0)),-r.thin((0,0))[0]])
  seen[(0,0)]=[rootz]
  for e,q,h in r.qset:
   for f in es(q):
    seen.setdefault(f,[]).append(r.AND([r.z(q),r.m(f),-r.thin(f)[0]]))
    if f==e:continue
    x,i=f
    for j in range(8):
     if j in q[1:]:continue
     a=E(flip(x,j),i)
     seen.setdefault(a,[]).append(r.AND([r.z(q),r.o(f,j),r.high(a),-r.thin(a)[0]]))
  r.add(-r.thresholds([r.OR(v)for v in seen.values()],3)[2])

 return r
def trial(s,scheme,choice,inactive=1,budget=0,lim=145000):
 t=time.monotonic();r=build(s,scheme,choice,inactive,budget)
 for e,q,h in r.qset:r.p(q)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(lim);ok=sol.solve_limited()
  print('case',s,scheme,choice,inactive,budget,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model())
   r.show(M,[q for e,q,h in r.qset])
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),[sum(v in M for v in c)for c in cs],sum(v in M for v in score))
   Path('qualities/R%d%d%d%d_%d.hex'%(s,scheme,choice,inactive,budget)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':trial(*map(int,sys.argv[1:]))
