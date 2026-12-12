"""Refine one unresolved T orientation after the other T configurations."""
from hard_star import hard
from local import E,Q
import sys
import share_check as sc

def extra(key):
    assert key in ('Z34','Z35')
    r=hard('19T167ag')
    for x in (8,16,32,33):
        r.add(-r.low(x))
    for x,k in ((8,7),(16,7),(32,6)):
        r.add(-r.z(Q(x,0,k)))
    step=1 if key=='Z34' else 2
    for h in (3,4,5):
        r.add(-r.edge(E(1<<h,3+(h-3+step)%3)))
    if step==2:
        r.add(-r.low(17))
    return r

if __name__=='__main__':
    sc.formula=extra
    sc.check(sys.argv[3],sys.argv[1],int(sys.argv[2])!=0,int(sys.argv[2]))
