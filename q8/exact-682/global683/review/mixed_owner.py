"""Integer prices for a marked face and the corresponding exact-budget rows."""
from itertools import combinations_with_replacement, product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from chain import price


def run():
    checked=marked=0
    lower=10**9
    small=[]
    tight=[]
    for a,b in combinations_with_replacement(range(2,9),2):
        r=(3,3,a,b)
        for t1,t2,t3 in product(range(1,min(3,a)),range(1,min(a,b)),range(1,min(3,b))):
            t=(2,t1,t2,t3)
            f=max(0,11-sum(r)+sum(t)-min(t))
            for z in product(*(range(9-max(r[i],r[(i+1)%4])) for i in (1,2,3))):
                w=(3,*z)
                if sum(w)<f:continue
                other=sum(t[i]==2 and w[i]==3 and r[i]==r[(i+1)%4]==3 for i in (1,2,3))
                amount=sum(price(r[i],t[i-1],t[i],r[i-1],r[(i+1)%4],w[i-1],w[i])
                           for i in (2,3))
                d=35*amount+sum(420*w[i]//t[i] for i in (1,2,3))+210*other
                if b>=4:
                    checked+=1
                    assert d>=210
                    if d<420:small.append((r,t,w,f,d))
                    if sum(w)>f:
                        marked+=1
                        lower=min(lower,d)
                        assert d>=420
                if t1==t3==1 and d==420*(1+other) and sum(w)>f:
                    tight.append((r,t,w,f,d))
    print('mixed assignments',checked,'sum b>f',marked,'minimum d in 1/210',lower)
    for row in small:print('mixed d<2',*row)
    for row in tight:print('bad face tight',*row)
    assert len(tight)==7


if __name__=='__main__':
    run()
