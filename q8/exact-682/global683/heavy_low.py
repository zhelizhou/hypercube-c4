from serious import *
def create(v,mode,pr=0):
 Check.precise=pr;sub.Double=Check
 r=sub.build(v,5,4)
 F=r.F
 w=r.weigh
 b=[r.AND([m,r.floater(e)]) for m,e in w]
 if mode==3:
  B=r.thresholds(b,37)
  for a in range(37):
   k=4*a-12*v+1
   if k<=0:r.add(B[a])
   elif k<=len(F):r.add(B[a],-F[k-1])
 else:
  B=r.thresholds(b,25)
  for a in range(25):
   k=6*a-12*v+1
   if k<=0:r.add(B[a])
   elif k<=len(F):r.add(B[a],-F[k-1])
  V=r.allB
  for a in range(49):
   k=3*a-12*v+1
   if k<=0:r.add(V[a])
   elif k<=len(F):r.add(V[a],-F[k-1])
 return r
def run(v,mode,pr=0,lim=60000):
 t=time.monotonic();r=create(v,mode,pr)
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('case',v,mode,pr,ok,s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
  if ok:
   M=set(s.get_model())
   for e,m in zip(r.keys,r.touch):
    if m in M:print('usage',e,r.floater(e) in M)
   r.show(M,r.qset)
   Path('isolated/K%d_%d%d.hex'%(v,mode,pr)).write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':run(*map(int,sys.argv[1:]))
