from quota import *
from functools import cache
import json
def add_bound(r,units=20000000):
 b={(d,t,u):v for d,t,u,v in json.loads(Path('caps/bills.json').read_text())}
 L=1430807752//units
 fees=[]
 for e in sorted({e for q in r.qset for e in es(q)}):
  x,i=e;y=flip(x,i)
  active=r.AND([r.t(e)[0],r.OR([r.r(x)[4],r.r(y)[4]])])
  st={}
  for (d,t,u),v in b.items():
   if t==0 or v>1430807752:continue
   w=r.AND([r.r(x)[4],r.r(y)[4]])if d==4 else r.OR([r.r(x)[8-d],r.r(y)[8-d]])
   val=r.AND([active,w,r.tval(e)[t],r.bval(e)[u]])
   st.setdefault(v//units,[]).append(val)
  f={k:r.OR(s)for k,s in st.items()}
  r.add(-active,*f.values())
  fees.extend(r.OR(v for k,v in f.items()if k>=a)for a in range(1,L+1))
 r.add(-r.thresholds(fees,L+1)[-1])
def discounted(waste,mode=1):
 r=build(waste,2+(mode&4))
 add_bound(r)
 return r
if __name__=='__main__':
 run.__globals__['build']=discounted
 run(*map(int,sys.argv[1:]))
