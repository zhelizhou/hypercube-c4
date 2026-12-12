"""Residual resource zero. Recompute the table and anchor an active centre."""
from good_equal import *
from pathlib import Path
import gzip,subprocess,tempfile

def amount(row):
 j=len(heavy(row));r,t,b=zip(*row)
 return (j-4)*210+sum(420*b[i]//t[i]+35*price(r[i],t[i],t[i-3],r[i-1],r[i-3],b[i],b[i-3]) for i in range(4))
def marked():
 for a,b in combinations_with_replacement(range(2,6),2):
  r=(3,3,a,b)
  for t in product((2,),range(1,min(3,a)),range(1,a),range(1,min(3,b))):
   f=11-sum(r)+sum(t)-min(t)
   for h in product((3,),range(9-max(3,a)),range(9-b),range(9-max(3,b))):
    if sum(h)<f:continue
    row=tuple((r[i],t[i-1],h[i-1])for i in range(4))
    j=len(heavy(row));d=amount(row)
    if d==420*j:
     # All M on this square cross from a deficit.
     if all(row[i-1][1]==row[(i+1)%4][1]==1 for i in heavy(row)):yield row
    if j==1 and d<420:
     assert d in (0,210)
     yield row
def table():
 def src():
  yield from eq.cases()
  yield from marked()
 a=eq.vcheck2(src)
 assert [max(v[i] for z in a for v in z) for i in range(3)]==[4,3,4]
 print('values multiplied by 210',Counter((len(heavy(row)),amount(row)) for row in a))
 return a
class Local(Full):
 @cache
 def atmostone(self,q,e):
  f=[v for v in es(q)if v!=e]
  bad=self.OR(self.AND([self.OR(self.b(v)),-self.t(v)[1]])for v in f)
  two=self.thresholds([a for v in f for a in self.b(v)],2)[1]
  return self.AND([-bad,-two])
 @cache
 def bound(self,e,k):
  return self.AND(self.OR([-self.z(u),self.deficit(u,e) if k==0 else self.atmostone(u,e)]) for u in adj(e))
 def constrain(self,q,rows):
  self.allowed(q,rows)
  for e in es(q):
   m=self.centre(e)
   for u in adj(e):
    if u==q:continue
    # When D(q) >= 2 the other square has to be a deficit.
    self.add(-self.z(q),-m,-self.z(u),self.atmostone(q,e),self.deficit(u,e))
    self.add(-self.z(q),-m,-self.z(u),self.deficit(q,e),self.atmostone(u,e))
def anchor(r,both):
 r.start(both)
 for x in (0,1):
  for k in range(3,8):r.add(r.edge(E(x,k)))
  r.add(-r.edge(E(flip(x,1),6+x)))
  for p in (1,2):
   for k in (3,4,5):
    r.add(r.edge(E(flip(x,p),k)));r.add(r.edge(E(flip(x,k),p)))
    r.add(r.edge(E(flip(flip(x,p),k),0)))
 if not both:
  r.add(r.p((0,0,2))[3])
  r.add(-r.p((0,0,2))[4])
 for k in (3,4,5):r.add(r.t((1<<k,0))[0])
 return [Q(1<<k,0,a) for k in (3,4,5) for a in range(3,8)if a!=k]
def run(rows,both,generate=False,exe=None):
 r=Local();qs=anchor(r,both)
 for q in qs:r.constrain(q,rows)
 for h in (3,4,5):
  for x in (1<<h,(1<<h)+1):r.paid(x,h)
 print('both',both,'vars',r.n,'clauses',len(r.cls),flush=True)
 path=Path('residual-'+str(int(both))+'.drat.gz')
 if generate:
  with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True) as s:
   s.conf_budget(450000);ok=s.solve_limited();print('SAT',ok,s.accum_stats(),flush=True)
   if ok:r.show(s.get_model(),qs)
   if ok!=False:return
   path.write_bytes(gzip.compress(('\n'.join(s.get_proof())+'\n').encode(),mtime=0))
 if exe:
  with tempfile.TemporaryDirectory()as tmp:
   a=Path(tmp)/'f.cnf';b=Path(tmp)/'proof.drat'
   a.write_text('p cnf %d %d\n'%(r.n,len(r.cls))+''.join(' '.join(map(str,c))+' 0\n'for c in r.cls))
   b.write_bytes(gzip.decompress(path.read_bytes()))
   rep=subprocess.run([exe,str(a),str(b)],capture_output=True)
   assert rep.returncode==0 and b's VERIFIED' in rep.stdout
   print('DRAT verified',path.stat().st_size)
if __name__=='__main__':
 rows=table()
 for b in (True,False):run(rows,b,'--generate' in sys.argv,sys.argv[1])
