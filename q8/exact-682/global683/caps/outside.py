"""Minimum incident loss of a 4-valent root on no empty square when M-U=6."""
from valence import *
def evaluate(Y):
 P=check.P;L=8*(CERTS['idleBound'][2]-6*S)
 D={}
 for r in (0,1):
  A={}
  for (s,h),(cost,_,d,v)in Y.items():
   if s!=r or d!=4 or not 4<=v<=6 or not r and h.count(0):continue
   if cost>2*L:continue
   u=pack([h.count(i)for i in ([1,3,0,4,2]if r else [0,2,4,1,3,5])])
   assert u not in A
   A[u]=cost
  state={0:0}
  for _ in range(4):
   nxt={}
   for a,v in A.items():
    for b,w in state.items():
     if v+w<=2*L and v+w<nxt.get(a+b,2*L+1):nxt[a+b]=v+w
   state=nxt
  D[r]=state
 best=2*L+1
 for t in product(*(comps(t,len(g))for g,t in zip(group,sizes(4)))):
  w=[0]*9
  for g,counts in zip(group,t):
   for i,x in zip(g,counts):w[i]=x
  if w[color(13)]<4 or w[0]>0:continue
  i=pack([2*w[0],w[3],w[3],w[1],w[5],w[4]])
  j=pack([2*w[2],w[6],w[1],w[5],w[4]])
  z=seven.vertex(P,4,w)
  assert z<=144
  best=min(best,8*(144-z)+D[0].get(i,2*L+1)+D[1].get(j,2*L+1))
 print('degree 4 outside empty squares',best,L,flush=True)
 assert best>L
if __name__=='__main__':evaluate(radial('idleBound'))
