"""Evaluate the exterior facet-incidence relaxation before any fixed-point rounding."""
import argparse
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import subprocess


def exterior(source, masks, table, palette, budget):
    code=(source/'five_exterior_matching.cpp').read_text()
    def replace(old,new):
        nonlocal code
        assert code.count(old)==1
        code=code.replace(old,new)
    replace('using Price=int64_t;', '''using Price=__int128_t;
std::string decimal(Price x){
    if(x==0)return "0";
    bool neg=x<0;if(neg)x=-x;std::string s;
    while(x){s.push_back(char('0'+int(x%10)));x/=10;}
    if(neg)s.push_back('-');std::reverse(s.begin(),s.end());return s;
}''')
    for expr in ('certified','original','cutoff','peak'):
        replace('<<'+expr+'\n' if expr=='cutoff' else '<<'+expr+'<<', '<<decimal('+expr+')\n' if expr=='cutoff' else '<<decimal('+expr+')<<')
    with TemporaryDirectory() as tmp:
        d=Path(tmp); (d/'main.cpp').write_text(code);shutil.copyfile(source/'facet_matching_keys.hpp',d/'facet_matching_keys.hpp')
        with (d/'palette').open('wb') as f:array('i',palette).tofile(f)
        subprocess.run(['g++','-std=c++20','-O3',str(d/'main.cpp'),'-o',str(d/'price')],check=True)
        words=subprocess.check_output([str(d/'price'),str(masks),str(table),str(d/'palette'),str(budget)],text=True).split()
    assert words[:2]==['exterior','sum'] and words[3]=='original' and words[5]=='cutoff' and words[7]=='peak'
    return dict(exterior_sum=int(words[2]),original_sum=int(words[4]),cutoff=int(words[6]),peak=int(words[8]),tested=int(words[-1]),budget=budget)


if __name__=='__main__':
    w=Path(__file__).resolve().parent;p=w/'sub590'
    ap=argparse.ArgumentParser();ap.add_argument('--fee',type=Path);ap.add_argument('--budget',type=int,default=128);args=ap.parse_args()
    receipt=json.loads((p/'wide880A-result.json').read_text()); result=exterior(w,p/'full_masks.bin',args.fee or p/'wide880A-exact-four.i128',receipt['palette'],args.budget)
    print(result,flush=True);(p/f'wide880A-exact-exterior-{args.budget}.json').write_text(json.dumps(result,indent=1))
