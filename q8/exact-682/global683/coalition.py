"""One and two strong centres using only partner faces, after non-strong centres."""
from strong_star import FullStar
from local import *
from pathlib import Path
from functools import cache
import gzip,sys,tempfile,subprocess,time
class Split(FullStar):
 @cache
 def isfive(self,x):
  a=self.thresholds([-self.edge(E(x,i))for i in range(8)],4)
  return self.AND([a[2],-a[3]])
 @cache
 def small(self,e,q):
  a,b=super().small(e,q)
  if not self.refine:return a,b
  allfive=self.AND([self.isfive(x) for x in vs(q)])
  return self.AND([a,allfive]),self.AND([b,self.OR([allfive,self.AND([self.t(f)[1]for f in es(q)])])])
 @cache
 def charge4(self,q,extra=()):
  # For non-strong M, deduct from this actual bad face two shares if the other
  # is a deficit, one if it has 1 share, zero otherwise. Both inside:
  # divide equally over bad faces if both bad.
  seq=[]
  for e in es(q):
   arr=[]
   for v in self.b(e):arr.extend([v,self.AND([v,-self.t(e)[1]])])
   p=self.thresholds(arr,8);m=self.m(e);bad=self.failed(e,q)
   df=[];more=[]
   for u in adj(e):
    if u==q:continue
    a,b=self.small(e,u)
    inside=self.inc.get(u,-self.one)
    if inside!=-self.one:
     df.append(self.AND([inside,-self.failed(e,u)]))
     more.append(inside)
    if inside!=self.one:
     df.append(self.AND([-inside,a]))
     more.append(self.AND([-inside,b]))
   p[2]=self.AND([p[2],-self.AND([m,bad,self.OR(df)])])
   p[3]=self.OR([p[3],self.AND([m,-self.AND([bad,self.OR(more)])])])
   seq.extend(p)
  return self.thresholds(seq+list(extra),8)[4:]
def specs():
 yield 'one'
 for k in (4,6):
  for j in (1,2):
   for group in [(1,2),(3,),(4,5),(6,7)]:
    u=next(t for t in group if t!=k)
    yield str(k)+str(j)+str(u)
def build(key,local=False):
 r=Split();r.refine=local==2;x=(0,0)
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
 inc={}
 for B in centers:
  x,i=B;r.add(r.m(B))
  for q in adj(B):r.add(-r.z(q),-r.failed(B,q))
  r.pure(x);r.pure(flip(x,i))
  H=(3,4,5) if B==(0,0) else [j for j in range(8)if j!=i]
  for h in H:
   a=E(flip(x,h),i);v=r.one if B==(0,0)else r.o(B,h)
   r.add(-v,r.t(a)[0])
   for q in adj(a):
    if h in q[1:] or B==(0,0) and any(j in q[1:] for j in (1,2)):continue
    inc.setdefault(q,[]).append(v)
 r.inc={q:r.AND([r.z(q),r.OR(l)]) for q,l in sorted(inc.items())}
 active={}
 for q in r.inc:
  for e in es(q):
   for u in adj(e):
    for x in vs(u):active.setdefault(x,set()).add(u)
 for x in sorted(active):
  trigger=r.OR([r.inc[q] for q in sorted(active[x]) if q in r.inc]) if local else r.OR([r.z(q)for q in sorted(active[x])])
  for group in combinations(range(8),4):r.add(-trigger,*(r.edge(E(x,i))for i in group))
 seq=[];n=2*len(centers)
 for q,a in r.inc.items():
  seq.extend(r.AND([a,t])for t in r.charge4(q)[:n])
 r.add(-r.thresholds(seq,n)[-1])
 return r
def run(key,lim,exe,local):
 t=time.monotonic();r=build(key,local)
 p=Path(['coalition','contact','narrow'][local]);p.mkdir(exist_ok=True)
 f=p/(key+'.drat.gz')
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
 local=2 if "--narrow"in sys.argv else int("--contact"in sys.argv)
 chosen=[key for key in sys.argv[3:]if key not in ("--narrow","--contact")]or list(specs())
 with mp.get_context('fork').Pool(min(4,len(chosen)),maxtasksperchild=1) as p:p.starmap(run,[(j,lim,exe,local)for j in chosen],chunksize=1)
