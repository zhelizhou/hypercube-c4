"""Pure double-deficit centres. Raise the low end of the price bound."""
import least,tie
from coalition import *
def build(name):
 if name=='root':
  r=least.build(17,16)
  bad=[]
  for e,q,p,c,z in r.data:
   bad.append(r.AND([r.z(q),p[0],r.OR([r.one if q[2]<=5 else -r.one,-p[3],p[4]])]))
  bad.append(-r.thresholds([s for e,q,p,c,z in r.data for s in z],16)[-1])
  r.add(*bad)
  return r
 return tie.build(*map(int,name))
cases=['root','10','40','71','73','74','77']
def run(name,exe,gen):
 t=time.monotonic();r=build(name)
 p=Path('qualities')/('double-'+name+'.drat.gz')
 if gen:
  with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True)as s:
   ok=s.solve()
   print(name,'case',ok,r.n,len(r.cls),s.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
   assert ok==False
   p.write_bytes(gzip.compress(('\n'.join(s.get_proof())+'\n').encode(),mtime=0))
 with tempfile.TemporaryDirectory()as tmp:
  a=Path(tmp)/'f.cnf';b=Path(tmp)/'proof.drat'
  a.write_text('p cnf %d %d\n'%(r.n,len(r.cls))+''.join(' '.join(map(str,c))+' 0\n'for c in r.cls))
  b.write_bytes(gzip.decompress(p.read_bytes()))
  rep=subprocess.run([exe,str(a),str(b)],capture_output=True)
  assert rep.returncode==0 and b's VERIFIED' in rep.stdout
  print(name,'DRAT verified',r.n,len(r.cls),p.stat().st_size,round(time.monotonic()-t,2),flush=True)
if __name__=='__main__':
 import multiprocessing as mp
 with mp.get_context('fork').Pool(3,maxtasksperchild=1)as pool:
  pool.starmap(run,[(key,sys.argv[1],'--generate'in sys.argv)for key in cases],chunksize=1)
