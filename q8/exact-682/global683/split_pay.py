from marked_pay import *
def construct(s,k,relax=0):
 r=build(s,3,1,1,4 if s==1 else 15 if relax else 16)
 for e,q,h in r.qset:r.p(q)
 if s<2:
  q=Q(8,0,k);r.add(r.z(q));z=[]
  for f in es(q):
   z.append(r.AND([r.m(f),-r.thin(f)[0]]))
   if f==(8,0):continue
   x,i=f
   for j in range(8):
    if j in q[1:]:continue
    a=E(flip(x,j),i)
    z.append(r.AND([r.o(f,j),r.high(a),-r.thin(a)[0],r.alive(a)]))
  r.add(*z)
 else:
  if k==4:r.add(r.z(Q(8,0,4)))
  if k==6:
   for e,q,h in r.qset:
    if q[2]<=5:r.add(-r.z(q))
   r.add(r.z(Q(8,0,6)))
 if s!=1 and not relax:
  # In a global tie there are no eligible low clients. Demand 17 or exact local form.
  less=-r.thresholds([a for e,q,p,c,z in r.data for a in z],16)[-1]
  bad=[]
  for e,q,p,c,z in r.data:
   bad.append(r.AND([r.z(q),p[0],r.OR([r.one if q[2]<=5 else -p[11],p[12]])]))
   for f in es(q):
    r.add(less,-r.z(q),-r.m(f),-r.alive(f),-r.lowclient(f))
    if f==e:continue
    x,i=f
    for j in range(8):
     if j in q[1:]:continue
     a=E(flip(x,j),i)
     r.add(less,-r.z(q),-r.o(f,j),-r.lowclient(a),-r.alive(a))
  r.add(less,*bad)
 return r
def trial(s,k,lim=110000,relax=0):
 t=time.monotonic();r=construct(s,k,relax)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as sol:
  sol.conf_budget(lim);ok=sol.solve_limited()
  print('case',s,k,ok,sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(sol.get_model())
   r.show(M,[q for e,q,h in r.qset])
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),[sum(v in M for v in c)for c in cs],sum(v in M for v in score))
   Path('qualities/S%d%d%d.hex'%(s,k,relax)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':trial(*map(int,sys.argv[1:]))
