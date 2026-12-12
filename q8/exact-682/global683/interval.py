"""Independent closed-interval check. No external solver, no SAT assumptions."""
import json
import subprocess
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys
from caps import check
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'caps'))
def witness():
    es=set()
    for line in (root.parent/'v2_diagnosis/control682.edges').read_text().splitlines():
        x,y=map(int,line.split())
        assert 0<=x<y<256 and (x^y).bit_count()==1 and (x,y) not in es
        es.add((x,y))
    cnt=Counter()
    for a,b in combinations([1<<i for i in range(8)],2):
        for x in range(256):
            if not x&(a|b):
                cnt[sum(t in es for t in ((x,x+a),(x,x+b),(x+a,x+a+b),(x+b,x+a+b)))]+=1
    assert len(es)==682 and cnt=={1:301,3:1491}
    print('Q8 lower',len(es),'squares',sum(cnt.values()),dict(cnt),flush=True)

def face_bound(exe):
    tab=json.loads((root.parent/'coevolution/face_link_prices.json').read_text())
    assert tab['scale']==24
    vals=[]
    for r in range(4,9):
        row=tab['static'][str(r)]
        assert len(row)==r*(r-1)//2 and all(type(x)==int and 0<=x<=24 for x in row)
        vals.extend(row)
    subprocess.run([exe],check=True,text=True,input=' '.join(map(str,vals))+'\n')

def interval(chain,scan):
    if not __debug__: raise RuntimeError('assertions disabled')
    witness()
    face_bound(chain)
    upper=check.check('folded',scan)
    assert check.P['obs']==[0,0,0,check.S] and check.P.get('idle',0)==check.P.get('penalty',0)==0
    slope=check.P['base'][1]
    assert slope==5938137702
    assert upper-slope==1857917688
    for m in range(684,1025):
        assert upper-(m-683)*slope < check.S*2*(3*m-2048)
    print('684 edges: M >= 8 and 10^9 M <=',upper-slope)
    print('Verified bounds: 682 <= ex(Q8,C4) <= 683. The 683 case remains open.')

if __name__=='__main__':interval(*sys.argv[1:])
