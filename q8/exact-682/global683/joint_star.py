"""The mixed ordinary contact after removal of all mixed R contacts."""
from reserve import *
def joint(key):
 r=make(key)
 for t,q,h in r.qset:
  if q[2] <= 5:
   for x in vs(q):r.add(-r.z(q),-r.low(x))
 return r
if __name__=='__main__':
 probe.__globals__['build_sector']=joint
 probe(sys.argv[1],int(sys.argv[2]))
