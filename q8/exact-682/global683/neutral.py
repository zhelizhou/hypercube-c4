from coalition import *
class Core(Split):
 @cache
 def low(self,x):
  return self.thresholds([-self.edge(E(x,i))for i in range(8)],4)[-1]
def build(key):
 r=Core();r.refine=True;x=(0,0)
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
  for v in vs(q):r.pure(v)
 inc={};first=[]
 for B in centers:
  x,i=B;r.add(r.m(B));r.pure(x);r.pure(flip(x,i))
  for q in adj(B):r.add(-r.z(q),-r.failed(B,q))
  H=(3,4,5) if B==(0,0) else [j for j in range(8)if j!=i]
  for h in H:
   a=E(flip(x,h),i);v=r.one if B==(0,0)else r.o(B,h)
   r.add(-v,r.t(a)[0])
   low=r.OR([r.low(a[0]),r.low(flip(*a))])
   # a low at T forces exactly one four and two D-axis empty faces
   for y in (a[0],flip(*a)):
    r.add(-v,-r.thresholds([-r.edge(E(y,l))for l in range(8)],5)[-1])
   r.add(-v,-low,r.t(a)[1]);r.add(-v,-r.low(a[0]),-r.low(flip(*a)))
   r.add(-v,-low,-r.thresholds(r.b(a),3)[2])
   if B==(0,0):first.append(low)
   for q in adj(a):
    if h in q[1:] or B==(0,0) and any(j in q[1:] for j in (1,2)):continue
    k=next(j for j in q[1:] if j!=i)
    r.add(-v,-r.z(q),-low,r.edge(E(flip(x,k),i)))
    for y in (a[0],flip(*a)):r.add(-v,-r.z(q),-r.low(flip(y,k)))
    inc.setdefault(q,[]).append(r.AND([v,-low]))
 r.add(*first)
 r.inc={q:r.AND([r.z(q),r.OR(l)]) for q,l in sorted(inc.items())}
 seq=[];n=2 if key=='one'else 3
 for q,a in r.inc.items():
  seq.extend(r.AND([a,t])for t in r.charge4(q)[:n])
 r.add(-r.thresholds(seq,n)[-1])
 return r
def run(key,lim,exe):
 t=time.monotonic();r=build(key)
 p=Path('neutral');p.mkdir(exist_ok=True);f=p/(key+'.drat.gz')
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
