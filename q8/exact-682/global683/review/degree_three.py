"""Check a three-degree charge and eliminate equality c=G-U=3 at such a vertex."""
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
sys.path.insert(0, str(HERE.parent))
from good_equal import Full, expanded, eq
from local import E, Q, adj, es, flip
from chain import price


# Shares are quarter units. The two following tables have denominator 12 shares.
DEBIT = {(2,3):3,(2,4):5,(3,4):1,(4,4):1}
EXTRA = {6:1,7:5,8:5}


def charge(t,u):
    return DEBIT.get(tuple(sorted((t,u))),0)


def faces():
    n = 0
    # Root a degree-three vertex. An uncharged square already has L>=0.
    for r in product((5,),range(2,9),range(2,9),range(2,9)):
        extra = sum(EXTRA.get(k,0) for k in r)
        for t in product(*(range(1,min(r[i],r[(i+1)%4])) for i in range(4))):
            bill = sum(charge(t[i-1],t[i]) for i in range(4) if r[i]==5)
            if not bill:
                continue
            f = max(0,11-sum(r)+sum(t)-min(t))
            for b in product(*(range(9-max(r[i],r[(i+1)%4])) for i in range(4))):
                if sum(b)<f:
                    continue
                n += 1
                J = sum(t[i]==2 and b[i]==3 and r[i]==r[(i+1)%4]==3
                        for i in range(4))
                d = 210*(J-4)
                for i in range(4):
                    d += 420*b[i]//t[i]
                    d += 35*price(r[i],t[i-1],t[i],r[i-1],r[(i+1)%4],b[i-1],b[i])
                # Every failing M contributes an O beyond f.
                lower = d - (420*J if sum(b)>f else 0)
                assert lower>=0 and 2*lower+35*extra>=35*bill, (r,t,b)
    print('rooted assignments with nonzero charge', n)


def graphs(r):
    pairs = list(combinations(range(r),2))
    for mask in range(1<<len(pairs)):
        edges = [pair for i,pair in enumerate(pairs) if mask>>i&1]
        yield edges,tuple(sum(i in e for e in edges) for i in range(r))


def vertices():
    equality = Counter()
    n = 0
    for edges,t in graphs(5):
        n += 1
        pay = sum(price(5,t[i],t[j],0,0,0,0) for i,j in edges)
        debit = sum(charge(t[i],t[j]) for i,j in edges)
        assert 2*(72-pay)+debit>=24
        if 2*(72-pay)+debit==24:
            assert max(t)<=2 and pay==60 and debit==0
            equality[tuple(sorted(t))]+=1
    assert n==1024 and sum(equality.values())==112
    print('degree-three links',n,'tight',sorted(equality.items()))


def filter_rows():
    rows = {y for x in expanded() for y in eq.objects(x)}
    sizes = [len(rows)]
    while True:
        corners = {eq.corner(y) for y in rows}
        valid = set()
        for r in (4,5):
            labels = {(x[3][0],*x[0][1:]) for x in rows if x[0][0]==r}
            for edges,t in graphs(r):
                if tuple(sorted(t))!=t or (r==5 and max(t)>2):
                    continue
                choices = [[(s,b) for s,k,b in labels if k==z] if z else [(0,0)]
                           for z in t]
                for h in product(*choices):
                    pay = sum(price(r,t[i],t[j],h[i][0],h[j][0],h[i][1],h[j][1])
                              for i,j in edges)
                    if pay!=(60 if r==5 else 24):
                        continue
                    label = [(s,z,b) for (s,b),z in zip(h,t)]
                    needs = [(r,label[i],label[j]) for i,j in edges]
                    if all(key in corners for key in needs):
                        valid.update(needs)
                        valid.update((r,b,a) for _,a,b in needs)
        drop = {y for x in rows if x[0][0]>=4 and eq.corner(x) not in valid
                for y in eq.objects(x)}
        if not drop:
            break
        rows.difference_update(drop)
        sizes.append(len(rows))
    rows = sorted(rows)+sorted(set(eq.objects(((3,2,3),)+((3,1,0),)*3)))
    assert sizes==[616,268,256] and len(rows)==260
    assert [max(v[i] for z in rows for v in z) for i in range(3)]==[5,3,4]
    print('rows before adding deficits',sizes,'final',len(rows))
    return rows


class Three(Full):
    @cache
    def r(self,x):
        return self.exact(tuple(-self.edge(E(x,i)) for i in range(8)),5)

    @cache
    def bad(self,e,q):
        x,i=e
        k=next(j for j in q[1:] if j!=i)
        failed=[]
        for h in range(8):
            if h in (k,i):
                continue
            y=flip(x,h)
            req=[self.edge(f) for f in es(Q(y,i,k)) if f!=E(y,i)]
            req.extend(self.edge(E(flip(v,k),h)) for v in (x,flip(x,i)))
            failed.append(self.AND([self.o(e,h),-self.AND(req)]))
        return self.OR(failed)


def build(table):
    r=Three()
    r.start(True)
    for x in (0,1):
        for k in range(3,8):
            r.add(r.edge(E(x,k)))
        r.add(-r.edge(E(flip(x,1),6+x)))
        for p in (1,2):
            for k in range(1,6):
                if k!=p:
                    r.add(r.edge(E(flip(x,p),k)))
            for k in (3,4,5):
                r.add(r.edge(E(flip(flip(x,p),k),0)))
    for h in (3,4,5):
        e=(1<<h,0)
        r.add(r.t(e)[0])
        for q in adj(e):
            if not any(i in q[1:] for i in (h,1,2)):
                r.constraints(q,table)
        for x in (1<<h,(1<<h)+1):
            r.paid(x,h)
    r.add(-r.thresholds([r.r(v)[5] for v in range(256)],2)[1])
    return r


def verify(r,exe,generate):
    print('variables',r.n,'clauses',len(r.cls),flush=True)
    f=HERE/'degree-three.drat.gz'
    if generate:
        from pysat.solvers import Solver
        with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True) as s:
            sat=s.solve()
            print('SAT',sat,s.accum_stats(),flush=True)
            assert sat is False
            f.write_bytes(gzip.compress(('\n'.join(s.get_proof())+'\n').encode(),mtime=0))
    with tempfile.TemporaryDirectory() as tmp:
        cnf=Path(tmp)/'input.cnf'
        proof=Path(tmp)/'proof.drat'
        cnf.write_text('p cnf %d %d\n'%(r.n,len(r.cls))+
                       ''.join(' '.join(map(str,c))+' 0\n' for c in r.cls))
        proof.write_bytes(gzip.decompress(f.read_bytes()))
        run=subprocess.run([exe,str(cnf),str(proof)],capture_output=True)
        assert run.returncode==0 and b's VERIFIED' in run.stdout
        print('DRAT verified',f.stat().st_size)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('checker')
    parser.add_argument('--generate',action='store_true')
    args=parser.parse_args()
    faces()
    vertices()
    verify(build(filter_rows()),args.checker,args.generate)
