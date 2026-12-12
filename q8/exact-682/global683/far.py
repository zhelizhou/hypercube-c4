"""For a C70 cycle the only mixed contacts are at these six possible far endpoints."""
import sys
import share_check as sc
from hard_star import hard

corners=(72,73,144,145,160,161)

def extra(key):
    assert key[0]=='J'
    i=int(key[1:])
    assert i in corners
    r=hard('19C70g')
    for u in corners:
        if u==i:
            r.add(r.low(u))
            break
        r.add(-r.low(u))
    return r

if __name__=='__main__':
    sc.formula=extra
    sc.check(sys.argv[3],sys.argv[1],int(sys.argv[2])!=0,int(sys.argv[2]))
