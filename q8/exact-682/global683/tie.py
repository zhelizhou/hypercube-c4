from priority import *
def force(r,a,q):
 x,i=a
 r.add(r.act(a))
 for j in range(8):
  if i==j:continue
  t=E(flip(x,j),i)
  for u in adj(t):
   if u==q or j in u[1:]:continue
   r.add(-r.o(a,j),-r.z(u),-r.p(u,5)[4])
   for f in es(u):
    r.add(-r.o(a,j),-r.z(u),-r.m(f),-r.p(u,5)[3])
def build(u,third=0):
 r=Weighted();r.level=2
 r.qset=list(root(r));q=Q(8,0,6)
 r.add(r.z(q))
 for x in range(256):
  trig=r.OR([r.z(Q(x,i,j)) for i,j in combinations(range(8),2)])
  for group in combinations(range(8),4):r.add(-trig,*(r.edge(E(x,i))for i in group))
 for f in es(q):r.add(-r.m(f))
 p=r.p(q,9);r.add(p[7]);r.add(-p[8])
 r.add(r.o((72,0),u))
 r.ca=[(0,0),(flip(72,u),0)]
 r.add(r.edge(E(flip(8,u),0)))
 if third:
  f=(8,6)
  r.add(r.o(f,third));c=E(flip(8,third),6);r.ca.append(c)
  r.add(r.edge(E(flip(c[0],0),6)))
 for a in r.ca:force(r,a,q)
 return r
def probe(u,third=0,lim=150000):
 t=time.monotonic();r=build(u,third)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('case',u,third,ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model())
   Path('qualities/T%d%d.hex'%(u,third)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':probe(*map(int,sys.argv[1:]))
