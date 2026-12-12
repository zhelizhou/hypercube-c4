from quota import *
from four_links import masks

def canonical(waste,level=5,focus=-1):
 r=build(waste,level)
 ok={n for n,e,t,v in masks()}
 for n in range(64):
  if n not in ok or focus>=0 and n!=focus:
   r.add(*(r.z(q)*(-1 if n>>i&1 else 1)for i,q in enumerate(r.qset)))
 return r
if __name__=='__main__':
 run.__globals__['build']=canonical
 run(*map(int,sys.argv[1:]))
