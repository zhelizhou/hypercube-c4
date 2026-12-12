"""Quantized split costs for a four-degree vertex."""
import argparse
from functools import cache
from itertools import product
from four_zero import Zero, PAIR, rows, graphs, price, es, E, flip, verify


class Active(Zero):
    @cache
    def strong(self,e):
        x,i=e
        return self.AND([super().strong(e)]+[
            self.OR([-self.o(e,h),self.t(E(flip(x,h),i))[0]]) for h in range(8) if h!=i])


def budgets():
    values=set()
    for edges,t in graphs(4):
        for f in product(*(range(3 if u==2 else 1) for u in t)):
            pay=sum(price(4,t[i],t[j],3 if f[i] else 4,3 if f[j] else 4,f[i],f[j])
                    for i,j in edges)
            values.add(24-pay)
    assert values=={0,3,6,9,12,18,24}
    print('root unused in 1/6 shares',sorted(values))


def formula(cut=36,waste=0,mode='positive'):
    # The restriction to failing M is only used below half a share.
    assert 0<cut<=36 and waste in (0,3)
    r=Active() if mode=='active' else Zero()
    for i in range(8):
        r.add((-1 if i<4 else 1)*r.edge((0,i)))
    r.paid_root(waste)
    table=[(a,d*12//n) for _,d,n,a in rows() if d*12//n<cut]
    print('rows',len(table),'strict cutoff in 1/72 shares',cut,'waste',waste,'mode',mode)
    assert max(k[1] for row,_ in table for k in row)<=3
    assert max(k[2] for row,_ in table for k in row)<=4
    seq=[]
    nonzero={}
    for i,j in PAIR:
        q=(0,i,j)
        V=(0,1<<i,(1<<i)^(1<<j),1<<j)
        u=es(q)
        edges=(u[1],u[0],u[3],u[2])
        costs={}
        for a,c in table:
            marker=r.AND([z for (s,t,b),x,e in zip(a,V,edges)
                          for z in (r.r(x)[s],r.tval(e)[t],r.bval(e)[b])])
            costs.setdefault(c,[]).append(marker)
        flag={p:r.OR(ms) for p,ms in costs.items()}
        r.add(-r.z(q),*flag.values())
        for h in range(1,cut):
            seq.append(r.OR([v for p,v in flag.items() if p>=h]))
        nonzero[q]=r.OR([v for p,v in flag.items() if p>0])
        for e in edges:
            r.add(-r.z(q),-r.centre(e),r.bad(e,q))
    test=r.thresholds(seq,cut)
    r.add(-test[-1])
    if mode=='positive':
        if not waste:
            r.add(test[0])
    else:
        r.block_failure(nonzero)
    return r,test


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('checker')
    parser.add_argument('--generate',action='store_true')
    opts=parser.parse_args()
    budgets()
    r,_=formula()
    verify(r,opts.checker,opts.generate,'four-margin')
