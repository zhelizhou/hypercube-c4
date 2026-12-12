"""Check the actual total on the other faces of sides at the root."""
from heavy_low import *
def extend(r,more=0):
 r.m=r.centre
 neighbors={};edges={};others={}
 for q in r.qset:
  for x in vs(q):
   if x:neighbors.setdefault(x,[]).append(r.z(q))
  for e in es(q):
   edges.setdefault(e,[]).append(r.z(q))
 for e,options in edges.items():
  for f in adj(e):
   if f in r.qset:continue
   others.setdefault(f,[]).extend(options)
 if more>=2:
  for x,source in neighbors.items():
   for i,j in combinations(range(8),2):
    q=Q(x,i,j)
    if q not in r.qset:others.setdefault(q,[]).append(r.AND([r.low(x),r.OR(source)]))
 credit=list(r.raw)
 for f,terms in sorted(others.items()):
  trigger=r.AND([r.z(f),r.OR(terms)])
  if 0 in vs(f):continue
  z=r.rawface(f)[:13]
  r.add(-trigger,-z[0],*(r.low(v)for v in vs(f)))
  credit.append([r.AND([trigger,m])for m in z])
 for x,terms in sorted(neighbors.items()):
  trigger=r.AND([r.low(x),r.OR(terms)])
  if more:
   credit.append([r.AND([trigger,m])for m in r.balance(x)[:13]])
 r.add(-r.combine(credit,13-r.waste)[-1])
 return r
def stage(k,v=0,pr=0,more=0):
 if k==2:r=make(v,pr)
 else:r=create(v,k,pr)
 bad=[]
 for a,ta in zip(r.keys,r.touch):
  bad.append(r.AND([ta,-r.floater(a)]))
  if k==3:r.add(-bad[-1])
 if k==4:
  for i,j in combinations(range(len(bad)),2):
   x,a=r.keys[i];y,b=r.keys[j]
   if a!=b or (x^y).bit_count()!=2:r.add(-bad[i],-bad[j])
 return extend(r,more)
def work(k,v=0,pr=0,more=0,lim=80000):
 t=time.monotonic();r=stage(k,v,pr,more)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('second',k,v,pr,more,ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model())
   for e,m in zip(r.keys,r.touch):
    if m in M:print('usage',e,r.floater(e) in M)
   r.show(M,r.qset)
   Path('isolated/P%d_%d%d%d.hex'%(v,k,pr,more)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':work(*map(int,sys.argv[1:]))
