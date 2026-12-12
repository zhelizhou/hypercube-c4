"""Prices on ordered pairs of transverse flags together with the rest of their three-cube."""
from functools import cache
from itertools import permutations
from collections import Counter
edges=((0,1),(0,2),(1,3),(2,3))
@cache
def worst(table,h):
 return max(sum(row[k]for k in h)for row in table)
def edge(L,r,h):
 z=0
 for g in [h,tuple((v&4)|((v&1)<<1)|((v&2)>>1) for v in h)]:
  ct=Counter(g)
  for i,a in ct.items():
   for j,b in ct.items():
    n=a*(b-(i==j))
    w=L.get(r+2*i+16*j)
    if n and w:
     k=list(g);k.remove(i);k.remove(j)
     z+=n*worst(w,tuple(sorted(k)))
 return z
def page_code(r,x):
 out=[]
 for i,(a,b)in enumerate(edges):
  for u,v in [(a,b),(b,a)]:
   j=3^u^v
   g=edges.index(tuple(sorted((u,u^j))))
   h=edges.index(tuple(sorted((v,v^j))))
   root=(r>>i&1)+2*(r>>g&1)+4*(r>>h&1)+8*(r>>(3-i)&1)
   sec=(x>>u&1)+2*(x>>v&1)+4*(x>>(4+i)&1)
   w=(x>>(u^j)&1)+2*(x>>(v^j)&1)+4*(x>>(4+g)&1)+8*(x>>(4+h)&1)+16*(x>>(7-i)&1)
   out.append((root+16*sec,w,sec))
 return out
def tables(rows):
 L={}
 for key,values in rows:
  assert 0<=key<128 and key not in L
  assert len(values)==32 and all(len(v)==8 for v in values)
  L[key]=tuple(map(tuple,values))
 return L
def prepare(L,r):
 zero=(0,)*8
 return [[(L[k][w]if k in L else zero,j)for k,w,j in page_code(r,x)]for x in range(240)]
def pair(a,b):
 return sum(u[j]+v[i]for (u,i),(v,j)in zip(a,b))
