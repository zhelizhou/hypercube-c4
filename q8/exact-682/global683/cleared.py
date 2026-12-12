"""Saturated own payments. Three refutations for K=4 at arbitrary degrees."""
from residual import table, Solver, E, Q, vs, es, adj, flip
from four_zero import Zero,PAIR,shared_violation
from mutual_zero import make0
from pathlib import Path
import gzip, subprocess, tempfile, sys
def setup(rows,shared):
 r=Zero()
 for i in range(8):r.add((-1 if i<4 else 1)*r.edge((0,i)))
 r.paid_root()
 m=[];touched={}
 for i,j in PAIR:
  q=(0,i,j)
  r.allowed(q,rows)
  all2=r.AND([r.t(g)[1]for g in es(q)])
  for e in es(q):
   passing=r.AND([r.z(q),r.centre(e),-r.bad(e,q)])
   m.append(passing)
   high=r.OR(r.deficit(w,e)for w in adj(e) if w!=q)
   m.append(r.AND([passing,high]))
   for w in adj(e):
    if w==q:continue
    r.add(-r.z(q),-r.centre(e),-r.z(w),r.deficit(w,e),all2)
    for f in es(w):
     if f!=e:r.add(-r.z(q),-r.centre(e),-r.z(w),r.deficit(w,e),-r.OR(r.b(f)),r.t(f)[1])
   if shared:continue
   x,a=e;k=i if a==j else j
   for h in range(8):
    if h in (i,j):continue
    A=E(flip(x,h),a)
    use=r.AND([r.z(q),r.o(e,h),r.strong(A)])
    r.add(-use,-r.strong(e))
    if not x:
     flag7=r.AND(r.edge(g)for g in es(Q(A[0],a,k))if g!=A)
     others=r.AND([r.r(v)[3]for v in vs(q)if v])
     clear=r.AND([r.tval(e)[2],others,flag7]+[-r.centre(g)for g in es(q)])
     use=r.AND([use,-clear])
    touched.setdefault(e,[]).append(use)
 if shared:
  shared_violation(r)
 else:
  # At most six resources on the six faces, each of size at most two.
  ct=r.thresholds([r.OR(touched[e])for e in sorted(touched)for i in range(2)],13)
  cm=r.thresholds(m,13)
  r.add(*(r.AND([a,-b]) for a,b in zip(ct,cm)))
 return r
def mutual():
 r=make0()
 for j in (4,5):
  q=Q(1<<j,0,3)
  r.add(-r.thresholds([r.deg(x)[3]for x in vs(q)],2)[1])
 return r
def verify(r,checker,label,generate):
 path=Path('cleared-'+label+'.drat.gz')
 print(label,'variables',r.n,'clauses',len(r.cls),flush=True)
 if generate:
  with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True)as s:
   s.conf_budget(180000);ok=s.solve_limited()
   print(label,'sat',ok,s.accum_stats(),flush=True)
   if ok is not False:return
   path.write_bytes(gzip.compress(('\n'.join(s.get_proof())+'\n').encode(),mtime=0))
 with tempfile.TemporaryDirectory()as td:
  a=Path(td)/'f.cnf';b=Path(td)/'proof.drat'
  a.write_text('p cnf %d %d\n'%(r.n,len(r.cls))+''.join(' '.join(map(str,c))+' 0\n'for c in r.cls))
  b.write_bytes(gzip.decompress(path.read_bytes()))
  rep=subprocess.run([checker,str(a),str(b)],capture_output=True)
  assert rep.returncode==0 and b's VERIFIED' in rep.stdout
  print(label,'DRAT verified',path.stat().st_size,flush=True)
if __name__=='__main__':
 rows=table()
 assert len(rows)==572
 for label,r in [('shared',setup(rows,True)),('mutual',mutual()),('low',setup(rows,False))]:
  verify(r,sys.argv[1],label,'--generate'in sys.argv)
