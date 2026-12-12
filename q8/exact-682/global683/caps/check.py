"""Pure integer verification of upper bounds for centre counts, given 683 edges."""
from array import array
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from math import comb
from pathlib import Path
from functools import cache
import json, subprocess, tempfile, sys

BASE=Path(__file__).resolve().parent
S=10**9
edges=((0,1),(0,2),(1,3),(2,3))
roots=(0,1,3,6,7)
def flip(v):return v//4*4+(v&1)*2+(v&2)//2
def flip4(v):return flip(v%4)+4*flip(v//4)
codes=sorted({min(v,flip4(v))for v in range(15)})
def color(v):return codes.index(min(v,flip4(v)))
group=[[color(v)for v in codes if (v&3).bit_count()==k]for k in range(3)]
def sizes(d):return comb(8-d,2),d*(8-d),comb(d,2)
def ceil(a,b):return -((-a)//b)
def ints(o):
 if type(o)==int or type(o)==str:return
 if type(o)==list:
  for v in o:ints(v)
 else:
  assert type(o)==dict
  for v in o.values():ints(v)
def trig(r,w):
 def k(v):
  a,b,c=sorted(v)
  return 512*r+64*a+8*b+c
 return P['triples'][str(min(k(w),k(map(flip,w))))]
def edge_price():
 if 'lift'in P:
  import fibres
  L=fibres.tables(P['lift'])
 if 'marked'in P:
  import marked
  C=marked.unpack(P['marked'])
 best=-10**50;cnt=0
 for r in (0,1):
  for h in combinations_with_replacement(range(8-r),7):
   if not r and 7 not in h:continue
   hv=tuple(map(flip,h))
   if tuple(sorted(hv))<h:continue
   d=[r+sum(k&1 for k in s)for s in (h,hv)]
   if min(d)<1:continue
   if r and ((d[0]==1 and h.count(6)!=7)or(d[1]==1 and hv.count(6)!=7)):continue
   cnt+=1
   z=8*(P['base'][0]+r*P['base'][1]-sum(trig(r,w) for w in combinations(h,3)))
   if not r and h==(0,0,3,3,3,7,7):z+=8*P['obs'][3]
   for a,l in zip(d,(h,hv)):
    z+=8*(8*r-a)*P['degree'][a]+P['node'][a]
    for k in l:
     t=color(r+2*k)
     z-=8*sum(x*P['group'][9*j+t] for j,x in enumerate(sizes(a)))
     if t in group[1]:
      z+=8*(2*r-1)*P['cross'][4*a+group[1].index(t)]
   z+=P.get("penalty",0)*sum((a-5)*(a-6)//2 for a in d)
   if 'lift'in P:z+=8*fibres.edge(L,r,h)
   if 'marked'in P:z+=8*marked.edge(C,r,h)
   if r==0 and 0 not in h:z-=8*P.get('idle',0)*h.count(3)
   best=max(best,z)
 assert cnt==1751
 return ceil(best,8)
def comps(n,k):
 if k==1:yield (n,);return
 for i in range(n+1):
  for h in comps(n-i,k-1):yield(i,)+h
pairs=list(combinations_with_replacement(range(9),2))
def vertex_price():
 best=-10**50;cnt=0
 for d in range(1,9):
  for triple in product(*(comps(t,len(g)) for g,t in zip(group,sizes(d)))):
   w=[0]*9
   for g,s in zip(group,triple):
    for i,x in zip(g,s):w[i]=x
   if w[color(13)]<8-d:continue
   cnt+=1
   z=-P['node'][d]-sum(w[i]*w[j]*v for (i,j),v in zip(pairs,P['moment']))
   best=max(best,z)
 assert cnt==253440
 return best
def corner_table():
 # Per physical Q4 corner, sum over ordered pairs of its six incident squares.
 k=[[2*P['group'][9*next(g for g in range(3) if i in group[g])+j]+
      (P['moment'][pairs.index((i,j))]if i<=j else 0) for j in range(9)]for i in range(9)]
 t=list(combinations(range(4),2))
 weight=[[15//comb(8-len(set(i+j)),4-len(set(i+j)))for j in t]for i in t]
 tab=array('q')
 for v in range(65536):
  code=[((v>>a)&1)+2*((v>>b)&1)+4*((v>>(4+2*j))&3)for j,(a,b)in enumerate(t)]
  if 15 in code:tab.append(0);continue
  L=list(map(color,code))
  tab.append(ceil(sum(k[i][j]*weight[a][b] for a,i in enumerate(L)for b,j in enumerate(L)),15))
 return tab
def edge_table():
 return array('q',(trig(z>>9,((z>>6)&7,(z>>3)&7,z&7)) if z<512 or max((z>>6)&7,(z>>3)&7,z&7)<7 else 0 for z in range(1024)))
def actions():
 for r in (False,True):
  for k in range(4):
   p=[(flip(i) if r else i)^k for i in range(4)]
   e=[edges.index(tuple(sorted((p[a],p[b]))))for a,b in edges]
   yield [sum(((x>>j)&1)<<m for j,m in enumerate(e)) for x in range(16)], [sum(((x>>j)&1)<<m for j,m in enumerate(p+[4+i for i in e])) for x in range(256)]
def flag(x,i):
 a,b=edges[i]
 return ((x>>a)&1)+2*((x>>b)&1)+4*((x>>(4+i))&1)
def legal(r,x):
 return x<240 and all(not ((r>>i)&1) or flag(x,i)!=7 for i in range(4))
def price01(r,x,y):
 # Returns six times the contribution of G-observations.
 u,v,w,_=P['obs'];z=0
 if r==6:
  z+=2*u*sum(flag(x,i)==flag(y,i)==0 and flag(x,3-i)==flag(y,3-i)==7 for i in (0,3))
 if r==0:
  for i in range(4):
   t=255-(16<<i)
   z+=v*(x==y==t)+w*((x==t and flag(y,i)==0)+(y==t and flag(x,i)==0))
 return z
@cache
def connector(M):
 assert len(M)==16 and all(len(s)==16 for s in M)
 assert all(M[a][b]==M[b][a] for a in range(16)for b in range(16))
 return min(sum(M[i][j]for i in h for j in h)for h in combinations_with_replacement(range(16),6))
def matrix(b,r):
 h=[x for x in range(240)if legal(r,x)]
 W=[[0]*240 for _ in range(240)]
 for row in P['flag']:
  if row[0]!=b:continue
  block,wt,kind,a,*rem=row
  assert wt>=0
  if kind=='c':
   assert connector(tuple(tuple(v) for v in a))>=0
   for i in h:
    for j in h:W[i][j]+=wt*a[i&15][j&15]
  else:
   assert len(a)==len(h) and all(type(v)==int for v in a)
   assert kind=='p' or (kind=='i' and len(rem)==1 and type(rem[0])==int)
   for i,x in zip(h,a):
    for j,y in zip(h,a):
     if kind=='p':v=x*y
     else:
      t=rem[0];v=36*x*y-3*(2*t+1)*(x+y)+t*(t+1)
     W[i][j]+=wt*v
 return W
def square_table():
 if 'lift'in P:
  import fibres
  L=fibres.tables(P['lift'])
 if 'marked'in P:
  import marked
  C=marked.unpack(P['marked'])
 mats={r:matrix(b,r)for b,r in enumerate(roots)}
 act=list(actions());tab=array('q',[0])*(1<<20)
 for k in range(15):
  if 'lift'in P:H=fibres.prepare(L,k)
  if 'marked'in P:K=marked.prepare(C,k)
  r=min(f[k]for f,s in act)
  stabilizer=[s for f,s in act if f[k]==r]
  m=len(stabilizer);assert 8%m==0
  W=mats[r]
  valid=[x for x in range(240) if legal(k,x)]
  for a in valid:
   for b in valid:
    total=0
    for s in stabilizer:
     x,y=s[a],s[b]
     total+=6*(280*W[x][y]+28*(W[x][x]+W[y][y]))*(8//m)
    # First term is a sum over 8 transports. The G-term is invariant.
    x,y=stabilizer[0][a],stabilizer[0][b]
    total+=10**20*price01(r,x,y)
    tab[k+16*a+4096*b]=ceil(total,6*10**20)
    if 'lift'in P:tab[k+16*a+4096*b]-=fibres.pair(H[a],H[b])
    if 'marked'in P:tab[k+16*a+4096*b]-=marked.pair(K[a],K[b])
 return tab
CERTS={
 'idleBound':(0,(0,0,0,1000000000),6907910037),
 'folded':(0,(0,0,0,1000000000),7796055390),
 'M':(0,(0, 0, 0, 1000000000),13487482380),
 'G':(0,(39167991, 106132273, 190829511, 663870225),12913339168),
 'N0.7G':(1000000000,(0, 86764008, 0, 613235992),19742364774),
 'N1':(1000000000,(0, 0, 0, 1000000000),21450923521),
 'N1.6':(1000000000,(0, 0, 0, 1600000000),26113989746),
 'N3':(1000000000,(0, 0, 0, 3000000000),41681250593),
 'loadM':(0,(0, 0, 0, 1000000000),9668441667),
 'loadG':(0,(55069267, 527557738, 0, 417372995),9309714488),
 'nextN':(1000000000,(0, 0, 0, 1600000000),18555502323),
 'waveM':(0,(0, 0, 0, 1000000000),9072063627),
 'waveG':(0,(0, 428399124, 0, 571600876),8889527730),
 'waveN':(1000000000,(0, 0, 0, 1000000000),14578017410),
 'slimT':(1000000000,(0, 0, 0, 2600000000),26204460633),
 'slimM':(0,(0,0,0,1000000000),8942184863),
}
def check(name,exe):
 global P
 P=json.loads((BASE/(name+'.json')).read_text())
 ints(P)
 assert P['scale']==S and min(P['obs'])>=0
 coeff,weights,limit=CERTS[name]
 assert P.get('idle',0)==(10**9 if name.startswith('idle')else 0)
 assert tuple(P['obs'])==weights and P.get('penalty',0)==coeff
 assert all(0<=row[0]<5 for row in P['flag'])
 e=edge_price();v=vertex_price()
 f=square_table()
 with tempfile.TemporaryDirectory()as tmp:
  fn=Path(tmp)/'tab.bin'
  with fn.open('wb') as out:
   for x in (f,edge_table(),corner_table()):x.tofile(out)
  h,full,z,key=map(int,subprocess.check_output([exe,str(fn)]).split())
  assert h==90179 and full==13150453
 total=1024*e+256*v+1120*z-1024*P['base'][0]-683*P['base'][1]
 print(name,'maxima',e,v,z,'argmask',key,'counts',h,full,'upper',str(Q(total,S)),'floor',total//S,flush=True)
 assert total==limit,(total,limit)
 return total
if __name__=='__main__':
 for name in sys.argv[2:]or list(CERTS):check(name,sys.argv[1])
