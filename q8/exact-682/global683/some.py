from partial import *
def run(single,exe,gen):
 t=time.monotonic();r=build(single,5)
 p=Path('qualities')/('some-'+str(single)+'.drat.gz')
 if gen:
  with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True)as sol:
   ok=sol.solve();print(single,'case',ok,r.n,len(r.cls),sol.accum_stats()['conflicts'],round(time.monotonic()-t,2),flush=True)
   assert ok==False
   p.write_bytes(gzip.compress(('\n'.join(sol.get_proof())+'\n').encode(),mtime=0))
 with tempfile.TemporaryDirectory()as tmp:
  a=Path(tmp)/'f.cnf';b=Path(tmp)/'proof.drat'
  a.write_text('p cnf %d %d\n'%(r.n,len(r.cls))+''.join(' '.join(map(str,c))+' 0\n'for c in r.cls))
  b.write_bytes(gzip.decompress(p.read_bytes()))
  rep=subprocess.run([exe,str(a),str(b)],capture_output=True)
  assert rep.returncode==0 and b's VERIFIED' in rep.stdout
  print(single,'DRAT verified',r.n,len(r.cls),p.stat().st_size,round(time.monotonic()-t,2),flush=True)
if __name__=='__main__':
 import multiprocessing as mp
 with mp.get_context('fork').Pool(2,maxtasksperchild=1)as pool:
  pool.starmap(run,[(key,sys.argv[1],'--generate'in sys.argv)for key in (0,1)],chunksize=1)
