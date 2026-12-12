"""Try to share pure resources with active centres having either one or two deficits."""
from priority import *
class Pool(Weighted):
 @cache
 def thin(self,e):
  qs=adj(e)
  t=self.AND([self.strong(e),self.OR(self.small(e,q)[0]for q in qs),*[self.OR([-self.z(q),self.small(e,q)[1]]) for q in qs]])
  d=self.AND([self.OR([-self.z(q),self.small(e,q)[0]])for q in qs])
  return t,d
 @cache
 def net(self,e,q):
  p=self.thresholds([lit for a in self.b(e)for lit in (a,self.AND([a,-self.t(e)[1]]))],10)
  m=self.m(e)
  other=self.OR([self.small(e,u)[0]for u in adj(e)if u!=q])
  p[2]=self.AND([p[2],-self.AND([m,other])])
  return p
 @cache
 def win(self,e,q):
  x,i=e;k=next(a for a in q[1:]if a!=i)
  A=[];B=[];C=[];D=[]
  for j in range(8):
   if j in q[1:]:continue
   a=E(flip(x,j),i)
   t,d=self.thin(a)
   v=self.AND([t,self.o(e,j),self.act(a)])
   f=-self.edge(E(flip(a[0],k),i))
   A.append(v);B.append(self.AND([v,d]));C.append(self.AND([v,f]));D.append(self.AND([v,d,f]))
  return tuple(self.OR(x)for x in (A,B,C,D))
def build(single=0,demand=5,w=17,budget=0,weak=0):
 r=Pool();r.level=1
 r.qset=list(root(r))
 for x in range(256):
  trig=r.OR([r.z(Q(x,i,j)) for i,j in combinations(range(8),2)])
  for group in combinations(range(8),4):r.add(-trig,*(r.edge(E(x,i))for i in group))
 for x in (0,1):r.add(-r.edge(E(2+x,6+x)))
 r.add(-r.p((0,0,1))[3])
 q=(0,0,2)
 if single:r.add(r.p(q)[3]);r.add(-r.p(q)[4])
 else:r.add(-r.p(q)[3])
 bit=[];r.data=[]
 # demand weights 16,5 or scale, budget is strict upper bound
 n=(demand if single else 16)-1 if budget==0 else budget
 share=demand if single else 16
 for e,q,h in r.qset:
  k=q[2];free=[]
  for f in es(q):
   if weak==0:r.add(-r.z(q),-r.m(f),r.thin(f)[0])
   free.append(r.m(f))
  if weak==0:
   p=[r.AND([v,-r.OR(free)])for v in r.p(q,10)[4:]]
  else:
   p=r.thresholds([v for f in es(q) for v in r.net(f,q)],10)[4:]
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
       z=12*units
       val=share*z//total
       if k<=5:val=max(val,min(share*w//16,share*z//rw))
       elif rw:val=min(val,max(0,share*(z*16-rw*w)//(16*(total-rw))))
       if val>n:r.add(*f,-b);break
       if val:r.add(*f,-b,score[val-1])
  for a,b in zip(score,score[1:]):r.add(-b,a)
  bit+=score
  r.data.append((e,q,p,cnts,score))
 r.add(-r.thresholds(bit,n+1)[-1])
 return r
def probe(s,d,w=17,budget=0,weak=0,lim=150000):
 t=time.monotonic();r=build(s,d,w,budget,weak)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(lim);ok=sol.solve_limited()
  print('case',s,d,w,budget,weak,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model())
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),[sum(v in M for v in c)for c in cs],sum(v in M for v in score))
   Path('qualities/U%d%d%d%d%d.hex'%(s,d,w,budget,weak)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':probe(*map(int,sys.argv[1:]))
