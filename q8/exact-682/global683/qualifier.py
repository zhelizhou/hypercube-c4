"""Which partner incidences alone force payment in a pure star?"""
from coalition import *

class TestStar(Split):
 @cache
 def side(self,e,q,h):
  # required for eligibility: k in D and fully linked
  x,i=e;k=next(t for t in q[1:]if t!=i)
  y=flip(x,k)
  return self.AND([self.edge(E(flip(y,h),i))]+[self.edge(E(z,h))for z in (y,flip(y,i))])
 @cache
 def ideal(self,q):
  fully=[]
  for h in range(8):
   if h in q[1:]:continue
   full=self.AND(self.edge(E(x,h))for x in vs(q));fully.append(full)
   occur=[self.o(e,h)for e in es(q)]
   a,b=self.thresholds(occur,2)
   yieldtest=self.AND([-b,self.OR([full,-a])])
   fully[-1]=(full,yieldtest)
  all4=self.thresholds([a for a,b in fully],4)[3]
  ok=[-all4]+[b for a,b in fully]
  for e in es(q):
   x,i=e
   for h in range(8):
    if h not in q[1:]:
     ok.append(self.OR([self.t(e)[1],self.edge(E(x,h)),self.edge(E(flip(x,i),h))]))
  return self.AND(ok)
 @cache
 def claim(self,e,q,h,mode):
  x,i=e;k=next(t for t in q[1:]if t!=i)
  R=-self.edge(E(flip(flip(x,k),h),i))
  far=-self.side(e,q,h)
  t2=self.t(e)[1]
  common=self.OR(self.AND([-self.edge(E(x,j)),-self.edge(E(flip(x,i),j))])for j in range(8)if j not in q[1:])
  lone=self.OR([common,-self.isfive(x),-self.isfive(flip(x,i))])
  if mode==0:return self.one
  if mode==1:return R
  if mode==2:return self.OR([R,self.AND([-t2,lone])])
  if mode==3:return self.OR([R,self.AND([-t2,self.OR([far,lone])])])
  if mode==4:return self.OR([R,self.AND([-t2,self.OR([-self.ideal(q),lone])])])
  if mode==5:return self.OR([far,self.AND([-t2,self.OR([-self.ideal(q),lone])])])
  if mode==6:return self.OR([far,-t2])
  if mode==7:return self.OR([R,-t2])
  if mode==8:return self.OR([R,-self.ideal(q),lone])
 @cache
 def localcharge(self,q):
  # D(q)-2*number of centres failing here
  seq=[]
  for e in es(q):
   arr=[]
   for v in self.b(e):arr.extend([v,self.AND([v,-self.t(e)[1]])])
   p=self.thresholds(arr,8);m=self.m(e);bad=self.failed(e,q)
   p[2]=self.AND([p[2],-self.AND([m,bad])])
   p[3]=self.OR([p[3],self.AND([m,-bad])])
   seq.extend(p)
  return self.thresholds(seq,8)[4:]
def root(r):
 r.refine=True
 for p in (1,2):r.add(r.z((0,0,p)))
 for h in (3,4,5):r.add(r.o((0,0),h))
 for h in (6,7):
  for y in (0,1):r.add(r.edge(E(y,h)))
  r.add(r.edge(E(1<<h,0)))
 r.add(r.m((0,0)))
 for q in adj((0,0)):r.add(-r.z(q),-r.failed((0,0),q))
 for h in (3,4,5):
  a=(1<<h,0);r.add(r.t(a)[0])
  for k in range(3,8):
   if h==k:continue
   q=Q(1<<h,0,k)
   for v in vs(q):
    for group in combinations(range(8),4):r.add(-r.z(q),*(r.edge(E(v,i))for i in group))
   yield a,q,h
def build(mode,cd,n):
 r=TestStar()
 r.qset=list(root(r))
 r.inc={q:r.AND([r.z(q),r.claim(e,q,h,mode)])for e,q,h in r.qset}
 seq=[]
 for q,v in r.inc.items():
  p=r.charge4(q) if cd==0 else r.localcharge(q)
  seq.extend(r.AND([v,t])for t in p[:n])
 r.add(-r.thresholds(seq,n)[-1])
 return r
def test(mode,cd,n=2,lim=60000):
 t=time.monotonic();r=build(mode,cd,n)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('case',mode,cd,n,ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model());r.show(M,list(r.inc))
   for e,q,h in r.qset:
    if r.z(q)in M:print('payment',q,r.inc[q]in M,sum(v in M for v in (r.charge4(q)if cd==0 else r.localcharge(q))))
if __name__=='__main__':test(*map(int,sys.argv[1:]))
