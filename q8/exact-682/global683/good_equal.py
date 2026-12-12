import sys
sys.path.insert(0,'review')
from equality_block import Patch,eq
from local import *
from chain import price
from itertools import combinations_with_replacement
from functools import cache
def expanded():
 yield from eq.cases()
 for a,b in combinations_with_replacement(range(2,6),2):
  r=(3,3,a,b)
  for u in range(1,a):
   t=(2,1,u,1)
   for h in product(*[(3,),range(9-max(3,a)),range(9-b),range(9-max(3,b))]):
    if sum(h)<=11-sum(r)+sum(t)-min(t):continue
    j=u==2 and h[2]==3 and a==b==3
    p=sum(35*price(r[i],t[i-1],t[i],r[i-1],r[(i+1)%4],h[i-1],h[i])+420*h[i]//t[i]for i in range(4))
    if p==840+210*(1+j):
     yield tuple((r[i],t[i-1],h[i-1])for i in range(4))
def rows():
 out=eq.vcheck2(expanded)
 assert len(out)==240 and [max(v[i] for z in out for v in z) for i in range(3)]==[4,3,4]
 return out+sorted(set(eq.objects(((3,2,3),)+((3,1,0),)*3)))
def heavy(row):
 return [i for i,(r,t,b)in enumerate(row)if (r,t,b)==(3,2,3)and row[i-1][0]==3]
class Full(Patch):
 @cache
 def centre(self,e):
  return self.AND([self.r(x)[3] for x in [e[0],flip(*e)]]+[self.bval(e)[3],self.tval(e)[2]])
 @cache
 def bad(self,e,q):
  x,i=e;k=next(j for j in q[1:]if j!=i)
  return self.OR([self.AND([self.o(e,h),-self.AND([self.edge(f) for f in es(Q(flip(x,h),i,k))if f!=E(flip(x,h),i)]+([self.edge(E(flip(v,k),h)) for v in (x,flip(x,i))] if '--full' in sys.argv else []))])for h in range(8)if h not in (k,i)])
 @cache
 def deficit(self,q,e):
  return self.AND([self.z(q)]+[self.r(x)[3]for x in vs(q)]+[-self.t(f)[1]for f in es(q)if f!=e]+[-u for f in es(q)if f!=e for u in self.b(f)])
 def constraints(self,q,table):
  self.allowed(q,table)
  for e in es(q):
   x=self.centre(e)
   self.add(-x,-self.z(q),self.deficit(q,e),self.bad(e,q))
   for u in adj(e):
    if u!=q:
     self.add(-x,-self.z(q),self.deficit(q,e),-self.z(u),self.deficit(u,e))
def build(table):
 r=Full();r.start(True)
 for x in (0,1):
  for k in range(3,8):r.add(r.edge(E(x,k)))
  r.add(-r.edge(E(flip(x,1),6+x)))
  for p in (1,2):
   for k in range(1,6):
    if k!=p:r.add(r.edge(E(flip(x,p),k)))
   for k in (3,4,5):r.add(r.edge(E(flip(flip(x,p),k),0)))
 for h in (3,4,5):
  e=(1<<h,0)
  r.add(r.t(e)[0])
  for q in adj(e):
   if h in q[1:]or 1 in q[1:] or 2 in q[1:]:continue
   r.constraints(q,table)
  for x in (1<<h,(1<<h)+1):r.paid(x,h)
 return r
def verify(exe,write=False):
 from pathlib import Path
 import gzip,tempfile,subprocess
 t=rows()
 print('table including deficits',len(t),'rows with M',len([r for r in t if heavy(r)]))
 r=build(t)
 print('vars',r.n,'clauses',len(r.cls),flush=True)
 f=Path('full-equality.drat.gz'if '--full'in sys.argv else 'good-equality.drat.gz')
 if write:
  with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True)as s:
   ok=s.solve()
   print('SAT',ok,s.accum_stats())
   if ok:raise ValueError('model found')
   f.write_bytes(gzip.compress(('\n'.join(s.get_proof())+'\n').encode(),mtime=0))
 with tempfile.TemporaryDirectory()as tmp:
  a=Path(tmp)/'f.cnf';b=Path(tmp)/'proof.drat'
  a.write_text('p cnf %d %d\n'%(r.n,len(r.cls))+''.join(' '.join(map(str,c))+' 0\n'for c in r.cls))
  b.write_bytes(gzip.decompress(f.read_bytes()))
  run=subprocess.run([exe,str(a),str(b)],capture_output=True)
  assert run.returncode==0 and b's VERIFIED' in run.stdout
  print('DRAT verified',f.stat().st_size)
if __name__=='__main__':verify(sys.argv[1],'--generate'in sys.argv)
