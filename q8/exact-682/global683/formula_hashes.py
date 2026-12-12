"""Optional diagnostic. Rebuild the 41 terminal DIMACS inputs without a SAT solver."""
from check_final import expected, replay
import hashlib
import multiprocessing
import sys
import os
from pathlib import Path

def digest(key):
    if key.startswith("E"):
        from edge_far import extra as build
    elif key.startswith("U"):
        from near_corner import extra as build
    elif key.startswith("Z"):
        from supplement import extra as build
    else:
        from share_check import formula as build
    r=build(key)
    h=hashlib.sha256()
    h.update(f'p cnf {r.n} {len(r.cls)}\n'.encode('ascii'))
    for c in r.cls:
        h.update((' '.join(map(str,c))+' 0\n').encode('ascii'))
    return f'{key}\t{r.n}\t{len(r.cls)}\t{h.hexdigest()}'

def main():
    # Use the same working directory as the proof scripts, including their review imports.
    os.chdir(Path(__file__).resolve().parent)
    keys=sorted(replay())
    assert keys==sorted(expected()) and len(keys)==41
    if sys.argv[1:]:
        assert set(sys.argv[1:])<=set(keys)
        keys=sys.argv[1:]
    print('key\tvariables\tclauses\tsha256',flush=True)
    with multiprocessing.get_context('fork').Pool(min(3,len(keys)),maxtasksperchild=1)as pool:
        for row in pool.imap(digest,keys,chunksize=1):
            print(row,flush=True)
if __name__=='__main__':
    main()
