"""C70 has exactly three contact faces. For a chosen low endpoint charge its vertex balance too."""
from transverse import *
import share_check as sc
from far import corners

def extra(key):
    assert key[0]=='K' and key[-1] in 'abe'
    i=int(key[1:-1])
    assert i in corners
    r=Mixed()
    for v in range(256):
        d=r.degmiss(v)
        r.add(d[1]);r.add(-d[4])
    heavy=r.new();r.tier4=heavy
    counts=r.thresholds([r.low(x)for x in range(256)],6)
    r.add(-counts[-1]);r.add(heavy,-counts[3])
    r.activate(0)
    axis(r,'C70')
    for x in (8,9,16,17,32,33):r.add(-r.low(x))
    if key[-1]!='e':r.add(-r.edge(E(4,6 if key[-1]=='a' else 7)))
    for x in corners:
        if x==i:
            r.add(r.low(x));break
        r.add(-r.low(x))
    r.qset=[(e,q,h)for e,q,h in r.qset if q[2]==(6 if h==3 else 7)]
    assert len(r.qset)==3
    r.award5(0,37)
    t=r.combine([v[4]for v in r.data],31)
    r.add(-heavy,-t[30])
    # Selected contact faces and the balance on the chosen far corner
    t=r.combine([r.rawface(q)for e,q,h in r.qset]+[r.balance(i)],37)
    r.add(-t[36]);r.add(-heavy,-t[24])
    clients=[]
    for e in sorted({f for _,q,_ in r.qset for f in es(q)}):
        r.add(-heavy,-r.m(e),r.strong(e))
        for z in r.ready(e):
            clients.append(r.AND([r.m(e),r.alive(e),-z]))
    t=r.thresholds(clients,5)
    r.add(-t[4]);r.add(-heavy,-t[2])
    occ=[]
    for x in range(256):
        for j in range(8):
            if x>>j&1:continue
            e=(x,j)
            r.add(r.edge(e),*(r.AND([r.edge(f)for f in es(q)if f!=e])for q in adj(e)))
            occ.extend(r.AND([b,-r.t(e)[0]])for b in r.b(e))
    ids=r.thresholds(occ,4)
    r.add(-ids[3]);r.add(heavy,-ids[2])
    return r
if __name__=='__main__':
    sc.formula=extra
    sc.check(sys.argv[3],sys.argv[1],int(sys.argv[2])!=0,int(sys.argv[2]))
