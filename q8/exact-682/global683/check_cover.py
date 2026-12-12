"""Incidence coverage for the two possible root types. For the pure cycles, see check_axes."""
from itertools import combinations, permutations,product
from collections import Counter
R=(3,4,5)
D=(6,7)
def choices(i):
 return [set(t)for m in range(1,4) for t in combinations(sorted((set(R+D))-{i}),m)]
def transport():
 for p in permutations(R):
  for swap in (0,1):
   yield dict(zip(R+D,p+D[::1-2*swap])),swap
def check():
 mark=Counter();gt=Counter()
 for h in R:
  for k in R+D:
   if k==h:continue
   for v in range(4):
    keys=set()
    for pi,w in transport():
     if pi[h]!=3 or pi[k]not in (4,6):continue
     pos=v^w
     if pi[k]==4 and pos not in (0,3):continue
     keys.add((pi[k],pos))
    assert len(keys)==1
    mark.update(keys)
 for z in product(*(choices(h)for h in R)):
  entries={(h,k)for h,a in zip(R,z)for k in a}
  r=sum(k in R for h,k in entries)
  if not r:continue
  keys=set()
  for pi,_ in transport():
   q={(pi[h],pi[k])for h,k in entries}
   if (3,4)not in q:continue
   if r>=2:keys.add('R2')
   elif (4,6)in q:
    for k in D:
     if (5,k)in q:keys.add('R'+str(k))
  assert keys
  gt['some R']+=1
 for z in product(((6,),(7,),D),repeat=3):
  entries={(h,k)for h,a in zip(R,z)for k in a}
  for h,x in product(R,(0,1)):
   keys=set()
   for pi,w in transport():
    q={(pi[i],pi[k])for i,k in entries}
    if pi[h]!=3 or (3,6)not in q:continue
    for a,b in ((6,6),(6,7),(7,7)):
     if (4,a)in q and (5,b)in q:keys.add('T'+str(x^w)+str(a)+str(b))
   assert keys
   gt['direct low, no R']+=1
 assert sum(mark.values())==48 and gt['some R']==14**3-27 and gt['direct low, no R']==162
 print('marked corners',sum(mark.values()),mark)
 print('partner choices',gt)
if __name__=='__main__':check()
