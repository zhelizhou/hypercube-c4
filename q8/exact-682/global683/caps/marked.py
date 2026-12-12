"""Exact quadratic prices for six binary choices, with opposite-side counts."""
from functools import cache
from itertools import combinations_with_replacement,product
from collections import Counter
from fibres import page_code

def reverse(low):
 return (low&6)+((low&1)<<3)+(low>>3)
def mask(k):
 if k>=7:return k-7
 return {0:170,1:204,4:240}.get(k,0)
def tag(k,j,w):
 if k<5:return (w>>k)&1
 if k==5:return int(w==15)
 if k==6:return (j.bit_count()+w.bit_count())&1
 return mask(k)>>((w&3)+((w>>2)&4))&1
def unpack(data):
 out={}
 for low,k,p,t in data:
  assert 0<=low<16 and 0<=k<=262 and len(p)==136 and len(t)==7
  assert mask(k) or not any(t)
  L=[[0]*16 for _ in range(16)]
  for (a,b),v in zip(combinations_with_replacement(range(16),2),p):L[a][b]=L[b][a]=v
  out.setdefault(low,[]).append((k,tuple(map(tuple,L)),tuple(t)))
 return out
@cache
def worst(P,T,h):
 kinds=tuple(Counter(h).items())
 best=None
 for a in product(*(range(m+1)for _,m in kinds)):
  vals=[j+8*int(u<s)for (j,m),s in zip(kinds,a)for u in range(m)]
  b=T[sum(a)]+2*sum(P[v][u]for i,v in enumerate(vals)for u in vals[:i])
  if best is None or b>best:best=b
 return best
def oriented(C,r,H):
 total=0
 for i,m in Counter(H).items():
  low=r+2*i
  h=list(H);h.remove(i);h=tuple(sorted(h))
  for k,P,T in C.get(low,()):total+=m*worst(P,T,h)
  for k,P,T in C.get(reverse(low),()):
   total-=m*T[sum((mask(k)>>u)&1 for u in h)]
 return total
def edge(C,r,H):
 return oriented(C,r,H)+oriented(C,r,tuple((i&4)|((i&1)<<1)|((i&2)>>1) for i in H))
def prepare(C,r):
 out=[]
 for x in range(240):
  a=[]
  for code,w,j in page_code(r,x):
   for k,P,T in C.get(code&15,()):
    u=j+8*tag(k,j,w)
    a.append((u,P[u]))
  out.append(a)
 return out
def pair(x,y):
 return 2*sum(p[j] for (_,p),(j,_)in zip(x,y))
