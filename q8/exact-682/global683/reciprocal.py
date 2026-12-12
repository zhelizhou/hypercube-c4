"""Two active deficit centres in opposite positions in one O, on the actual graph."""
from coalition import *
from residual import anchor
from chain import price
class Bid(Split):
 @cache
 def demand(self,e):
  # tests for a positive demand and for demand two. All own faces of
  # positive demand centres have only degree-five corners.
  x,i=e
  cond=[self.m(e)]
  extra=[]
  for q in adj(e):
   a,b=self.small(e,q)
   cond.extend([self.OR([-self.z(q),b]),self.OR([-self.z(q),-self.failed(e,q)])])
   cond.extend(self.OR([-self.z(q),self.isfive(v)])for v in vs(q))
   extra.append(a)
  cond.append(self.OR(extra))
  cond.extend(self.OR([-self.o(e,r),self.t(E(flip(x,r),i))[0]])for r in range(8)if i!=r)
  a=self.AND(cond)
  return a,self.AND([a]+[self.OR([-self.z(q),self.small(e,q)[0]])for q in adj(e)])
 @cache
 def rival(self,e):
  x,i=e
  return [self.OR(self.AND([self.o(e,h),self.demand(E(flip(x,h),i))[j]])for h in range(8)if i!=h)for j in range(2)]
 @cache
 def deg(self,x):
  return self.thresholds([-self.edge(E(x,i))for i in range(8)],6)
 @cache
 def tau(self,e):return self.thresholds([self.z(q)for q in adj(e)],5)
 @cache
 def beta(self,e):return self.thresholds(self.b(e),7)
 @cache
 def par(self,e):return self.OR(self.AND([a,-b])for a,b in zip(self.beta(e)[::2],self.beta(e)[1::2]))
 def neg(self,a,k):return [-a[k-1]if k else -self.one,a[k]if k<len(a)else -self.one]
 def pay(self,e,q):
  x,i=e
  rebate=self.AND([self.m(e),self.isfive(x),self.isfive(flip(x,i)),self.OR(self.small(e,w)[0]for w in adj(e)if w!=q)])
  out=[self.new()for i in range(68)]
  for k in range(1,5):
   for b in range(8-k):
    val=12*b//k
    neg=self.neg(self.tau(e),k)+self.neg(self.beta(e),b)
    if val>0:
     if k==2 and b==3:self.add(*neg,rebate,out[val-1]);val-=6
     self.add(*neg,out[min(68,val)-1])
  for a,b in zip(out,out[1:]):self.add(-b,a)
  return out
 def vertex(self,x,q):
  y,z=[flip(x,i)for i in q[1:]]
  f,g=[E(x,i)for i in q[1:]]
  out=[self.new()for i in range(24)]
  for d in (4,5):
   for a,b in product(range(1,d),repeat=2):
    for h,j,k,l in product(range(2)if d==4 else (0,),repeat=4):
     v=price(d,a,b,4-h,4-j,k,l)
     if not v:continue
     t=self.neg(self.deg(x),d)+self.neg(self.tau(f),a)+self.neg(self.tau(g),b)
     if d==4:t+=[s if not n else -s for s,n in zip([self.isfive(y),self.isfive(z),self.par(f),self.par(g)],(h,j,k,l))]
     self.add(*t,out[v-1])
  for a,b in zip(out,out[1:]):self.add(-b,a)
  return out
 def merge(self,a,b,n):
  out=[self.new()for j in range(min(n,len(a)+len(b)))]
  for i,t in enumerate([self.one]+a):
   for j,u in enumerate([self.one]+b):
    if 0<i+j<=len(out):self.add(-t,-u,out[i+j-1])
  return out
 def net(self,q):
  out=[]
  for x in vs(q):
   self.add(-self.deg(x)[5])
   out=self.merge(out,self.vertex(x,q),68)
  for e in es(q):
   self.add(-self.tau(e)[4])
   out=self.merge(out,self.pay(e,q),68)
  return out[24:]
def make(both,second,pure=False):
 r=Bid();r.refine=True
 anchor(r,both);a=(0,0);b=(8,0)
 for e,d in [(a,both),(b,second)]:
  k,h=r.demand(e);r.add(k);r.add(h if d else -h)
 for j in (6,7):r.add(r.z(Q(8,0,j)))
 for j in (4,5):r.add(r.o(b,j))
 ts=[Q(1<<k,0,3)for k in (4,5)]
 total=[];needs=[];labels=[];base=2+both+second
 for q in ts:
  r.add(r.z(q))

  m=[e for e in es(q)if e[1]==3]
  users=[v for e in m for v in r.rival(e)]
  p=r.net(q)
  for k,c in enumerate(r.thresholds(users,4)+[-r.one]):
   r.add(c,-p[5*(base+k)])
  total=r.merge(total,p,64);needs+=users
  labels.append((q,p,users))
 for k,c in enumerate(r.thresholds(needs,8)+[-r.one]):
  r.add(c,-total[(base+k)*5])
 if pure:
  lo=[v for q in ts for x in vs(q)for v in [r.deg(x)[3],r.deg(x)[4],r.deg(x)[4]]]
  r.add(-r.thresholds(lo,pure)[-1])
 return r,labels
def run(key,limit,exe,pure=False):
 both,second=map(int,key)
 t=time.monotonic();r,labels=make(both,second,pure)
 name='recip'+str(pure)+'-'+key
 f=Path(name+'.drat.gz')
 print(name,r.n,len(r.cls),flush=True)
 if limit:
  with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=bool(exe))as s:
   s.conf_budget(limit);ok=s.solve_limited()
   print(name,ok,s.accum_stats(),time.monotonic()-t,flush=True)
   if ok:
    M=set(s.get_model())
    for q,p,c in labels:
     print(q,sum(a in M for a in p),2+both+second+sum(a in M for a in c),[8-sum(a in M for a in r.deg(x))for x in vs(q)])
    Path(name+'.hex').write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
   if ok is not False:return
   if exe:f.write_bytes(gzip.compress(('\n'.join(s.get_proof())+'\n').encode(),mtime=0))
 if exe:
  with tempfile.TemporaryDirectory()as tmp:
   a=Path(tmp)/'f.cnf';b=Path(tmp)/'proof.drat'
   a.write_text('p cnf %d %d\n'%(r.n,len(r.cls))+''.join(' '.join(map(str,c))+' 0\n'for c in r.cls))
   b.write_bytes(gzip.decompress(f.read_bytes()))
   rep=subprocess.run([exe,str(a),str(b)],capture_output=True)
   assert rep.returncode==0 and b's VERIFIED' in rep.stdout
   print(name,'DRAT verified',f.stat().st_size,flush=True)
if __name__=='__main__':
 for key in sys.argv[4:] or ['00','10','11']:run(key,int(sys.argv[2]),sys.argv[1]if sys.argv[1]!='-' else None,int(sys.argv[3]))
