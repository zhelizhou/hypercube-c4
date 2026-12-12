from low_star import *
def corner(r,x):
 cost=[]
 for i,j in combinations(range(8),2):
  q=Q(x,i,j)
  cost.extend(r.AND([r.z(q),v]) for v in r.payment(x,E(x,i),E(x,j)))
 return r.thresholds(cost,4)
def judge(mode,lim):
 r,qs=buildlow(1,2)
 spots=[8,24,72]
 # x=T3 or opposite corner T3+4 or T3+6
 x=spots[mode];r.add(r.low(x))
 if mode>0:r.add(r.z(Q(8,0,4 if mode==1 else 6)))
 for i in range(8):r.pure(flip(x,i))
 r.add(corner(r,x)[3])
 print('size',r.n,len(r.cls),flush=True)
 with Solver(name='cadical195',bootstrap_with=r.cls)as s:
  s.conf_budget(lim);ok=s.solve_limited()
  print('SAT',mode,ok,s.accum_stats(),flush=True)
  if ok:
   M=set(s.get_model());r.show(M,qs)
   Path('/tmp/cl'+str(mode)+'.hex').write_text(''.join('%02x'%sum((r.edge(E(x,i))in M)<<i for i in range(8))for x in range(256))+'\n')
if __name__=='__main__':judge(*map(int,sys.argv[1:]))
