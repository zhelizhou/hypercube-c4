"""Include D of the actual empty squares incident with the first low corner."""
import sys
import share_check as sc
from sharp import extra as compact
from local import E,Q,vs,es,combinations
from angle_flow import Corners
def extra(key):
    # E72eu uses both orientations and both tiers. E72a4 and E72a5 fix the tier.
    i=int(key[1:-2]);split=key[-1]
    r=compact('K'+key[1:-1])
    if split=='4':r.add(r.tier4)
    elif split=='5':r.add(-r.tier4)
    elif split=='p':r.add(r.edge(E(i,3 if i<100 else 4 if i<160 else 5)))
    elif split=='m':r.add(-r.edge(E(i,3 if i<100 else 4 if i<160 else 5)))
    else:assert split=='u'
    used={q for f,q,h in r.qset}
    corners={x for q in used for x in vs(q)}-{8,9,16,17,32,33}
    seq=[Corners.rawface(r,q)for q in sorted(used)]+[r.balance(x)for x in sorted(corners)]
    for k,h in combinations(range(8),2):
        q=Q(i,k,h)
        if q in used:continue
        z=r.z(q)
        seq.append([r.AND([z,v]) for v in Corners.rawface(r,q)])
    t=r.combine(seq,37)
    r.add(-t[36]);r.add(-r.tier4,-t[24])
    return r
if __name__=='__main__':
    sc.formula=extra
    sc.check(sys.argv[3],sys.argv[1],int(sys.argv[2])!=0,int(sys.argv[2]))
