"""Integer losses relative to the edge and vertex terms of a checked integer price."""
from check import *
import check,marked,fibres
def rows(name='idleBound'):
 P=json.loads((BASE/(name+'.json')).read_text());check.P=P
 assert P['scale']==S and P.get('idle',0)==(S if name.startswith('idle')else 0)
 if 'lift'in P:L=fibres.tables(P['lift'])
 if 'marked'in P:C=marked.unpack(P['marked'])
 for r in (0,1):
  for h in combinations_with_replacement(range(8-r),7):
   if not r and 7 not in h:continue
   hv=tuple(map(flip,h))
   d=tuple(r+sum(k&1 for k in s)for s in (h,hv))
   if min(d)<1:continue
   if r and ((d[0]==1 and h.count(6)!=7)or(d[1]==1 and hv.count(6)!=7)):continue
   z=8*(P['base'][0]+r*P['base'][1]-sum(trig(r,w) for w in combinations(h,3)))
   if not r and h==(0,0,3,3,3,7,7):z+=8*P['obs'][3]
   for a,l in zip(d,(h,hv)):
    z+=8*(8*r-a)*P['degree'][a]+P['node'][a]
    for k in l:
     t=color(r+2*k)
     z-=8*sum(x*P['group'][9*j+t] for j,x in enumerate(sizes(a)))
     if t in group[1]:
      z+=8*(2*r-1)*P['cross'][4*a+group[1].index(t)]
   z+=P.get('penalty',0)*sum((a-5)*(a-6)//2 for a in d)
   if 'lift'in P:z+=8*fibres.edge(L,r,h)
   if 'marked'in P:z+=8*marked.edge(C,r,h)
   if r==0 and 0 not in h:z-=8*P.get('idle',0)*h.count(3)
   yield r,h,d,z
def losses(name='idleBound'):
 a=list(rows(name));top=ceil(max(z for r,h,d,z in a),8)
 if name=='idleBound':assert top==366
 return {(r,h):top*8-z for r,h,d,z in a}
def graphs(r):
 pairs=list(combinations(range(r),2))
 for n in range(1<<len(pairs)):
  J=[e for i,e in enumerate(pairs)if n>>i&1]
  t=[sum(i in e for e in J)for i in range(r)]
  yield J,t
def two():
 a=losses()
 T=[min(v for (r,h),v in a.items()if not r and sum(l&1 for l in h)==2 and h.count(0)==t)for t in range(6)]
 print('d2 minimum by t',T)
 p=json.loads((BASE.parents[1]/'coevolution/face_link_prices.json').read_text())
 assert p['scale']==24
 vtab=dict(zip(combinations_with_replacement(range(1,6),2),p['static']['6'],strict=True))
 best=[None]*7;cnt=0
 for J,t in graphs(6):
  cnt+=1
  left=144-sum(vtab[tuple(sorted([t[i],t[j]]))]for i,j in J)
  assert left>=0
  for m in range(3,7):
   if left>6*(2*m-4):continue
   loss=sum(T[x]for x in t)
   pair=loss,sorted(t)
   if best[m] is None or pair<best[m]:best[m]=pair
 assert cnt==32768
 for m in range(3,7):
  available=8*(CERTS['idleBound'][2]-S*m)
  print('M-U',m,'available',available,'lower',best[m])
  assert best[m] is None or best[m][0]>available
if __name__=='__main__':two()
