"""Two-layer prices at 3- and 7-valent roots under M-U = 6."""
from radial import *
import seven
def pack(a):
 return sum(n<<(5*i) for i,n in enumerate(a))
def three(Y):
 P=check.P
 L=8*(CERTS['idleBound'][2]-6*S)
 D={};data={}
 for r in range(2):
  D[r,0]={0:0};K={}
  for (s,h),(c,_,d,v)in Y.items():
   if s!=r or d!=3 or c>L:continue
   u=pack([h.count(i)for i in ([1,3,0,4,2]if r else [0,2,4,1,3,5])])
   assert u not in K
   K[u]=c
   if not r:data[u]=(v,h.count(0),h.count(3))
  for n in range(1,(3 if r else 5)+1):
   B=D[r,n]={}
   for h,c in K.items():
    for a,b in D[r,n-1].items():
     if b+c<=L and b+c<B.get(a+h,L+1):B[a+h]=b+c
 def options(n,u,l,m=0):
  if not n:
   if u==0 and l>=0:yield ()
   return
  for h,c in D[0,1].items():
   if h<m or D[0,n-1].get(u-h,L+1)>l-c:continue
   for a in options(n-1,u-h,l-c,h):yield (data[h],)+a
 ct=Counter();best=10**9
 for t in product(*(comps(t,len(g)) for g,t in zip(group,sizes(3)))):
  w=[0]*9
  for g,counts in zip(group,t):
   for i,x in zip(g,counts):w[i]=x
  if w[color(13)]<5:continue
  i=pack([2*w[0],w[3],w[3],w[1],w[5],w[4]])
  j=pack([2*w[2],w[6],w[1],w[5],w[4]])
  z=seven.vertex(P,3,w)
  rem=L-8*(144-z)-D[1,3].get(j,L+1)
  if D[0,5].get(i,L+1)>rem:continue
  ct[0]+=1
  for a in options(5,i,rem):
   ct[1]+=1
   left=5-sum((d-5)*(d-6)//2 for d,t,b in a)
   if left<0:continue
   ct[2]+=1
   c=3*(12-2*sum(t for d,t,b in a)+2*sum(b for d,t,b in a if t))
   k=sum(d==4 and t==3 for d,t,b in a)
   c+=3*sum(d==4 and t==2 for d,t,b in a)
   c+=9*k if not left else 9*k-2*min(k,2)if left==1 else 6*k
   print('budget',a,'left',left,'charge x3',c)
   best=min(best,c)
 assert best>24
 print('histograms, missing ray tuples, within N, minimum',ct[0],ct[1],ct[2],best)
if __name__=='__main__':
 Y=radial('idleBound')
 assert vertex_price()==144
 print('nine vertex codes',codes)
 three(Y)
 seven.radial=lambda name:Y
 ans=seven.best7('idleBound')
 assert min(x[0]for x in ans)>8*(CERTS['idleBound'][2]-6*S)
 print('Verified local costs at M-U=6')
