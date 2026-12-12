"""Small-cost four-degree links when all degrees are 4,5,6."""
from collections import Counter,defaultdict
from itertools import product,permutations,combinations
from degree_three import graphs, price, Three, E, Q, adj, es, flip


PAIR=list(combinations(range(4),2))


def coded(h,p,edges):
    return tuple(h[i] for i in p)+tuple(tuple(sorted((p[i],p[j]))) in edges for i,j in PAIR)


def masks():
    for mask,(edges,t) in enumerate(graphs(4)):
        if tuple(sorted(t))!=t:
            continue
        perms=[p for p in permutations(range(4)) if tuple(t[i] for i in p)==t]
        key=coded(t,range(4),edges)
        if any(coded(t,p,edges)<key for p in perms):
            continue
        yield mask,edges,t,[p for p in perms if coded(t,p,edges)==key]


def rows():
    # A row is (r,t_in,b_in) in cyclic order. Prices below use 1/6 share.
    for r in product((4,),range(2,5),range(2,5),range(2,5)):
        for t in product(*(range(1,min(r[i],r[(i+1)%4])) for i in range(4))):
            f=max(0,11-sum(r)+sum(t)-min(t))
            for b in product(*(range(min(9-max(r[i],r[(i+1)%4]),8-t[i])) for i in range(4))):
                if sum(b)<f:
                    continue
                p=sum(price(r[i],t[i-1],t[i],r[i-1],r[(i+1)%4],b[i-1],b[i]) for i in range(4))
                n=sum(t[i]==2 and b[i]==3 and r[i]==r[(i+1)%4]==3 for i in range(4))
                d=p+sum(12*x//y for x,y in zip(b,t))-24+6*n*(-1 if f<sum(b) else 1)
                assert d>=0
                key=((r[1],t[0],b[0]),(r[3],t[3],b[3]))
                row=tuple((r[i],t[i-1],b[i-1]) for i in range(4))
                yield key,d,r.count(4),row


def classify():
    local={}
    share={}
    zero=defaultdict(list)
    for key,d,n,row in rows():
        local[key]=min(local.get(key,13),d)
        share[key]=min(share.get(key,145),12*d//n)
        if d==0:
            zero[key].append(row)
    costs=Counter()
    types=[]
    near=Counter()
    spent=Counter()
    for mask,edges,t,perms in masks():
        choices=[[(r,k,b) for r in range(k+1,5) for b in range(min(5,8-k))] if k else [(0,0,0)] for k in t]
        for h in product(*choices):
            if any(tuple(h[i] for i in p)<h for p in perms):
                continue
            keys=[(h[i],h[j]) for i,j in edges]
            V=24-sum(price(4,t[x],t[y],h[x][0],h[y][0],h[x][2],h[y][2]) for x,y in edges)
            A=V+sum(local.get(k,13) for k in keys)
            Z=12*V+sum(share.get(k,145) for k in keys)
            if A<=12:
                costs[A]+=1
                near[mask,A]+=1
            if Z<=144:
                spent[Z]+=1
            if not A:
                types.append((mask,h))
    print('cost <=2 in sixths',sorted(costs.items()))
    print('split cost <=2 in units 1/72',sorted(spent.items()))
    print('zero types',len(types),'by mask',sorted(Counter(k for k,h in types).items()))
    print('near-zero by mask',sorted(near.items()))
    return types,zero


def local_test(mask,h,zero):
    r=Three()
    for i in range(8):
        r.add((1 if i>=4 else -1)*r.edge((0,i)))
    for i,(s,t,b) in enumerate(h):
        e=(0,i)
        if t:
            r.add(r.r(1<<i)[s])
            r.add(r.bval(e)[b])
        else:
            r.add(*r.r(1<<i)[2:5])
    for k,(i,j) in enumerate(PAIR):
        q=(0,i,j)
        r.add((1 if mask>>k&1 else -1)*r.z(q))
        if not (mask>>k&1):
            continue
        # Patch.allowed starts at vertex i (the row originally starts at 0).
        r.allowed(q,[y[1:]+y[:1] for y in zero[h[i],h[j]]])
        for e in es(q):
            r.add(-r.centre(e),r.bad(e,q))
    return r


if __name__=='__main__':
    import sys
    types,zero=classify()
    for idx,(mask,h) in enumerate(types):
        if '--probe' in sys.argv:
            from pysat.solvers import Solver
            r=local_test(mask,h,zero)
            with Solver(name='cadical195',bootstrap_with=r.cls) as s:
                s.conf_budget(5000)
                ok=s.solve_limited()
                print(idx,mask,h,ok,s.accum_stats()['conflicts'],flush=True)
        else:
            print(idx,mask,h)
