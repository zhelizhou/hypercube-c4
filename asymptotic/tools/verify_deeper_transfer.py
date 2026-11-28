"""Verify a seven-face threshold and its repriced rooted inequality using integers."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations
from math import comb
from pathlib import Path
from zipfile import ZipFile
import argparse
import json
import shutil
import sys

S = 2**46
D = 1680*S
ROOT = Path(__file__).resolve().parent
PARENT_SHA = '91256d36e67fda027ecac014a3f1006fa352300fbe3e0b5f0a493633e57ec3dd'

def rooted_kernel(source, weights, obtain):
    result = []
    used = 0
    for k in range(1,6):
        seen = set()
        for g in sorted(source, key=lambda x:(x.bit_count(),x)):
            for base, letters in obtain(g,k):
                key = (base,letters)
                if len(set(letters)) != 7-k or key in seen:
                    continue
                seen.add(key)
                if weights[used]:
                    result.append([k,base,[list(a) for a in letters],weights[used]])
                used += 1
    assert used == len(weights) and all(type(v) is int and v>=0 for v in weights)
    return result

@lru_cache(None)
def slots(n):
    return [(j,v) for j in range(n) for v in range(1<<n) if not (v>>j)&1]

def edge(n,j,x):
    return (j<<(n-1))+(x%2**j)+((x>>(j+1))<<j)

def read_at(g,indices):
    return sum(((g>>a)&1)<<i for i,a in enumerate(indices))

@lru_cache(None)
def inverse_actions(k):
    # Positions in the input occupied by each vertex and each edge of a labelled root.
    result = []
    for p in permutations(range(k)):
        linear = [sum(((v>>i)&1)<<p[i] for i in range(k)) for v in range(1<<k)]
        for origin in range(1<<k):
            vertices = [v^origin for v in linear]
            edges = [edge(k,p[i],vertices[x]) for i,x in slots(k)]
            result.append((vertices,edges))
    return result

@lru_cache(None)
def face_slots(k):
    result=[]
    for free in combinations(range(7),k):
        fixed=[j for j in range(7) if j not in free]
        for origin in range(128):
            if any(origin&(1<<j) for j in free):
                continue
            vertices=[origin^sum(((v>>i)&1)<<a for i,a in enumerate(free)) for v in range(1<<k)]
            same=lambda shift:[edge(7,free[i],vertices[v]^shift) for i,v in slots(k)]
            extensions=[([edge(7,j,x) for x in vertices],same(1<<j)) for j in fixed]
            result.append((same(0),extensions))
    assert len(result)==comb(7,k)*2**(7-k)
    return result

def direct_charges(graphs,kernel,direct,checkpoint=None):
    # Enumerate every labelling of each charged canonical base once. Uncharged roots cost zero.
    graphs=list(graphs)
    result={g:F(0) for g in graphs}
    for k in range(1,6):
        letter_costs=defaultdict(dict)
        for dim,base,letters,weight in kernel:
            if dim==k:
                key=tuple(tuple(a) for a in letters)
                assert weight>0 and key not in letter_costs[base]
                letter_costs[base][key]=weight
        bases=set(letter_costs) | (set(direct) if k==4 else set())
        actions=inverse_actions(k)
        original={}
        for base in bases:
            active=[i for i in range(len(slots(k))) if (base>>i)&1]
            for j,(_,indices) in enumerate(actions):
                raw=sum(1<<indices[i] for i in active)
                b,ways=original.setdefault(raw,(base,[]))
                assert b==base
                ways.append(j)
        cached={}
        for g in graphs:
            total=0
            for inside,extensions in face_slots(k):
                raw=read_at(g,inside)
                if raw not in original:
                    continue
                base,ways=original[raw]
                if k==4:
                    total+=direct.get(base,0)
                if base not in letter_costs:
                    continue
                letters=tuple(sorted((read_at(g,m),read_at(g,o)) for m,o in extensions))
                if len(set(letters))!=len(letters):
                    continue
                ck=(raw,letters)
                if ck not in cached:
                    images=[]
                    for j in ways:
                        verts,edges=actions[j]
                        images.append(tuple(sorted((read_at(m,verts),read_at(o,edges)) for m,o in letters)))
                    cached[ck]=letter_costs[base].get(min(images),0)
                total+=cached[ck]
            result[g]+=F(total,len(face_slots(k)))
        print('directly counted all roots of dimension',k,'on',len(graphs),'graphs',flush=True)
        if checkpoint:checkpoint(k,result)
    return result

def unpack_parent():
    zipped=ROOT/'parent.zip'
    with zipped.open('rb') as stream:
        from hashlib import file_digest
        assert file_digest(stream,'sha256').hexdigest()==PARENT_SHA
    parent=ROOT/'parent'
    with ZipFile(zipped) as archive:
        archive.extractall(parent)
    sys.path.insert(0,str(parent))
    return parent

def verify_receipt(frontier,transfer,charges,parentdata):
    high={int(g,16):v for g,v in frontier['profiles'].items()}
    scores={int(g,16):v for g,v in transfer['scores'].items()}
    assert {g:v for g,v in scores.items() if v>=frontier['threshold']}==high
    assert set(scores)==set(charges)
    assert {hex(g):str(v) for g,v in charges.items()}==transfer['penalties']
    t=F(transfer['scale']);cap=F(transfer['floor_used'])
    assert t>=0 and cap>=frontier['threshold']-1 and min(charges.values())>=0
    assert all(v<=cap+t*charges[g] for g,v in scores.items())
    s=parentdata['slope'];I=parentdata['inter']
    assert D-t*s>0 and parentdata.get('tree_tail',False) is False
    bound=(cap+t*F(I,32*S))/(D-t*s)
    assert bound==F(transfer['bound'])
    assert F(parentdata['bound'])==(parentdata['T']+F(I,32*S))/(D-s)
    print('PASS general asymptotic upper bound',bound,float(bound),flush=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',nargs='?',choices=['flags','tail','seven','all'],default='flags')
    parser.add_argument('--python-five',action='store_true')
    args=parser.parse_args()
    parent=unpack_parent()
    if (ROOT/'fast-local').is_dir() and not args.python_five:
        for name in ('verify_full_four.py','verify_face_palette.py','verify_five_layers.cpp'):
            shutil.copyfile(ROOT/'fast-local'/name,parent/name)
    from root_patterns7 import pats
    import verify_gamma as vg
    frontier=json.loads((ROOT/'frontier.json').read_text())
    transfer=json.loads((ROOT/'transfer.json').read_text())
    custom=(ROOT/'local.json').exists()
    if custom:
        local=json.loads((ROOT/'local.json').read_text())
        graphs={int(g,16):v for g,v in json.loads((ROOT/'basis.json').read_text())['profiles'].items()}
        assert F(local['alpha'])==0 and local['T']>=frontier['threshold']-1
    else:
        local=json.loads((parent/'gamma-root5.json').read_text())
        basis=json.loads((parent/'gamma-pricing-profiles.json').read_text())
        graphs={int(g,16):v for g,_,v in basis}
    assert frontier['threshold']==590880*D//10**6 and local['ks']==[1,2,3,4,5]
    if args.mode=='all':
        vg.four();vg.five_six()
    if args.mode in ('tail','seven','all'):
        vg.T=frontier['threshold']
        vg.receipt=dict(vg.receipt,threshold=vg.T,profiles=frontier['profiles'])
        if args.mode=='tail':
            vg.tail(str(ROOT/'initial.bin'),'cert-oracle.bin')
        else:
            six='run-six.bin' if args.mode=='all' else 'cert-six.bin'
            oracle='run-oracle.bin' if args.mode=='all' else 'cert-oracle.bin'
            vg.verify_six(six,'run-weights.bin')
            vg.gather(six,'run-weights.bin',oracle);vg.tail('run-initial.bin',oracle)
        vg.receipt=json.loads((parent/'gamma-result.json').read_text())
        vg.T=vg.receipt['threshold']
    if custom:
        from verify_full_four import verify_full_four
        assert verify_full_four(graphs,local['T'],certificate=local)==F(local['bound'])
    else:
        assert vg.price()==F(local['bound'])
    kernel=rooted_kernel(graphs,local['weights'],lambda g,k:pats({g:0},k)[1][g])
    assert kernel==json.loads((ROOT/'kernel.json').read_text())
    fees=direct_charges([int(g,16) for g in transfer['scores']],kernel,{int(b):w for b,w in local['direct_four'].items()})
    verify_receipt(frontier,transfer,fees,local)

if __name__=='__main__':
    main()
