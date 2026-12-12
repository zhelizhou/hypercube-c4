from itertools import product,combinations_with_replacement,combinations
from collections import Counter
import json
from pathlib import Path
P={int(k):dict(zip(combinations_with_replacement(range(1,int(k)),2),v)) for k,v in json.loads((Path(__file__).resolve().parent.parent/'coevolution/face_link_prices.json').read_text())['static'].items()}
def shape():
 group=[[(i+k)%4 for i in range(4)] for k in range(4)]+[[(k-i)%4 for i in range(4)] for k in range(4)]
 def canon(a):
  return min(tuple(sorted(sum((1<<j) for j,i in enumerate(g) if v>>i&1) for v in a)) for g in group)
 S=set()
 for m in combinations_with_replacement(range(16),6):
  if canon(m)!=m:continue
  a=tuple(sum(v>>i&1 for v in m) for i in range(4))
  if max(a)<2:continue
  w=tuple(sum(v>>i&1 and v>>((i+1)%4)&1 for v in m)+1 for i in range(4))
  S.add((a,w,m.count(0)))
 return sorted(S)
def price(r,p,q,sp,sq,bp,bq):
 if r<4:return 0
 if p>q:p,q,sp,sq,bp,bq=q,p,sq,sp,bq,bp
 if r==4:
  H=sp==3;K=sq==3
  if (p,q)==(1,2):return (6 if bq%2 else 12) if K else 9
  if (p,q)==(2,2):
   if H and K:return 6 if (bp|bq)&1 else 0
   return 6-3*(H and not bp%2)-3*(K and not bq%2)
 return P[r][p,q]
def vcheck():
 for M in range(64):
  E=[e for i,e in enumerate(combinations(range(4),2)) if M>>i&1]
  t=[sum(i in e for e in E) for i in range(4)]
  for f in product(*[range(3 if z==2 else 1) for z in t]):
   p=sum(price(4,t[i],t[j],3 if f[i] else 4,3 if f[j] else 4,f[i]%2,f[j]%2) for i,j in E)
   if p>24:print('v',M,t,f,p);return
 print('V ok')
def calc(a,t,b):
 r=tuple(u+2 for u in a)
 p=sum(price(r[i],t[i-1],t[i],r[i-1],r[(i+1)%4],b[i-1],b[i]) for i in range(4))
 z=sum(420*b[i]//t[i] for i in range(4))
 n=sum(t[i]==2 and b[i]%2==1 and a[i]==a[(i+1)%4]==1 and t[i-1]==t[(i+1)%4]==1 for i in range(4))
 return 35*p+z-840-n*210
def trial():
 S=shape();print(len(S))
 neg=[]
 for a,w,u in S:
  for t in product(*(range(1,g+1) for g in w)):
   if sum(min(price(a[i]+2,t[i-1],t[i],a[i-1]+2,a[(i+1)%4]+2,j,k) for j,k in product(range(2),repeat=2)) for i in range(4))+u*12/max(t)>=24 and not any(t[i]==2 and a[i]==a[(i+1)%4]==1 and t[i-1]==t[(i+1)%4]==1 for i in range(4)):continue
   for b in product(*(range(7-max(a[i],a[(i+1)%4])) for i in range(4))):
    if sum(b)<u:continue
    x=calc(a,t,b)
    if x<0:neg.append((x,a,w,u,t,b))
 print(len(neg))
 for x in sorted(neg)[:30]:print(*x)
if __name__=='__main__':vcheck();trial()
