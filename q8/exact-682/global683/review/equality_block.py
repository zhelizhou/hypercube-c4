"""Conditional empties at M=2+U. Rebuild the finite subproblem and verify DRAT."""
import argparse
from collections import Counter
from functools import cache
import gzip
from itertools import combinations, product
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import exactloc as eq
from chain import price
from local import E, Q, Test, adj, es, flip, vs


def table():
    eq.vkeys = {eq.corner(y) for x in eq.cases() for y in eq.objects(x)}
    out = eq.vcheck2()
    assert len(out) == 206
    assert [max(v[i] for z in out for v in z) for i in range(3)] == [4,3,4]
    return out


class Patch(Test):
    @cache
    def exact(self, lits, n):
        a = [self.one] + self.thresholds(lits, n+1)
        return [self.AND((x,-y)) for x,y in zip(a,a[1:])]

    @cache
    def r(self,x):
        return self.exact(tuple(-self.edge(E(x,i)) for i in range(8)),4)

    @cache
    def tval(self,e):
        return self.exact(tuple(self.z(q) for q in adj(e)),3)

    @cache
    def bval(self,e):
        return self.exact(tuple(self.b(e)),4)

    def allowed(self,q,rows):
        W=vs(q)
        G=es(q)
        rs=[self.r(v) for v in W[1:]+W[:1]]
        incoming=[G[0],G[3],G[2],G[1]]
        options=[]
        for word in rows:
            marker=self.new()
            options.append(marker)
            for j,(r,t,b) in enumerate(word):
                self.add(-marker,rs[j][r])
                self.add(-marker,self.tval(incoming[j])[t])
                self.add(-marker,self.bval(incoming[j])[b])
        self.add(-self.z(q),*options)

    @cache
    def label(self,x,i,kind):
        five=self.r(flip(x,i))[3]
        if not kind:
            return -five
        even=self.OR(self.bval(E(x,i))[::2])
        # A t=2 edge has b<=5, so the even possibilities are 0,2,4.
        return self.AND((five,even if kind==2 else -even))

    def paid(self,x,h):
        # At x the i-edge is absent.  Axes 1,2,h have retained spokes.
        free=[k for k in range(3,8) if k!=h]
        pairs=tuple(combinations(range(4),2))
        for triple in combinations(free,3):
            D=(0,)+triple
            change=[self.edge(E(x,i)) for i in D]
            change.extend(-self.edge(E(x,i)) for i in range(8) if i not in D)
            z=[self.z(Q(x,D[i],D[j])) for i,j in pairs]
            for mask in range(64):
                J=[p for k,p in enumerate(pairs) if mask>>k&1]
                t=[sum(i in e for e in J) for i in range(4)]
                skip=change+[-a if mask>>k&1 else a for k,a in enumerate(z)]
                for tag in product(*(range(3 if u==2 else 1) for u in t)):
                    cost=sum(price(4,t[i],t[j],3 if tag[i] else 4,3 if tag[j] else 4,tag[i],tag[j]) for i,j in J)
                    if cost==24:continue
                    assert cost<24
                    missing=[-self.label(x,D[i],tag[i]) for i in range(4) if t[i]==2]
                    self.add(*skip,*missing)


def build(rows,case):
    r=Patch()
    # Z in axes 1 and 2, O in axes 3,4,5. D={6,7}.
    r.start(True)
    for x in (0,1):
        for k in range(3,8):r.add(r.edge(E(x,k)))
    for x in (0,1):
        r.add(-r.edge(E(flip(x,1),6+x)))
        for p in (1,2):
            for k in range(1,6):
                if k!=p:r.add(r.edge(E(flip(x,p),k)))
            for k in (3,4,5):r.add(r.edge(E(flip(flip(x,p),k),0)))
    for h in (3,4,5):
        e=(1<<h,0)
        if case==1 and h==3:
            for k in (6,7):
                q=Q(e[0],0,k)
                r.add(r.z(q))
                r.add(-r.price(q)[3])
            continue
        r.add(r.t(e)[0])
        for q in adj(e):
            if h not in q[1:]:
                r.allowed(q,rows)
        for x in (1<<h,(1<<h)+1):
            r.paid(x,h)
    return r


def verify(rows,case,exe,generate):
    r=build(rows,case)
    proof=HERE/f'equality-{case}.drat.gz'
    print('case',case,'variables',r.n,'clauses',len(r.cls),flush=True)
    if generate:
        from pysat.solvers import Solver
        with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True) as s:
            sat=s.solve()
            print('SAT',sat,s.accum_stats(),flush=True)
            if sat:
                r.show(s.get_model(),[q for h in (3,4,5) for q in adj((1<<h,0))])
                raise ValueError('witness')
            raw=('\n'.join(s.get_proof())+'\n').encode()
        proof.write_bytes(gzip.compress(raw,mtime=0))
    with tempfile.TemporaryDirectory() as d:
        src,trace=Path(d)/'q.cnf',Path(d)/'q.drat'
        with src.open('w') as f:
            print('p cnf',r.n,len(r.cls),file=f)
            for line in r.cls:print(*line,0,file=f)
        trace.write_bytes(gzip.decompress(proof.read_bytes()))
        v=subprocess.run([exe,str(src),str(trace)],capture_output=True,text=True)
        assert v.returncode==0 and 's VERIFIED' in v.stdout,(v.returncode,v.stdout[-1000:],v.stderr[-1000:])
        print('case',case,'s VERIFIED',len(proof.read_bytes()),'bytes compressed')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('checker')
    p.add_argument('--generate',action='store_true')
    args=p.parse_args()
    rows=table()
    for j in (1,2):verify(rows,j,args.checker,args.generate)
