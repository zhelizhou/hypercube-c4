"""Pure case. Test the share from partner faces in a family of strong centres."""
from qualifier import *
class Agent(TestStar):
 @cache
 def strong(self,e):
  return self.AND([self.m(e)]+[self.OR([-self.z(q),-self.failed(e,q)])for q in adj(e)])
 @cache
 def act(self,e):
  x,i=e
  own=[]
  if self.level>=2:
   own=[self.OR([-self.z(q),self.small(e,q)[0]])for q in adj(e)]
  return self.AND([self.strong(e)]+own+[self.OR([-self.o(e,j),self.t(E(flip(x,j),i))[0]])for j in range(8) if j!=i])
 @cache
 def seven(self,e):
  x,i=e
  return self.thresholds([self.AND([self.edge(E(x,j)),self.edge(E(flip(x,i),j)),self.edge(E(flip(x,j),i))])for j in range(8)if j!=i],2)[1]
 @cache
 def bid(self,e,q):
  x,i=e
  if self.level==0:return self.AND([self.seven(e),self.OR(self.b(e))])
  cond=[]
  for j in range(8):
   if j in q[1:]:continue
   a=E(flip(x,j),i)
   v=self.act(a)
   cond.append(self.AND([self.o(e,j),v]))
  return self.OR(cond)
def build_eq(level,kind=0,n=16):
 r=Agent();r.level=level;r.inc={}
 r.qset=list(root(r))
 if level:
  for x in range(256):
   trig=r.OR([r.z(Q(x,i,j)) for i,j in combinations(range(8),2)])
   for group in combinations(range(8),4):r.add(-trig,*(r.edge(E(x,i))for i in group))
 if kind>=2:
  for x in (0,1):r.add(-r.edge(E(2+x,6+x)))
  for q in ((0,0,1),(0,0,2)):
   r.add(-r.p(q)[3])
 for q in ((0,0,1),(0,0,2)):r.p(q)
 bit=[];r.data=[]
 for e,q,h in r.qset:
  if level==2:
   for f in es(q):r.add(-r.z(q),-r.m(f),r.act(f))
  # case 1: every centre on these partner faces is strong
  p=r.thresholds(r.p(q)+[r.m(f)for f in es(q)],10)[4:]
  for f in es(q):
   if f==e:
    if kind%2:r.add(-r.z(q),-r.m(f))
   else:
    if kind%2:r.add(-r.z(q),-r.m(f),-r.bid(f,q))
   r.add(-r.z(q),-r.m(f),r.strong(f))
  cs=r.thresholds([r.bid(f,q)for f in es(q)if f!=e],3)
  vals=[]
  for j in range(1,5):
   c=r.one if j==4 else -cs[j-1]
   v=[]
   for a in p:
    v.append(r.AND([r.z(q),a,c]))
   vals.append(v)
   for k in range(min(6,(n+1)*j//12+1)):
    z=(k+1)*12//j
    if z>n:r.add(-v[k])
  score=[]
  for index in range(1,n+2):
   terms=[v[(index*j-1)//12]for j,v in enumerate(vals,1)if index*j<=12*len(v)]
   score.append(r.OR(terms))
  bit+=score
  r.data.append((e,q,p,cs,score))
 r.add(-r.thresholds(bit,n+1)[-1])
 return r
def test(level,kind,n,lim=80000):
 t=time.monotonic();r=build_eq(level,kind,n)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('case',level,kind,n,ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model());r.show(M,[q for e,q,h in r.qset])
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),1+sum(v in M for v in cs),sum(v in M for v in score))
   Path('qualities/E%d%d%d.hex'%(level,kind,n)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':test(*map(int,sys.argv[1:]))
