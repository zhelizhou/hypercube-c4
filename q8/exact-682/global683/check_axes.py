"""Independent coverage check for all pure signatures on the three partners."""
from itertools import combinations,product,permutations
from collections import Counter
R=(3,4,5);O=(6,7);I=R+O
def low(Q):
 return [set(t)for k in (1,2)for t in combinations(sorted(Q),k)]
A={h:low(set(I)-{h})for h in R}
def side(a):
 return all(h in a[k]or k in a[h]for h,k in combinations(R,2))
T=[dict(zip(R,a))for a in product(*(A[h]for h in R)) if side(dict(zip(R,a)))]
print('single side',len(T))
C=Counter();T1=Counter()
for U,V in product(T,repeat=2):
 for Zs in product(*(low(U[h]&V[h])for h in R)):
  Z=dict(zip(R,Zs))
  if not all((h in Z[k])==(k in Z[h])for h,k in combinations(R,2)if h in U[k]&V[k]and k in U[h]&V[h]):continue
  entries={(h,k)for h in R for k in Z[h]}
  RR=sum(1 for h,k in entries if k in R)
  hit=False;positions=set()
  for perm in permutations(R):
   for sw in range(2):
    a={**dict(zip(R,perm)),6:6+sw,7:7-sw}
    Q={(a[h],a[k])for h,k in entries}
    for h,k in entries:
     if a[h]==3 and a[k] in [4,6]:positions.add((h,k))
    if RR:
     if (3,4)not in Q:continue
     if RR>=2:hit='R2'
     elif (4,6) in Q:
      if (5,6) in Q:hit='R6'
      if (5,7) in Q:hit='R7'
    else:
     assert len(entries)==3
     A1=[U,V][sw];A2=[V,U][sw]
     def outside(L):return {(a[h],a[k]) for h in R for k in L[h] if k in R}
     cycle={(3,4),(4,5),(5,3)}
     if (3,6)not in Q or outside(A1)!=cycle:continue
     assert outside(A2)in [cycle,{(b,a)for a,b in cycle}]
     for k in (6,7):
      if (4,k)in Q and (5,k)in Q:hit='C'+str(k)+str(int(outside(A2)==cycle))
  assert hit and positions==entries,(U,V,Z)
  C[hit]+=1
  T1[RR]+=len(entries)
print('paired',sum(C.values()),C,'singled marks',sum(T1.values()),T1)
assert len(T)==217 and sum(C.values())==40342 and sum(T1.values())==136278
