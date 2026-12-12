"""Remaining double clients by the shape of the three partner locations."""
from reserve import *
class Mixed(Fifth):
 @cache
 def rawface(self,q):
  if q[2]<=5:return Dry.rawface(self,q)
  return super().rawface(q)
def family(key):
 r=Mixed()
 for x in range(256):
  d=r.degmiss(x);r.add(d[1]);r.add(-d[4])
 deg=r.thresholds([r.low(x)for x in range(256)],6)
 r.add(-deg[5])
 r.activate(0)
 active=[];R=[]
 for e,q,h in r.qset:
  if q[2]<=5:
   R.append(r.z(q))
   for x in vs(q):r.add(-r.z(q),-r.low(x))
  else:
   active.append(r.AND([r.z(q),r.OR(r.low(x)for x in vs(q))]))
 r.add(*active)
 if key[0]in 'CR':
  axis(r,key)
  if key[0]=='C':
   for x in (8,9,16,17,32,33):r.add(-r.low(x))
 else:
  assert key[0]=='T'
  for f in R:r.add(-f)
  r.add(r.low(8+int(key[1])))
  r.add(r.z(Q(8,0,6)))
  if key[2] in '67':
   r.add(r.z(Q(16,0,int(key[2]))));r.add(r.z(Q(32,0,int(key[3]))))
 if key.endswith('n'):
  for x in (8,9,16,17,32,33):r.add(-r.low(x))
 if key.endswith('l'):r.add(*(r.low(x)for x in (8,9,16,17,32,33)))
 r.award5(0,37)
 add_cap(r,0)
 if not key.endswith('x'):insist(r,3)
 return r
if __name__=='__main__':
 probe.__globals__['build_sector']=family
 probe(sys.argv[1],int(sys.argv[2]))
