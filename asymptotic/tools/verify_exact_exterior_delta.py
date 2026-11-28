"""Reconstruct the new local intercept from the previous unmodified certificate."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import os
import shutil
import sys

from exact_five_exterior import exterior


def verify(root):
    base=root/'previous.zip'
    assert sha256(base.read_bytes()).hexdigest()=='d38818acdf55339ec975dd724c90c6fdfec9d15d6ae47f3c0b32935758e58e67'
    delta=json.loads((root/'delta.json').read_text()); S=2**46; D=1680*S
    with TemporaryDirectory(dir='/var/tmp') as tmp:
        tmp=Path(tmp)
        with ZipFile(base) as outer:outer.extractall(tmp/'outer')
        outer=tmp/'outer';sys.path.insert(0,str(outer))
        from verify_deeper_transfer import unpack_parent
        parent=unpack_parent()
        for name in ('verify_face_palette.py','verify_five_layers.cpp','verify_full_four.py'):
            shutil.copyfile(outer/'fast-local'/name,parent/name)
        local=json.loads((outer/'local.json').read_text());basis=json.loads((outer/'basis.json').read_text())
        transfer=json.loads((outer/'transfer.json').read_text());graphs={int(g,16):v for g,v in basis['profiles'].items()}
        assert not any(local.get(k) for k in ('inherited_four','exterior_matching_anchors','lifted_four_threshold','seven_palette'))
        script=parent/'verify_full_four.py';code=script.read_text()
        for old,new in [
            ('    for idx,(g, score, other)',"    output=Path('exact-four.i128').open('wb')\n    for idx,(g, score, other)"),
            ('        if four_prices is not None:',"        output.write(value.to_bytes(16,'little',signed=True))\n        if four_prices is not None:"),
            ('    if only_local_prices:', '    output.close()\n    if only_local_prices:'),
            ('        if matching_budget:\n            import subprocess',"        exterior=check_exterior(peak,outside,chosen)\n        if matching_budget:\n            import subprocess")]:
            assert code.count(old)==1
            code=code.replace(old,new)
        script.write_text(code)
        import verify_full_four as verifier
        def check_exterior(peak,outside,choices):
            table=parent/'exact-four.i128'
            assert sha256(table.read_bytes()).hexdigest()==delta['fee_sha256']
            result=exterior(root,parent/'full_masks.bin',table,sorted(choices),delta['budget'])
            assert result==delta['incidence'] and result['original_sum']==9*peak+outside
            print('PASS exact Q5 exterior incidence bound',result,flush=True)
            return -(-result['exterior_sum']//10)
        verifier.check_exterior=check_exterior
        initial=F(transfer['bound']);t=F(transfer['scale']);B=F(transfer['floor_used']);s=local['slope']
        assert initial==(B+t*F(local['inter'],32*S))/(D-t*s)
        local['inter']=delta['inter'];local['bound']=str((local['T']+F(local['inter'],32*S))/(D-s))
        old_cwd=Path.cwd();os.chdir(parent)
        try:assert verifier.verify_full_four(graphs,local['T'],certificate=local)==F(local['bound'])
        finally:os.chdir(old_cwd)
        final=(B+t*F(local['inter'],32*S))/(D-t*s)
        assert final==F(delta['bound'])<initial
        print('PASS exact new general upper bound',final,flush=True)


if __name__=='__main__':verify(Path(__file__).resolve().parent)
