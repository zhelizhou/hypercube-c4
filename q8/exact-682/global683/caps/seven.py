"""Seven-degree vertices: combine the central vertex and eight radial prices."""
from radial import *
def vertex(P,d,w):
 return -P['node'][d]-sum(w[i]*w[j]*v for (i,j),v in zip(pairs,P['moment']))
def best7(name):
 Y=radial(name)
 P=check.P;vmax=vertex_price();print('vmax',vmax,flush=True)
 tip={}
 for (r,h),(loss,start,u,v)in Y.items():
  if u!=7 or r:continue
  key=(h.count(1),h.count(3),h.count(5),h.count(7),int(v==7))
  if key not in tip or tip[key]>loss:tip[key]=loss
 sides={}
 for (r,h),(loss,start,u,v)in Y.items():
  if u!=7 or not r:continue
  j=next(k for k in h if not k&1)
  key=(h.count(3),h.count(5),j//2,int(v==7))
  if key not in sides or sides[key]>loss:sides[key]=loss
 print(len(tip),len(sides),flush=True)
 ans=[None]*2
 for (a,b,c,d,s),other in tip.items():
  w=[0]*9
  for i,n in zip([1,3,5,7],[a,b,c,d]):w[color(2*i)]=n
  # at the 7 other rays, flag at the missing direction has bit1 and 2 exchanged
  stats={(0,0,s):0}
  for j,count in enumerate((a,c,b,d)):
   for i in range(count):
    new={}
    for (m,n,g),charge in stats.items():
     for (p,q,l,t),y in sides.items():
      if j!=l or g+t>1 or m+p>21 or n+q>21:continue
      k=m+p,n+q,g+t;new[k]=min(new.get(k,10**14),charge+y)
    stats=new
  for (m,n,g),charge in stats.items():
   if m!=n:continue
   w[color(3)]=21-m;w[color(7)]=m
   z=vertex(P,7,w)
   assert z<=vmax
   price7=other+charge+8*(vmax-z)
   row=(price7,tuple(w),other,charge,vmax-z)
   if ans[g] is None or ans[g]>row:ans[g]=row
 print(name,ans,flush=True)
 return ans
if __name__=='__main__':
 for name in sys.argv[1:]or ['idleBound']:best7(name)
