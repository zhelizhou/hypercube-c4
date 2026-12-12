from chain import *
from itertools import permutations
from functools import lru_cache
def cases(path=False):
 # order r,t,b by xy x+y y
 for rr in combinations_with_replacement(range(2,6),4):
  for r in sorted(set(permutations(rr))):
   if any(r>r[i:]+r[:i] for i in (1,2,3)):continue
   for t in product(*(range(1,min(r[i],r[i-1])) for i in range(4))):
    w=11-sum(r)+sum(t)-min(t)
    ps=[[price(r[i],t[i],t[(i+1)%4],r[i-1],r[(i+1)%4],m//2,m%2) for m in range(4)] for i in range(4)]
    if 35*sum(map(min,ps))+max(0,w)*420//max(t)>840:continue
    for b in product(*(range(9-max(r[i],r[i-1])) for i in range(4))):
     if sum(b)<w or sum(420*z//k for z,k in zip(b,t))>840:continue
     if sum(420*z//k for z,k in zip(b,t))+35*sum(row[2*(b[i]%2)+b[(i+1)%4]%2] for i,row in enumerate(ps))!=840:continue
     if any(t[i]==2 and b[i]==3 and r[i]==r[i-1]==3 for i in range(4)):continue
     yield tuple((r[i],t[i],b[i]) for i in range(4))
def objects(x):
 for row in (x,tuple((x[-i][0],*x[(1-i)%4][1:]) for i in range(4))):
  for j in range(4):yield row[j:]+row[:j]
def link(r):
 for n in range(1,1<<(r*(r-1)//2)):
  S=[e for i,e in enumerate(combinations(range(r),2)) if n>>i&1]
  t=[sum(i in e for e in S) for i in range(r)]
  if t!=sorted(t):continue
  if r==5 and sum(P[5][tuple(sorted((t[i],t[j])))] for i,j in S)!=72:continue
  yield S,t
def vcheck2(source=cases):
 faces=set(y for x in source() for y in objects(x))
 vkeys=set(corner(y) for y in faces)
 print('before',len(faces),Counter(max(v[0] for v in x)for x in faces))
 while True:
  valid=set()
  for r in [4,5]:
   # key: r0, (r1,t,b), (r2,t,b)
   poss={(x[3][0],*x[0][1:]) for x in faces if x[0][0]==r}
   for S,t in link(r):
    for hs in product(*[[(s,b) for s,k,b in poss if z==k] if z else [(0,0)] for z in t]):
     if sum(price(r,t[i],t[j],hs[i][0],hs[j][0],hs[i][1],hs[j][1]) for i,j in S)!=12*(r-2)*(r-3):continue
     ky=[(r,(hs[i][0],t[i],hs[i][1]),(hs[j][0],t[j],hs[j][1])) for i,j in S]
     if all(k in vkeys for k in ky):valid.update(ky);valid.update((z,b,a) for z,a,b in ky)
  drop=set()
  for x in faces:
   if x[0][0]>=4 and corner(x) not in valid:drop.update(objects(x))
  if not drop:break
  faces.difference_update(drop)
  vkeys.clear();vkeys.update(corner(x) for x in faces)
  print('left',len(faces),Counter(max(v[0] for v in x)for x in faces))
 print('final',len(faces))
 return sorted(faces)
def corner(x):return (x[0][0],(x[3][0],*x[0][1:]),x[1])
if __name__=='__main__':
 vkeys=set(corner(y) for x in cases() for y in objects(x))
 faces=vcheck2()
 print(Counter((x[0][0],x[3][0],x[0][1],x[0][2])for x in faces if x[0][2]))
 json.dump(faces,open('/tmp/eq.json','w'))
