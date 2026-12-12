"""Supplement Z35 by including all other empty faces incident with its known low point 9."""
from supplement import extra as split
from angle_flow import Corners
from local import Q,vs,combinations
import share_check as sc
import sys

def extra(key):
    assert key=='U35'
    r=split('Z35')
    # The selected contacts are the only ones in Z35.
    used={Q(8,0,6),Q(16,0,6),Q(32,0,7)}
    seq=[Corners.rawface(r,q) for q in sorted(used)]
    for x in sorted({x for q in used for x in vs(q)}):
        seq.append(r.balance(x))
    for i,j in combinations([0,4,5,6,7],2):
        q=Q(9,i,j)
        if q not in used:
            seq.append([r.AND([r.z(q),v]) for v in Corners.rawface(r,q)])
    t=r.combine(seq,37)
    r.add(-t[36])
    r.add(-r.thresholds([r.low(x)for x in range(256)],4)[3],-t[24])
    return r

if __name__=='__main__':
    sc.formula=extra
    sc.check(sys.argv[3],sys.argv[1],int(sys.argv[2])!=0,int(sys.argv[2]))
