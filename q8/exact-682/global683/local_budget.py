from nested_pay import *
def more(key):
 items=key.split('_')
 r=split(items[0])
 # actual m=683, inclusion maximal, U<=2 and sum of D<=8
 occ=[]
 for x in range(256):
  for i in range(8):
   if x>>i&1:continue
   a=(x,i)
   r.add(r.edge(a),*(r.AND([r.edge(f)for f in es(q)if f!=a])for q in adj(a)))
   occ.extend(r.AND([b,-r.t(a)[0]])for b in r.b(a))
 r.add(-r.thresholds(occ,3)[2])
 if len(items)>1 and 'd' in items[1]:
  qs=sorted({u for v in [(0,0,k)for k in (1,2)]+[s for _,s,h in r.qset] for f in es(v) for u in adj(f)})
  raw=[];M=set()
  for u in qs:
   M.update(es(u))
   d=r.thresholds(r.p(u,13)+[r.m(f)for f in es(u)],13)[4:]
   raw.extend(r.AND([r.z(u),t])for t in d)
  r.add(-r.thresholds(raw,9)[-1])
  r.add(-r.thresholds([r.m(f)for f in sorted(M)],8)[7])
 return r
if __name__=='__main__':
 bench.__globals__['split']=more
 bench(sys.argv[1],int(sys.argv[2]))
