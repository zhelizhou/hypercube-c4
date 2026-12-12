"""Degree costs in the edge calculation. All weights in units of 1/10^9."""
import check as verifier,incident
from check import *
def contribution(r,h,d,degree,price,fee):
 a=price*d.count(degree)
 if fee and degree in d:
  assert degree==3 and d.count(3)==1
  a-=4*fee
  if r==0 and h.count(0):
   t=h.count(0)
   a+=8*fee*(t-h.count(3))
   if 4 in d:a-=4*fee*(t-1)
 return a

def adjust(name,degree,price,forbidden=(),fee=0):
 P=json.loads((BASE/(name+'.json')).read_text())
 ints(P)
 assert P['scale']==S and P.get('idle')==S and P['obs']==[0,0,0,S] and not P.get('penalty')
 assert all(0<=row[0]<5 for row in P['flag'])
 a=[(r,h,d,z+contribution(r,h,d,degree,price,fee))for r,h,d,z in incident.rows(name)if d not in forbidden]
 e=ceil(max(z for r,h,d,z in a),8)
 return e,{(r,h):8*e-z for r,h,d,z in a}
def prove(exe,name,degree,price,forbidden=(),fee=0):
 e,X=adjust(name,degree,price,forbidden,fee)
 P=verifier.P
 v=vertex_price();f=square_table()
 with tempfile.TemporaryDirectory() as tmp:
  fn=Path(tmp)/'tab.bin'
  with fn.open('wb')as out:
   for x in (f,edge_table(),corner_table()):x.tofile(out)
  h,full,z,key=map(int,subprocess.check_output([exe,str(fn)]).split())
  assert h==90179 and full==13150453
 total=1024*e+256*v+1120*z-1024*P['base'][0]-683*P['base'][1]
 print(name,'degree',degree,'price',price,'fee',fee,'excluded degree pairs',len(forbidden),'maxima',e,v,z,'argmask',key,'counts',h,full,'upper',total,flush=True)
 return total
skip3={(a,b)for a in range(1,9)for b in range(1,9)if min(a,b)<3 or max(a,b)>6 or a==b==3}
if __name__=='__main__':
 assert prove(sys.argv[1],'idleD24',3,2400000000)<7400000000
 assert prove(sys.argv[1],'idleThree',3,3500000000,skip3,250000000)<7500000000
