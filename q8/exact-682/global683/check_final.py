"""Check correspondence of the last replay list to all normalized cases in FIFTH.md."""
from collections import Counter
from pathlib import Path
from itertools import product, permutations
from check_cover import transport, R, D

FAR='E72eu E73eu E144eu E145eu E160eu E161eu'.split()
def replay():
    root = Path(__file__).resolve().parent
    result = []
    for fn in ['prelim_final.sh', 'mid_final.sh', 'late_final.sh', 'term_final.sh','direct_final.sh', 'far_final.sh']:
        for line in (root / fn).read_text().splitlines():
            if line.startswith(('python3 -BS share_check.py','python3 -BS supplement.py','python3 -BS far.py','python3 -BS sharp.py','python3 -BS edge_far.py','python3 -BS near_corner.py')):
                fields=line.split()
                assert fields[3:5]==['"$1"','0'] and len(fields)>5
                if fields[2]!='share_check.py': assert len(fields)==6
                for k in fields[5:]:
                    assert fields[2]=={'U':'near_corner.py','Z':'supplement.py','J':'far.py','K':'sharp.py','E':'edge_far.py'}.get(k[0],'share_check.py')
                result.extend(fields[5:])
    assert len(set(result)) == len(result)
    return set(result)

def expected():
    # For the pure or far-mixed cycles the first shore has already been normalized.
    for k in ['60','61','70','71']:
        yield 'D15C'+k
        for i,key in enumerate(['D05C','YC']):
            if k != '70':
                yield key+k
            elif i==0:
                for side in 'ab':
                    yield 'X09C70'+side+'g'
            else:
                yield from FAR
    yield 'D15R0'
    for mark in '03': # Use only the two orbits for an R contact.
        yield 'D15M4'+mark
        yield 'D05M4'+mark
    for pos in '0123':
        yield 'N13M6'+pos
    for r in '267':
        yield 'D05R'+r
        yield 'YR'+r
    for shore, k in product('01',('66','77')):
        yield 'YT'+shore+k
    for s in ['0a','0b']:
        yield 'X19T'+s[0]+'67'+s[1]+'g'

    yield 'Z34'
    yield 'U35'

def refine():
    # Check every set of low direct endpoints and selected or additional contacts of T167a.
    # The two P faces agree, so interchanging the ordinary axes interchanges the shores.
    hits=Counter()
    for n in range(64):
        low={(h,x) for h in R for x in range(2) if n>>(2*h-6+x)&1}
        if (3,1) not in low or len(low)>5:continue
        for a,b,c in product(((6,),D),((6,),D),((7,),D)):
            q0={(h,k) for h,A in zip(R,(a,b,c)) for k in A}
            old=set()
            for pi,sw in transport():
                q={(pi[h],pi[k]) for h,k in q0}
                if (3,6) not in q:continue
                for h,x in low:
                    if pi[h]!=3:continue
                    for i,j in [(6,6),(6,7),(7,7)]:
                        if (4,i) not in q or (5,j) not in q:continue
                        shore=str(x^sw)
                        if i==j:old.add('YT'+shore+str(i)+str(j))
                        elif shore=='0':old.add('X19T067ag')
            if old:
                assert old<=set(expected())
                hits['previous']+=1
                continue
            assert (a,b,c)==((6,),(6,),(7,)) and low<={(3,1),(4,1)}
            # First shore has to lose one of the remaining R axes at each endpoint.
            for to in product(*[sorted(set(R)-{h}) for h in R]):
                arrows=set(zip(R,to))
                if not all((h,k) in arrows or (k,h) in arrows for h in R for k in R if h<k):continue
                assert len(set(to))==3
                if (3,5) in arrows and (4,1) in low:
                    f={3:4,4:3,5:5}
                    arrows={(f[h],f[k]) for h,k in arrows}
                if (3,4) in arrows:hits['Z34']+=1
                else:
                    assert (3,5) in arrows and (4,1) not in low
                    hits['U35']+=1
    assert hits=={'previous':246,'Z34':3,'U35':1},hits
    return hits

def direct():
    # Each deficit's two far corners have distinct missing axes in D.
    # p lists those axes in shore order on the two own faces.
    used=Counter()
    for p in product(list(permutations(D)),repeat=2):
        for sel in product(((6,),(7,),D),repeat=3):
            entries={(h,k) for h,a in zip(R,sel) for k in a}
            for h,x in product(R,(0,1)):
                possible=set()
                for (pi,_),sw in product(transport(),range(2)):
                    if pi[h]!=3 or not any(pi[k]==6 for j,k in entries if h==j):continue
                    q={(pi[j],pi[k]) for j,k in entries}
                    for t in (0,1):
                        normalized=tuple(tuple(pi[p[f^t][u^sw]] for u in range(2)) for f in range(2))
                        if normalized[0]!=D:continue
                        typ='a' if normalized[1]==D else 'b'
                        shore=str(x^sw)
                        for i,j in [(6,6),(6,7),(7,7)]:
                            if (4,i) not in q or (5,j) not in q:continue
                            if i==j:possible.add('YT'+shore+str(i)+str(j))
                            else:possible.add('X19T'+shore+'67'+typ+'g')
                ok=possible & (set(expected())|{'X19T167ag'})
                assert ok,(p,sel,h,x,possible)
                used[min(ok)]+=1
    assert sum(used.values())==648
    return used


def far_cover(keys):
    keys=set(keys)
    # The final six E cases keep both orientations and both values of the radial edge.
    assert set(FAR)=={'E'+str((1<<h)+(1<<k)+u)+'eu' for h,k in [(3,6),(4,7),(5,7)] for u in (0,1)}
    # Normalize the two own faces, the three contacts, and both shore cycles jointly.
    direct={(3,4),(4,5),(5,3)}
    back={(k,h) for h,k in direct}
    endpoints=tuple((h,u) for h in R for u in range(2))
    freq=Counter()
    for p in product(list(permutations(D)),repeat=2):
        for special,k0,sense in product(R,D,range(2)):
            axes={h:k0 if h==special else 13-k0 for h in R}
            for mask in range(1,63):
                low=[v for i,v in enumerate(endpoints) if mask>>i&1]
                found=set()
                for (pi,_),sw in product(transport(),range(2)):
                    if pi[special]!=3 or pi[k0]!=6:continue
                    if {(pi[i],pi[j]) for i,j in [direct,back][sense^sw]}!=direct:continue
                    for t in (0,1):
                        pair=tuple(tuple(pi[p[f^t][u^sw]]for u in range(2))for f in range(2))
                        if pair[0]!=D:continue
                        first=min((1<<pi[h])+(1<<pi[axes[h]])+(u^sw) for h,u in low)
                        place=str(first)
                        found.add('E'+place+'eu')
                ok=found&keys
                assert ok,(p,special,k0,sense,mask,found)
                freq[min(ok)]+=1
    assert sum(freq.values())==2976
    return freq

if __name__=='__main__':
    req=set(expected())
    got=replay()
    assert len(got)==41 and got==req,(got-req,req-got)
    print('normalized replay cases',len(got),'direct marked choices',sum(direct().values()),'T167a split',refine())
    freq=far_cover(got)
    assert set(freq)==set(FAR)
    print('far C70 choices',sum(freq.values()),freq)
