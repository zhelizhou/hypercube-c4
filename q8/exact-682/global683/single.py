"""If W+4V<=1, none of these local violations may occur."""
from spare_b import root,smallrows
from mutual_more import makel
from cleared import verify,Q,vs
from sys import argv
from multiprocessing import get_context

def rec(pair):
 r=makel(0,1)
 for a,u in zip((4,5),(1+pair,1)):
  q=Q(1<<a,0,3)
  for v in vs(q):r.add(-r.deg(v)[4])
  r.add(-r.thresholds([r.deg(x)[3]for x in vs(q)],u+1)[u])
  if a==5 and pair:r.add(-r.net(q)[0])
 return r

cases={'zero':('zero','low'), 'shared':('zero','share'),'yshared':('y','share'),
       'half':('one','cost'),'xsolo':('one','solo',0,2),'idle':('one','solo',6,2),
       'ysolo':('y','solo',0,2),'duo':('one','pair',0,2),'duov':('one','pair',3,1),
       'mut11':(0,), 'mut21':(1,),'pure3':(3,)}
def run(label):
 data=cases[label]
 if len(data)>1:r=root(*data)
 elif data[0]==3:r=makel(1,3)
 else:r=rec(data[0])
 verify(r,argv[1],'s-'+label,'--generate'in argv)
if __name__=='__main__':
 print('available mixed rows',len(smallrows()),flush=True)
 want=[s for s in argv[2:]if s!='--generate']or list(cases)
 with get_context('fork').Pool(4,maxtasksperchild=1)as workers:workers.map(run,want,chunksize=1)
