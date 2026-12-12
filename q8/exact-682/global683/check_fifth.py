"""Small independent checks of the numerical rules in FIFTH.md."""
from itertools import product,combinations
from fractions import Fraction
from math import floor

def receipt(w,is_r,d,t,r):
 z=Fraction(w*d,t)
 if is_r:
  return floor(max(z,min(Fraction(w*37,6),Fraction(w*d,r))))
 return floor(min(z,max(0,Fraction(w*(6*d-37*r),6*(t-r)))))
def check():
 # All rival configurations for each root, and all realizable larger counts.
 sets=set()
 for j in range(4):
  for a in product(((1,0),(1,1),(6,0),(6,1)),repeat=j):
   sets.add((j,sum(w==6 for w,r in a),sum(r for w,r in a),sum(r for w,r in a if w==6)))
 assert len(sets)==35
 nm=0
 for w,r in product((1,6),range(2)):
  for d in range(149):
   table={}
   for key in sets:
    j,b,h,g=key
    t=w+j+5*b;s=w*r+h+5*g
    z=receipt(w,r,d,t,s)
    val=w*d//t
    if r:val=max(val,min(w*37//6,w*d//s))
    elif s:val=min(val,max(0,w*(d*6-s*37)//(6*(t-s))))
    assert z==val
    table[key]=z
   for a in table:
    for b in table:
     if all(x<=y for x,y in zip(a,b)):
      assert table[a]>=table[b];nm+=1
 n=0
 for j in range(1,5):
  for a in product(((1,0),(1,1),(6,0),(6,1)),repeat=j):
   t=sum(w for w,r in a);s=sum(w*r for w,r in a)
   for d in range(149):
    assert sum(receipt(w,r,d,t,s)for w,r in a)<=d;n+=1
 for val in range(25):
  assert sum((2*i-1)//5<val for i in range(1,61))==val*5//2
 for m in (4,5):
  for a,b,z in product(range(8),repeat=3):
   if m<=a+b+z<=7 and b+2*z<=2*m-6:
    assert a>=6-m and (a*(31 if m==4 else 37)+b*(30 if m==4 else 36)+z*36)>30*(2*m-4)
 print('competitor counts',len(sets),'order checks',nm,'face budgets',n)
 # Label the four retained axes at the point 0..3, take three distinct translates 0..2.
 survivors=[]
 for a in product(*(list(combinations(set(range(4))-{i},2))for i in range(3))):
  if all((i in a[j])!=(j in a[i])for i,j in combinations(range(3),2)):survivors.append(a)
 assert len(survivors)==2 and all(all(3 in p for p in a)for a in survivors)
 print('three direct translates',len(survivors),'oriented triangles, fourth axis in every P')
if __name__=='__main__':check()
