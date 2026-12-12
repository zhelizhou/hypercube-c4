"""Hall obstruction containing one good M and any number of non-good M positions."""
import argparse
import gzip
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from local import Test, Solver, Q, E, flip, adj, es, vs, combinations
from functools import cache

class Hall(Test):
 @cache
 def m(self,e):
  b=self.thresholds(self.b(e),4)
  return self.AND([self.t(e)[1],b[2],-b[3]])

 @cache
 def failed(self,e,q):
  x,i=e
  k=next(j for j in q[1:] if j!=i)
  errors=[]
  for h in range(8):
   if h in (i,k):continue
   y=flip(x,h)
   triple=self.AND(self.edge(u) for u in es(Q(y,i,k)) if u!=E(y,i))
   errors.append(self.AND([self.o(e,h),-triple]))
  return self.OR(errors)

 @cache
 def small(self,e,q):
  others=[f for f in es(q) if f!=e]
  one,two=self.thresholds([v for f in others for v in self.b(f)],2)
  forbidden=[self.AND([self.OR(self.b(f)),-self.t(f)[1]])for f in others]
  return (self.AND([self.z(q),-one]),self.AND([self.z(q),-two,*[-v for v in forbidden]]))

 @cache
 def charge(self,q):
  seq=[]
  for e in es(q):
   c=[]
   for v in self.b(e):c.extend([v,self.AND([v,-self.t(e)[1]])])
   p=self.thresholds(c,6)
   m=self.m(e)
   bad=self.failed(e,q)
   df=[];more=[]
   for v in adj(e):
    if v==q:continue
    if v in self.qs:
     df.append(self.AND([self.z(v),-self.failed(e,v)]))
     more.append(self.z(v))
    else:
     a,b=self.small(e,v);df.append(a);more.append(b)
   p[2]=self.AND([p[2],-self.AND([m,bad,self.OR(df)])])
   p[3]=self.OR([p[3],self.AND([m,-self.AND([bad,self.OR(more)])])])
   seq.extend(p)
  return self.thresholds(seq,6)[4:]

def build(both=True):
 r=Hall();r.start(both)
 qs=r.qs=set()
 for h in (3,4,5):
  e=(1<<h,0)
  r.add(r.t(e)[0])
  for q in adj(e):
   if h not in q[1:] and all(k not in q[1:] for k in (1,2)):qs.add(q)
 for p in (1,2):
  for h in (3,4,5):
   for e in es(Q(1<<h,0,p)):
    if e!=(1<<h,0):r.add(r.edge(e))
 r.add(-r.edge(E(2,6)));r.add(-r.edge(E(3,7)))
 if not both:
  r.add(r.p((0,0,2))[3])
  r.add(-r.p((0,0,2))[4])
 # Require purity only at corners of empty squares involved in the calculation.
 active={}
 for q in sorted(qs):
  for e in es(q):
   for u in adj(e):
    for x in vs(u):
     active.setdefault(x,set()).add(u)
 for x in sorted(active):
  hit=r.OR([r.z(u) for u in sorted(active[x])])
  for a in combinations(range(8),4):
   r.add(-hit,*(r.edge(E(x,i)) for i in a))

 seq=[]
 for q in sorted(qs):
  seq += [r.AND([r.z(q),t]) for t in r.charge(q)]
 r.add(-r.thresholds(seq,2 if both else 1)[-1])
 return r

def verify(both,checker,generate):
 r=build(both)
 label='double' if both else 'single'
 path=HERE / ('starflow-'+label+'.drat.gz')
 print(label,'variables',r.n,'clauses',len(r.cls),flush=True)
 if generate:
  with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True) as s:
   ok=s.solve()
   print('SAT',ok,s.accum_stats(),flush=True)
   assert not ok
   raw=('\n'.join(s.get_proof())+'\n').encode()
  path.write_bytes(gzip.compress(raw,mtime=0))
 with tempfile.TemporaryDirectory() as d:
  cnf=Path(d)/'local.cnf'
  drat=Path(d)/'local.drat'
  with cnf.open('w') as f:
   print('p cnf',r.n,len(r.cls),file=f)
   for cl in r.cls:print(*cl,0,file=f)
  drat.write_bytes(gzip.decompress(path.read_bytes()))
  ans=subprocess.run([checker,str(cnf),str(drat)],capture_output=True,text=True)
  assert ans.returncode==0 and 's VERIFIED' in ans.stdout,ans.stdout[-2000:]
  print(label,'s VERIFIED',len(path.read_bytes()),'bytes compressed',flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('checker')
 p.add_argument('--generate',action='store_true')
 args=p.parse_args()
 for both in (True,False):
  verify(both,args.checker,args.generate)
