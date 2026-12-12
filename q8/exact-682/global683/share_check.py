"""Rebuild the pure weighted neighbourhood and check binary clausal proofs."""
from pathlib import Path
import gzip,subprocess,tempfile,sys,time,shutil
from cycle_pay import cycle
from split_pay import construct
from local import Solver
ROOT=Path(__file__).resolve().parent/'qualities'
def formula(key):
 if key.startswith("X"):
  from hard_star import hard
  return hard(key[1:])
 if key.startswith("Y"):
  from transverse import family
  return family(key[1:])
 if key.startswith("N"):
  from joint_star import joint
  return joint(key[1:])
 if key.startswith("O"):
  from reserve import make
  return make(key[1:])
 if key.startswith("D"):
  from sector import build_sector
  return build_sector(key[1:])
 if key.startswith('B'):
  from component import simple
  return simple(key[1:])
 if key.startswith('V'):
  from flex import flexible
  return flexible(key[1:])
 if key.startswith('H'):
  from serious import make
  return make(int(key[1:]))
 if key.startswith('K'):
  from heavy_low import create
  return create(*map(int,key[1:]))
 if key.startswith('P'):
  from second import stage
  return stage(*map(int,key[1:]))
 if key.startswith('L'):
  from lowmask import canonical
  return canonical(*map(int,key[1:].split('-')))
 if key.startswith('W'):
  from quota import build
  return build(int(key[1:]),5)
 if key.startswith('F'):
  from reduced import discounted
  return discounted(int(key[1:]),7)
 if key.startswith('A'):
  from axis_pay import sub
  return sub(key[1:])
 if key.startswith('I'):
  from idle_star import mk
  return mk(key[1:])
 if key.startswith('J'):
  from local_budget import more
  return more(key[1:])
 if key.startswith('C'):return cycle(int(key[1]),int(key[2]))
 if key.startswith('S'):return construct(int(key[1]),int(key[2]))
 raise ValueError(key)
def check(key,exe,gen,limit):
 t=time.monotonic();r=formula(key)
 f=ROOT/('pay-'+key+'.bin.gz')
 with tempfile.TemporaryDirectory()as tmp:
  d=Path(tmp);a=d/'input.cnf';b=d/'input.drat';l=d/'lemmas.bin'
  with a.open('w')as file:
   file.write('p cnf %d %d\n'%(r.n,len(r.cls)))
   file.writelines(' '.join(map(str,c))+' 0\n'for c in r.cls)
  if gen:
   import pysolvers
   with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True)as sol:
    sol.conf_budget(limit);ok=sol.solve_limited()
    print(key,'case',ok,r.n,len(r.cls),sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
    if ok!=False:raise RuntimeError((key,ok))
    pysolvers.flushpr(sol.solver.prfp)
    pf=sol.solver.prfile;pf.seek(0)
    with b.open('wb')as out:shutil.copyfileobj(pf,out)
   rep=subprocess.run([exe,str(a),str(b),'-i','-l',str(l),'-C'],capture_output=True)
   if rep.returncode or b's VERIFIED' not in rep.stdout:
    print(rep.stdout[-1000:],rep.stderr[-200:]);raise RuntimeError('input')
   print(key,'raw verified',b.stat().st_size,l.stat().st_size,round(time.monotonic()-t,2),flush=True)
   f.write_bytes(gzip.compress(l.read_bytes(),compresslevel=3,mtime=0))
  with gzip.open(f,'rb')as src,l.open('wb')as out:shutil.copyfileobj(src,out)
  rep=subprocess.run([exe,str(a),str(l),'-i'],capture_output=True)
  if rep.returncode or b's VERIFIED' not in rep.stdout:
   print(rep.stdout[-1000:],rep.stderr[-200:]);raise RuntimeError('trim')
  print(key,'DRAT verified',r.n,len(r.cls),f.stat().st_size,round(time.monotonic()-t,2),flush=True)
if __name__=='__main__':
 import multiprocessing as mp
 exe=sys.argv[1];lim=int(sys.argv[2]);keys=sys.argv[3:]
 assert keys
 with mp.get_context('fork').Pool(min(3,len(keys)),maxtasksperchild=1)as pool:
  pool.starmap(check,[(s,exe,lim!=0,lim)for s in keys],chunksize=1)
