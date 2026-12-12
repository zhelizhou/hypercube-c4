"""Use the global limit on the total D and the six direct endpoint balances."""
from sector import *
def add_cap(r,s,only4=False):
 a=[r.low(x)for x in range(256)];heavy=r.one if only4 else r.thresholds(a,4)[3]
 seq=[]
 for e,q,h in r.qset:
  z=r.z(q)
  seq.append([r.AND([z,v])for v in r.rawface(q)])
  for f in es(q):
   r.add(-heavy,-z,-r.m(f),r.strong(f))
 for h in (3,4,5):
  for j in (0,1):
   x=flip(j,h)
   seq.append(r.balance(x,249-(1<<h)))
 t=r.combine(seq,37)
 r.add(-t[36-6*s])
 r.add(-heavy,-t[24-6*s])
def make(key):
 r=build_sector(key)
 add_cap(r,int(key[0]))
 return r
if __name__=='__main__':
 probe.__globals__['build_sector']=make
 # 'make' keeps build_sector from the sector module as originally imported
 probe(sys.argv[1],int(sys.argv[2]))
