"""A user whose other two partners have no exceptional contacts."""
import scope4 as sub
from scope4 import *
from angle_flow import Corners
class Check(Corners,Double):
 @cache
 def isfive(self,x):return self.r(x)[3]
 @cache
 def floater(self,e):
  x,i=e
  res=[]
  for h in range(8):
   if h==i:continue
   a=E(flip(x,h),i)
   guards=[]
   for j in range(8):
    if j in (h,i):continue
    f=E(flip(a[0],j),i)
    y,z=f[0],flip(*f)
    # f is the other partner, cannot have empty R incidence.
    u=self.AND([self.isfive(y),self.isfive(z)])
    reg=self.AND([self.t(f)[1],self.OR([self.isfive(y),self.isfive(z)]),self.OR([self.low(y),self.low(z)])])
    ok=[self.OR([u,reg])]
    for q in adj(f):
     k=next(l for l in q[1:]if l!=i)
     if k==j:continue
     conditions=[self.edge(E(flip(a[0],k),i))]
     for v in (flip(y,k),flip(z,k)):
      conditions+=[-self.low(v),self.OR([u,self.isfive(v)])]
     if self.precise:conditions.append(self.OR([-u,-self.p(q,5)[4]]))
     ok.append(self.OR([-self.z(q),self.AND(conditions)]))
    guards.append(self.OR([-self.o(a,j),self.AND(ok)]))
   res.append(self.AND([self.o(e,h),self.strong(a),*guards]))
  return self.OR(res)
def make(waste,pr=0):
 Check.precise=pr;sub.Double=Check
 r=sub.build(waste,5,4)
 # modify strict to non-strict via build
 return r
def tryone(v,precise=0,limit=50000):
 t=time.monotonic();r=make(v,precise)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(limit);ok=s.solve_limited()
  print('case',v,precise,ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model())
   for e,m in zip(r.keys,r.touch):
    if m in M:print('usage',e,r.floater(e) in M)
   r.show(M,r.qset)
   Path('isolated/H%d_%d.hex'%(v,precise)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':tryone(*map(int,sys.argv[1:]))
