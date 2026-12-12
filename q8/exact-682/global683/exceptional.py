"""At most one positive four-degree vertex in a collection of active partner faces."""
from one_low import *
from functools import cache
class Point(Low):
 @cache
 def mark(self,x):
  a=self.new();self.add(-a,self.low(x))
  return a
 @cache
 def normal(self,x):return self.AND([self.low(x),-self.mark(x)])
def build(key):
 r=Point();r.refine=True;x=(0,0)
 for p in (1,2):r.add(r.z((0,0,p)))
 for h in (3,4,5):r.add(r.o(x,h))
 for h in (6,7):
  for y in (0,1):r.add(r.edge(E(y,h)))
  r.add(r.edge(E(1<<h,0)))
 centers=[x]
 if key!='one':
  k,j,u=map(int,key)
  q=Q(8,0,k);r.add(r.z(q));e=es(q)[j]
  b=E(flip(e[0],u),e[1]);r.add(r.o(b,u));centers.append(b)
 inc={};first=[];nor=[]
 for B in centers:
  x,i=B;r.add(r.m(B))
  for q in adj(B):r.add(-r.z(q),-r.failed(B,q))
  H=(3,4,5) if B==(0,0) else [j for j in range(8)if j!=i]
  for h in H:
   a=E(flip(x,h),i);v=r.one if B==(0,0)else r.o(B,h)
   r.add(-v,r.t(a)[0])
   low=r.OR([r.normal(a[0]),r.normal(flip(*a))])
   for u,z in ((a[0],flip(*a)),(flip(*a),a[0])):
    r.add(-v,-r.normal(u),r.isfive(z))
   r.add(-v,-low,r.t(a)[1])
   r.add(-v,-low,-r.thresholds(r.b(a),3)[2])
   for q in adj(a):
    if h in q[1:] or B==(0,0) and any(j in q[1:] for j in (1,2)):continue
    k=next(j for j in q[1:] if j!=i)
    r.add(-v,-r.z(q),-low,r.edge(E(flip(x,k),i)))
    for y in (a[0],flip(*a)):
     r.add(-v,-r.z(q),-r.normal(flip(y,k)))
     r.add(-v,-r.z(q),-low,r.isfive(flip(y,k)))
    inc.setdefault(q,[]).append(r.AND([v,-low]))
    if B==(0,0):first.append(q)
    nor.append(r.AND([v,low]))
 r.inc={q:r.AND([r.z(q),r.OR(l)]) for q,l in sorted(inc.items())}
 seen=sorted({x for q in first for x in vs(q)})
 allseen=sorted({x for q in inc for x in vs(q)})
 r.add(*(r.AND([r.mark(x),r.OR(r.z(q)for q in first if x in vs(q))])for x in seen))
 r.add(-r.thresholds([r.mark(x)for x in seen],2)[-1])
 for x in sorted(set(allseen)-set(seen)):r.add(-r.mark(x))
 if key!='one':r.add(r.inc[Q(8,0,int(key[0]))])
 for q,a in r.inc.items():
  # On a partner square excluded because of a zero-budget low corner,
  # the other three corners are five and there is no M; force 4p=4.
  use=[]
  for B in centers:
   x,i=B
   if i not in q[1:]:continue
   for h in range(8):
    if h in q[1:]:continue
    e=E(flip(x,h),i)
    if e in es(q):use.append(r.AND([r.o(B,h),r.z(q),r.OR([r.normal(e[0]),r.normal(flip(*e))])]))
  if not use:continue
  trigger=r.OR(use)
  for e in es(q):r.add(-trigger,-r.m(e))
  fees=[u for x in vs(q) for u in r.payment(x,*[E(x,i) for i in q[1:]])]
  r.add(-trigger,-r.thresholds(fees+r.p(q),5)[4])
 seq=[];n=2 if key=='one'else 3
 for q,a in r.inc.items():
  fees=[]
  for x in vs(q):
   if x in seen:fees+=r.payment(x,*[E(x,i)for i in q[1:]])
  seq.extend(r.AND([a,t]) for t in r.charge4(q,tuple(fees))[:n])
 pay=r.thresholds(seq,n)
 extra=[]
 for x in seen:extra.extend(r.AND([r.mark(x),-v])for v in corner(r,x))
 if key=='one':r.add(-pay[0],-r.thresholds(pay+extra,n)[-1])
 else:r.add(-r.thresholds(pay+extra,n)[-1])
 return r
def run(key,lim,exe):
 t=time.monotonic();r=build(key)
 p=Path('exceptions');p.mkdir(exist_ok=True);f=p/(key+'.drat.gz')
 if lim:
  with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=bool(exe))as s:
   s.conf_budget(lim);ok=s.solve_limited()
   print(key,'size',r.n,len(r.cls),'SAT',ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
   if ok:
    M=set(s.get_model())
    (p/(key+'.hex')).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
   if ok!=False:return
   if exe:f.write_bytes(gzip.compress(('\n'.join(s.get_proof())+'\n').encode(),mtime=0))
 if exe:
  with tempfile.TemporaryDirectory()as tmp:
   a=Path(tmp)/'f.cnf';b=Path(tmp)/'proof.drat'
   a.write_text('p cnf %d %d\n'%(r.n,len(r.cls))+''.join(' '.join(map(str,c))+' 0\n'for c in r.cls))
   b.write_bytes(gzip.decompress(f.read_bytes()))
   rep=subprocess.run([exe,str(a),str(b)],capture_output=True)
   assert rep.returncode==0 and b's VERIFIED' in rep.stdout
   print(key,'DRAT verified',r.n,len(r.cls),f.stat().st_size,flush=True)
if __name__=='__main__':
 import multiprocessing as mp
 exe=sys.argv[1] if sys.argv[1]!='-'else None
 lim=int(sys.argv[2])
 chosen=sys.argv[3:]or list(specs())
 with mp.get_context('fork').Pool(min(4,len(chosen)),maxtasksperchild=1) as p:p.starmap(run,[(j,lim,exe)for j in chosen],chunksize=1)
