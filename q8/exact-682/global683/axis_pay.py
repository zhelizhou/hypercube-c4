from idle_star import *
def sub(key):
 from marked_pay import build
 s=int(key[0]);kind=key[1];k=int(key[2])
 # S cases start with an R incidence, C cases have none.
 from split_pay import construct
 r=construct(s,4 if s==2 else 6) if s==2 else build(0,3,1,1,16)
 if s==0:
  for e,q,h in r.qset:r.p(q)
  less=-r.thresholds([a for e,q,p,c,z in r.data for a in z],16)[-1]
  bad=[];cont=[]
  for e,q,p,c,z in r.data:
   bad.append(r.AND([r.z(q),p[0],r.OR([r.one if q[2]<=5 else -p[11],p[12]])]))
   for f in es(q):
    r.add(less,-r.z(q),-r.m(f),-r.alive(f),-r.lowclient(f))
    cont.append(r.AND([r.z(q),r.m(f),-r.thin(f)[0]]))
    if f==e:continue
    x,i=f
    for j in range(8):
     if j in q[1:]:continue
     a=E(flip(x,j),i)
     r.add(less,-r.z(q),-r.o(f,j),-r.lowclient(a),-r.alive(a))
     cont.append(r.AND([r.z(q),r.o(f,j),r.high(a),-r.thin(a)[0],r.alive(a)]))
  r.add(less,*bad);r.add(*cont)
 R=[r.z(q)for e,q,h in r.qset if q[2]<=5]
 if kind=='C':
  for v in R:r.add(-v)
  r.add(r.z(Q(8,0,6)))
  for h in (4,5):r.add(r.z(Q(1<<h,0,k)))
  for x in (0,1):
   for h in (3,4,5):
    l=3+(h-3+(1 if x==0 or int(key[3]) else 2))%3
    r.add(-r.edge(E(flip(x,h),l)))
 else:
  r.add(r.z(Q(8,0,4)))
  if k==2:r.add(r.thresholds(R,2)[1])
  else:
   r.add(-r.thresholds(R,2)[1])
   r.add(r.z(Q(16,0,6)));r.add(r.z(Q(32,0,k)))
 if 't' in key:
  for e,q,h in r.qset:
   if q[2] in (6,7) and key[1]!='C'and e[0]==8:r.add(-r.z(q))
 if 'a' in key:
  from propagate import augment
  augment(r,key)
 if 'u' in key:insist(r,2)
 return r
if __name__=='__main__':
 run.__globals__['mk']=sub
 run(sys.argv[1],int(sys.argv[2]))
