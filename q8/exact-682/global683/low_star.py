from coalition import *
class Low(Split):
 @cache
 def low(self,x):
  a=self.thresholds([-self.edge(E(x,i))for i in range(8)],5)
  self.add(-a[4])
  return a[3]
 @cache
 def m(self,e):
  return self.AND([super().m(e),-self.low(e[0]),-self.low(flip(*e))])
 @cache
 def odd(self,e):
  a=self.thresholds(self.b(e),6)
  return self.OR(self.AND([x,-y])for x,y in zip(a[::2],a[1::2]))
 @cache
 def payment(self,x,f,g):
  a=self.t(f)[1];b=self.t(g)[1]
  pure=self.OR([-a,-b,self.odd(f),self.odd(g)])
  more=self.AND([self.OR([-a,-self.odd(f)]),self.OR([-b,-self.odd(g)]),self.OR([-a,-b])])
  return [self.AND([self.low(x),u]) for u in (pure,more)]
 def charge(self,q):
  fees=[]
  for x in vs(q):
   f,g=[E(x,i)for i in q[1:]]
   fees+=self.payment(x,f,g)
  return self.charge4(q,tuple(fees))[:2]
def buildlow(mode,n=2):
 r=Low();r.refine=True;x=(0,0)
 for p in (1,2):r.add(r.z((0,0,p)))
 for h in (3,4,5):r.add(r.o(x,h))
 for h in (6,7):
  for y in (0,1):r.add(r.edge(E(y,h)))
  r.add(r.edge(E(1<<h,0)))
 r.add(r.m(x))
 for q in adj(x):r.add(-r.z(q),-r.failed(x,q))
 for h in (3,4,5):r.add(r.t((1<<h,0))[0])
 qs=sorted(Q(1<<h,0,k) for h in (3,4,5)for k in range(3,8) if k!=h)
 r.inc={q:r.z(q)for q in qs}
 seq=[]
 for q in qs:
  for e in es(q):
   f=r.low(e[0]);g=r.low(flip(*e))
   r.add(-r.z(q),-f,-g)
  seq.extend(r.AND([r.z(q),t]) for t in r.charge(q))
  r.p(q)
 if mode>0:
  lo=[r.low(x)for x in sorted({x for q in qs for x in vs(q)})]
  r.add(-r.thresholds(lo,mode+1)[-1])
 r.add(-r.thresholds(seq,n)[-1])
 return r,qs
def probe(mode,n,lim):
 r,qs=buildlow(mode,n);print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('SAT',mode,n,ok,s.accum_stats(),flush=True)
  if ok:
   M=set(s.get_model());r.show(M,qs)
   Path('/tmp/l'+str(mode)+str(n)+'.hex').write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':probe(*map(int,sys.argv[1:]))
