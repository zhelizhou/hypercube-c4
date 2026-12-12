"""Reconstruct the witness from a 256-bit potential, bit 0 at the right."""
from pathlib import Path

P = 0xb03b3e56c1a95e45e61a5454abc4c4ad99b6a15ea1c0b69b2be3a9ca4a565eb6

def present(x,i):
    assert 0<=x<256 and not x>>i&1
    y=x+(1<<i)
    return ((P>>x) ^ (P>>y) ^ (x & ((1<<i)-1)).bit_count()) & 1

def check():
    edges=set()
    counts=[]
    for i in range(8):
        group={(x,x+(1<<i)) for x in range(256) if not x>>i&1 and present(x,i)}
        counts.append(len(group))
        edges.update(group)
    path=Path(__file__).resolve().parent.parent/'v2_diagnosis/control682.edges'
    assert sorted(edges)==sorted(tuple(map(int,row.split())) for row in path.read_text().splitlines())
    assert counts==[82,86,82,86,88,84,86,88] and len(edges)==sum(counts)==682
    print('potential matches edge list',counts,'total',sum(counts))
if __name__=='__main__':check()
