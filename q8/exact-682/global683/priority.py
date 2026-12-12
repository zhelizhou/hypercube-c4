from equity import *
class Weighted(Agent):
 @cache
 def rivals(self,e,q):
  x,i=e;k=next(t for t in q[1:]if t!=i)
  R=[];D=[]
  for j in range(8):
   if j in q[1:]:continue
   a=E(flip(x,j),i)
   mark=self.AND([self.o(e,j),self.act(a)])
   f=self.edge(E(flip(a[0],k),i))
   R.append(self.AND([mark,-f]));D.append(self.AND([mark,f]))
  return self.OR(R),self.OR(D)
def build_priority(w=3,top=4,bot=3,mode=0,scale=12):
 r=Weighted();r.level=2
 r.qset=list(root(r))
 for x in range(256):
  trig=r.OR([r.z(Q(x,i,j)) for i,j in combinations(range(8),2)])
  for group in combinations(range(8),4):r.add(-trig,*(r.edge(E(x,i))for i in group))
 for x in (0,1):r.add(-r.edge(E(2+x,6+x)))
 for q in ((0,0,1),(0,0,2)):r.add(-r.p(q)[3])
 n=scale*top//bot
 bit=[];r.data=[]
 for e,q,h in r.qset:
  k=q[2]
  for f in es(q):
   r.add(-r.z(q),-r.m(f),r.act(f))
  p=r.thresholds(r.p(q,10)+[r.m(f)for f in es(q)],10)[4:]
  rivals=[r.rivals(f,q)for f in es(q)if f!=e]
  cs=r.thresholds([a for a,b in rivals],3)
  allc=r.thresholds([r.OR([a,b]) for a,b in rivals],3)
  mul=w if k<=5 else 1
  score=[r.new()for _ in range(n+1)]
  for cnt in range(4):
   for num in range(cnt+1):
    # <=cnt rivals, <=num from R; weights are w or 1.
    d=mul+cnt+(w-1)*num
    f=[-r.z(q)]
    if cnt<3:f.append(allc[cnt])
    if num<3:f.append(cs[num])
    for units,b in enumerate(p,1):
     val=scale*mul*units//d
     if mode==1:val=scale*mul*units//d if k<=5 or num==0 else 0
     if mode>=2:
      val=scale*units//(cnt+1)
      special=scale*w//12
      if k<=5:val=max(val,min(special,scale*units//(num+1)))
      elif num:val=min(val,max(0,(scale*units-num*special)//(cnt+1-num)))
     if val>n:r.add(*f,-b);break
     if val:r.add(*f,-b,score[val-1])
  for a,b in zip(score,score[1:]):r.add(-b,a)
  bit+=score
  r.data.append((e,q,p,cs,score))
 r.add(-r.thresholds(bit,n+1)[-1])
 return r
def probe(w=3,top=4,bot=3,mode=0,lim=120000):
 t=time.monotonic();r=build_priority(w,top,bot,mode)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('case',w,top,bot,mode,ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model());r.show(M,[q for e,q,h in r.qset])
   for e,q,p,cs,score in r.data:
    if r.z(q)in M:print('payment',q,sum(v in M for v in p),sum(v in M for v in cs),sum(v in M for v in score))
   Path('qualities/P%d%d%d%d.hex'%(w,top,bot,mode)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':probe(*map(int,sys.argv[1:]))
