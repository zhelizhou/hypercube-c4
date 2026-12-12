from incident import *
from collections import Counter
from functools import cache

def radial(name,lo=3,hi=7):
 X=losses(name)
 D={};saves={}
 for (r,h),loss in X.items():
  u=r+sum(x&1 for x in h)
  v=r+sum((x>>1)&1 for x in h)
  if not (lo<=u<=hi and lo<=v<=hi):continue
  D[r,h]=(u,v)
  for f in set(h):
   a=(u,r,f)
   saves[a]=min(saves.get(a,10**14),loss)
 Y={}
 for (r,h),(u,v) in D.items():
  loss=X[r,h];edgeval=loss
  if any((v,(k>>1)&1,r+2*(k>>2)+4*(k&1))not in saves for k in h):continue
  loss+=sum(saves[v,(k>>1)&1,r+2*(k>>2)+4*(k&1)]for k in h)
  Y[r,h]=loss,edgeval,u,v
 return Y
def at7(Y,limit=1):
 # no retained edge with other end d7 included
 hist={};witness={}
 for (r,h),(loss,start,u,v)in Y.items():
  if r!=1 or u!=7 or v==7: continue
  key=h.count(3)-h.count(5)
  if loss<hist.get(key,10**15):hist[key]=loss;witness[key]=h
 if len(hist)==0:return
 cand=sorted((k,loss/8e9,witness[k])for k,loss in hist.items())
 print('available',cand)
 a=min((sum(hist[k]for k in g),g)for g in combinations_with_replacement(hist,7)if sum(g)==0)
 b=min(loss for (r,h),(loss,start,u,v)in Y.items()if u==7 and not r and v<7)
 print('lower7',a,b,'sum',(a[0]+b)/8e9)
def at3(Y):
 print('d3')
 for r in (0,1):
  for t in (range(5)if not r else (0,)):
   c=sorted((w/8e9,h,v)for (s,h),(w,edge,u,v)in Y.items()if s==r and u==3 and(r or h.count(0)==t))
   print(r,t,c[:3])
if __name__=='__main__':
 for name in sys.argv[1:]or ['idleBound']:
  Y=radial(name); print(name,len(Y));at7(Y);at3(Y)
