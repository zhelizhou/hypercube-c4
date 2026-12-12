from priority import *
def build(w=17,n=15,case=0):
 r=Weighted();r.level=2
 r.qset=list(root(r))
 for x in range(256):
  trig=r.OR([r.z(Q(x,i,j)) for i,j in combinations(range(8),2)])
  for group in combinations(range(8),4):r.add(-trig,*(r.edge(E(x,i))for i in group))
 for x in (0,1):r.add(-r.edge(E(2+x,6+x)))
 for q in ((0,0,1),(0,0,2)):r.add(-r.p(q)[3])
 bit=[];r.data=[]
 for e,q,h in r.qset:
  k=q[2]
  for f in es(q):
   if f!=e:r.add(-r.z(q),-r.m(f))
   else:
    r.add(-r.z(q),-r.m(f),r.act(f))
    r.add(-r.z(q),-r.m(f),-r.p(q)[3])
  p=r.thresholds(r.p(q,10)+[r.m(f)for f in es(q)],10)[4:]
  rivals=[r.rivals(f,q)for f in es(q)if f!=e]
  cs=r.thresholds([a for a,b in rivals],3)
  allc=r.thresholds([r.OR([a,b]) for a,b in rivals],3)
  score=[r.new()for _ in range(n+1)]
  for cnt in range(4):
   for num in range(cnt+1):
    f=[-r.z(q)]
    if cnt<3:f.append(allc[cnt])
    if num<3:f.append(cs[num])
    for units,b in enumerate(p,1):
     val=12*units//(cnt+1)
     if k<=5:val=max(val,min(w,12*units//(num+1)))
     elif num:val=min(val,max(0,(12*units-num*w)//(cnt+1-num)))
     if val>n:r.add(*f,-b);break
     if val:r.add(*f,-b,score[val-1])
  for a,b in zip(score,score[1:]):r.add(-b,a)
  bit+=score
  r.data.append((e,q,p,cs,score))
 r.add(-r.thresholds(bit,n+1)[-1])
 if case==1:
  r.add(*[r.AND([r.z(q),p[0],-p[3]])for e,q,p,c,z in r.data])
 if case==2:
  r.add(*[r.AND([r.z(q),p[0]])for e,q,p,c,z in r.data if q[2]<=5])
 if case==3:
  r.add(*[r.AND([r.z(q),p[0],p[3],-p[4]])for e,q,p,c,z in r.data])
 if case==4:
  r.add(*[r.AND([r.z(q),p[4]])for e,q,p,c,z in r.data])
 return r
def probe(w,n,case=0,lim=130000):
 t=time.monotonic();r=build(w,n,case)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('case',w,n,case,ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model());r.show(M,[q for e,q,h in r.qset])
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),sum(v in M for v in cs),sum(v in M for v in score))
   Path('qualities/L%d%d%d.hex'%(w,n,case)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':probe(*map(int,sys.argv[1:]))
