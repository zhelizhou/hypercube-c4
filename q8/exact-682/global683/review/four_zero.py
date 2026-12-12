"""Direct local proof of ownership at a zero-cost vertex of degree four."""
import argparse
from functools import cache
from pathlib import Path
import gzip
from itertools import product
import subprocess
import tempfile
from four_links import PAIR, rows, graphs, price, Three, E, Q, adj, es, flip

HERE=Path(__file__).resolve().parent


class Zero(Three):
    @cache
    def strong(self,e):
        return self.AND([self.centre(e)]+[self.OR([-self.z(q),-self.bad(e,q)]) for q in adj(e)])

    def block_failure(self,nonzero=None):
        # A strong owner of T along h has O on (T,h). Test the D condition
        # separately at every actual empty square on T through the origin.
        touched={}
        violations=[]
        for i,j in PAIR:
            q=(0,i,j)
            for T in es(q):
                x,a=T
                k=i if a==j else j
                for h in range(8):
                    if h in (i,j):
                        continue
                    A=E(flip(x,h),a)
                    use=self.AND([self.z(q),self.o(T,h),self.strong(A)])
                    touched.setdefault(T,[]).append(use)
                    if x:
                        violations.append(use)
                        continue
                    flag7=self.AND(self.edge(e) for e in es(Q(A[0],a,k)) if e!=A)
                    right=self.AND([self.tval(T)[2],self.r(flip(x,a))[3],
                                    self.r(1<<k)[3],self.r((1<<a)|(1<<k))[3],flag7]
                                   +[-self.centre(e) for e in es(q)]
                                   +([-nonzero[q]] if nonzero is not None else []))
                    violations.append(self.AND([use,-right]))
        multiple=self.thresholds([self.OR(touched[T]) for T in sorted(touched)],2)[1]
        self.add(multiple,*violations)

    def paid_root(self,waste=0):
        z=[self.z((0,i,j)) for i,j in PAIR]
        for mask,(edges,t) in enumerate(graphs(4)):
            skip=[-a if mask>>k&1 else a for k,a in enumerate(z)]
            for f in product(*(range(3 if u==2 else 1) for u in t)):
                pay=sum(price(4,t[i],t[j],3 if f[i] else 4,3 if f[j] else 4,f[i],f[j])
                        for i,j in edges)
                if pay==24-waste:
                    continue
                assert pay<=24
                self.add(*skip,*[-self.label(0,i,f[i]) for i in range(4) if t[i]==2])


def shared_violation(r):
    failures=[]
    for i,j in PAIR:
        q=(0,i,j)
        # A second four-degree corner cannot be diagonal to the root.
        failures.append(r.AND([r.z(q),-r.r((1<<i)|(1<<j))[3]]))
        for a in (i,j):
            x=1<<a
            e=(0,a)
            required=[r.tval(e)[3],r.bval(e)[2]]
            # In a face containing e, its two side edges have t=1 and b=0.
            # The two non-root-end corners both have degree five.
            k=i if a==j else j
            required.extend((r.r(1<<k)[3],r.r(x^(1<<k))[3]))
            for f in es(q):
                if f!=e:
                    required.extend((r.tval(f)[1],r.bval(f)[0]))
            failures.append(r.AND([r.z(q),r.r(x)[4],-r.AND(required)]))
    r.add(*failures)


def build(shared=False):
    r=Zero()
    for i in range(8):
        r.add((-1 if i<4 else 1)*r.edge((0,i)))
    r.paid_root()
    table=sorted({a[1:]+a[:1] for _,d,_,a in rows() if d==0})
    assert max(k[1] for row in table for k in row)<=3
    assert max(k[2] for row in table for k in row)<=4
    print('zero rows',len(table))
    for i,j in PAIR:
        q=(0,i,j)
        r.allowed(q,table)
        for e in es(q):
            r.add(-r.z(q),-r.centre(e),r.bad(e,q))
    if shared:
        shared_violation(r)
    else:
        r.block_failure()
    return r


def verify(r,checker,generate,filename='four-zero'):
    print('variables',r.n,'clauses',len(r.cls),flush=True)
    dst=HERE/(filename+'.drat.gz')
    if generate:
        from pysat.solvers import Solver
        with Solver(name='cadical195',bootstrap_with=r.cls,with_proof=True) as s:
            sat=s.solve()
            print('SAT',sat,s.accum_stats(),flush=True)
            assert sat is False
            dst.write_bytes(gzip.compress(('\n'.join(s.get_proof())+'\n').encode(),mtime=0))
    with tempfile.TemporaryDirectory() as tmp:
        cnf,drat=Path(tmp)/'in.cnf',Path(tmp)/'proof.drat'
        cnf.write_text('p cnf %d %d\n'%(r.n,len(r.cls))+
                       ''.join(' '.join(map(str,c))+' 0\n' for c in r.cls))
        drat.write_bytes(gzip.decompress(dst.read_bytes()))
        p=subprocess.run([checker,str(cnf),str(drat)],capture_output=True)
        assert p.returncode==0 and b's VERIFIED' in p.stdout
        print('DRAT verified',dst.stat().st_size)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('checker')
    p.add_argument('--generate',action='store_true')
    p.add_argument('--shared',action='store_true')
    args=p.parse_args()
    verify(build(args.shared),args.checker,args.generate,'four-shared' if args.shared else 'four-zero')
