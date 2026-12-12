"""General four-degree corner contributions and edges. Units of D/6."""
from isolated import Near
from local import *
from functools import cache
from chain import price
class Corners:
 @cache
 def low(self,x):return self.thresholds([-self.edge(E(x,i)) for i in range(8)],4)[3]
 @cache
 def triple(self,e):return self.thresholds([self.z(w)for w in adj(e)],3)[2]
 @cache
 def flags(self,x,i):
  e=E(x,i);a=self.t(e)[1];b=self.triple(e);h=self.isfive(flip(x,i))
  w=self.thresholds(self.b(e),7)+[-self.one]
  odd=self.OR(self.AND([u,-v]) for u,v in zip(w[::2],w[1::2]))
  # t=1 or 3, t=2 tagged L, H odd, H even.
  return [-a,b,self.AND([a,-h,-b]),self.AND([a,h,odd]),self.AND([a,h,-odd])]
 @cache
 def angles(self,x,q):
  i,j=q[1:]
  t=[(1,4,0),(3,4,0),(2,4,0),(2,3,1),(2,3,0)]
  d={}
  for f,(u,v,w)in zip(self.flags(x,i),t):
   for g,(a,b,c)in zip(self.flags(x,j),t):
    p=price(4,u,a,v,b,w,c)
    if p:d.setdefault(p,[]).append(self.AND([f,g]))
  keys=[(p,self.AND([self.low(x),self.OR(vals)]))for p,vals in d.items()]
  return [self.OR(m for p,m in keys if p>=j)for j in range(1,13)]
 def combine(self,arr,h,bidir=False):
  if not arr:return []
  if len(arr)==1:return arr[0][:h]
  i=len(arr)//2;u=self.combine(arr[:i],h,bidir);v=self.combine(arr[i:],h,bidir)
  out=[self.new()for j in range(min(len(u)+len(v),h))]
  for i,f in enumerate([self.one]+u):
   for j,g in enumerate([self.one]+v):
    if i+j>=1 and i+j<=len(out):self.add(-f,-g,out[i+j-1])
    if bidir and i+j<len(out):self.add(u[i]if i<len(u)else -self.one,v[j]if j<len(v)else -self.one,-out[i+j])
  for f,g in zip(out,out[1:]):self.add(-g,f)
  return out
 @cache
 def balance(self,x,allowed=255):
  A=[]
  for i,j in combinations([l for l in range(8) if allowed>>l&1],2):
   q=Q(x,i,j)
   A.append([self.AND([self.z(q),u])for u in self.angles(x,q)])
  return [self.AND([self.low(x),-v])for v in reversed(self.combine(A,24,True))]
 @cache
 def rawedge(self,e):
  k=self.thresholds(self.b(e),6)
  return [self.OR([self.m(e)if i<=24 else -self.one,self.AND([-self.t(e)[1],k[(i-1)//12]]),
                   self.AND([-self.triple(e),k[(i-1)//6]])if i<=36 else -self.one,k[(i-1)//4]if i<=24 else -self.one])for i in range(1,49)]
 @cache
 def rawface(self,q):
  return self.combine([self.rawedge(f)for f in es(q)]+[self.angles(x,q)for x in vs(q)],61)[24:]
 @cache
 def cash_edge(self,e,q):
  core=self.rawedge(e)
  m=self.m(e)
  other=self.OR(self.small(e,u)[0]for u in adj(e)if u!=q)
  oh=self.OR(self.small(e,u)[1]for u in adj(e)if u!=q)
  zero,one=self.small(e,q)
  who=self.AND([m,-self.high(e),-zero,self.alive(e)])
  fees=[who,self.AND([who,self.OR([one,other,-oh])]),self.AND([who,self.OR([one,other])]),self.AND([who,other,-self.lowclient(e)])]
  return core[:16]+[self.AND([v,-w]) for v,w in zip(core[16:24],sum(([u]*2 for u in fees[::-1]),[]))]+core[24:]
 @cache
 def amount(self,q):
  return self.combine([self.cash_edge(f,q)for f in es(q)]+[self.angles(x,q)for x in vs(q)],60)[24:]
class General(Corners,Near):
 @cache
 def low(self,x):return self.degmiss(x)[3]
