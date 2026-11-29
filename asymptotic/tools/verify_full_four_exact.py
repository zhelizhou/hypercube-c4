"""Check the joint four-cube and marked-root envelope with exact arithmetic."""
from array import array
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations, repeat
from math import ceil
from pathlib import Path
import json
import sys

from check_incidence import check
from flag_tail import canonical, image, extract, face_positions
from marked_flags import cube3, verify
from verify_fourroots import lookup_faces, packed_positions


def verify_full_four(rec, threshold, include_five=False, certificate=None, local_sink=None,
                     four_prices=None, only_local_prices=False, *, exact_price_sink=None,
                     bound_exterior=None):
    from verify_cross import build, run
    if include_five or certificate is not None:
        receipt = certificate if certificate is not None else json.loads(Path('full_root5_result.json').read_text())
        weights, slope = receipt['weights'], receipt['slope']
        lam, mu = receipt['coeff']
        ks = tuple(receipt.get('ks',(1, 2, 3, 4, 5)))
    else:
        receipt = json.loads(Path('full_root4_result.json').read_text())
        weights, slope = json.loads(Path('full_root4_weights.json').read_text())
        lam, mu = receipt['q4'], 0
        ks = (2, 3, 4)
    assert min(lam,mu) >= 0 and slope == receipt['slope'] and threshold == receipt['T']
    if len(rec)>12 and 5 in ks:
        from check_incidence import direct, relabel
        from flag_tail import pats
        check(rec,tuple(k for k in ks if k!=5))
        for g,s in rec.items():
            o,e=pats({g:s},5);a,c=direct(g,5)
            assert {b:set(v) for b,v in o.items()}==dict(a) and e[g]==c
            relabel.cache_clear()
        print('PASS all five-dimensional root labellings on',len(rec),'graphs',flush=True)
    else:
        check(rec, ks)
    direct_four = {int(b):v for b,v in receipt.get('direct_four', {}).items()}
    assert all(isinstance(v,int) and v>=0 and canonical(4,b)[0]==b for b,v in direct_four.items())
    adjusted = {}
    if direct_four:
        from check_incidence import eid, slots
        face_slots=[]
        for axes in combinations(range(7),4):
            for low in range(128):
                if any(low & (1<<d) for d in axes):continue
                vertices=[low | sum(((x>>i)&1)<<d for i,d in enumerate(axes)) for x in range(16)]
                face_slots.append([eid(7,axes[i],vertices[x]) for i,x in slots(4)])
        assert len(face_slots)==280
        for g,v in rec.items():
            total=sum(direct_four.get(canonical(4,extract(g,positions))[0],0) for positions in face_slots)
            adjusted[g]=v-Fraction(total,280)
    vrec=adjusted if direct_four else rec
    if receipt.get('tree_tail'):
        from tree_tail_credit import measurements,charges
        build('root_path_moments')
        extra=charges(measurements(vrec,'root_path_moments'),receipt['tree_cuts'])
        vrec={g:v-extra[g] for g,v in vrec.items()}
    if 'permitted' in receipt or 'group_charges' in receipt or receipt.get('pair_budget'):
        allowed=set(receipt['permitted']) if 'permitted' in receipt else None
        assert allowed is None or all(isinstance(j,int) and 0<=j<len(weights) for j in allowed)
        price=verify(vrec,threshold,ks,weights,slope,'all',allowed,receipt.get('group_charges'),receipt.get('pair_budget',False),receipt.get('partite',False))
    else:
        price=verify(vrec,threshold,ks,weights,slope,'all')
    cover = {int(b):v for b,v in receipt.get('cover', {}).items()}
    assert all(isinstance(v,int) and v>=0 for v in cover.values())
    for (k,b), value in price.items():
        if k==5:
            summed=sum(cover.get(canonical(4,extract(b,face_positions(5,i,t)))[0],0)
                       for i in range(5) for t in range(2))
            assert summed >= 10*value
    cost1 = [ceil(price.get((1,b),0)) for b in (0,1)]
    cost3 = {
        b: ceil(price.get((3, b), 0) + sum(
            Fraction(n, 6) * price.get((2, c), 0) for c, n in row.items()))
        for b, row in cube3().items()
    }
    by_mask = [cost3.get(canonical(3, g)[0], -1) for g in range(4096)]
    order = packed_positions()
    cost4 = {}
    for b in set(cover) | set(direct_four) | {b for k,b in price if k==4}:
        value = ceil(price.get((4,b),0)) + cover.get(b,0) + direct_four.get(b,0)
        if not value:
            continue
        for perm in permutations(range(4)):
            for shift in range(16):
                g = image(4, b, perm, shift)
                packed = sum(((g >> i) & 1) << j for i, j in enumerate(order))
                assert cost4.get(packed, ceil(value)) == ceil(value)
                cost4[packed] = ceil(value)
    table = Path('scaled_scores.bin')
    digest = '647041cc5386da22b4d65dcee4aa9bab09434699a27906be409257201490c88a'
    if not table.exists() or sha256(table.read_bytes()).hexdigest() != digest:
        build('exact')
        result = json.loads(run('./exact', 'full_masks.bin', 'q128-second.bin',
                                'factors-second.bin', 62, 'cop_terms_general.txt', 'cubic_terms.txt'))
        assert result == json.loads(Path('four-second.json').read_text())
    assert sha256(table.read_bytes()).hexdigest() == digest
    scores, masks = array('q'), array('I')
    assert sys.byteorder == 'little' and (scores.itemsize, masks.itemsize) == (8, 4)
    scores.frombytes(table.read_bytes())
    masks.frombytes(Path('full_masks.bin').read_bytes())
    assert len(scores) == len(masks) == 3212821
    if mu:
        mixed = array('q')
        raw = Path('mixed_unary.bin').read_bytes()
        assert sha256(raw).hexdigest()=='e2076bbbca5e32fbe94fefede97d50654928b7483cb78c0aae8c4a44a4fc2030'
        mixed.frombytes(raw)
        assert len(mixed)==len(masks)
    else:
        mixed=repeat(0)
    primary=receipt.get('primary_four',0);primary_table=None
    blocks=receipt.get('primary_blocks');components=None
    if blocks is not None:
        import subprocess
        from build_primary_components import generate
        assert len(blocks)==7 and all(type(z) is int and z>=0 for z in blocks)
        folder=Path('primary-four')
        (folder/'components.cpp').write_text(generate((folder/'local.cpp').read_text()))
        subprocess.run(['g++','-std=c++20','-O3','components.cpp','-o','components'],cwd=folder,check=True)
        got=json.loads(subprocess.check_output(['./components','../full_masks.bin','q.bin','factors.bin','62',
                      'cop_terms_general.txt','cubic_terms.txt'],cwd=folder,text=True))
        assert got==json.loads((folder/'receipt.json').read_text())
        components=array('q');components.frombytes((folder/'primary-components.bin').read_bytes())
        assert len(components)==7*len(masks)
        print('PASS independent primary root-form and cubic decomposition',flush=True)
    assert isinstance(primary,int) and primary>=0
    if primary:
        import subprocess
        folder=Path('primary-four')
        subprocess.run(['g++','-std=c++20','-O3','local.cpp','-o','local'],cwd=folder,check=True)
        got=json.loads(subprocess.check_output(['./local','../full_masks.bin','q.bin','factors.bin','62',
                        'cop_terms_general.txt','cubic_terms.txt'],cwd=folder,text=True))
        assert got==json.loads((folder/'receipt.json').read_text())
        primary_table=array('q');primary_table.frombytes((folder/'scores.bin').read_bytes())
        assert len(primary_table)==len(masks)
    if 'inherited_four' in receipt:
        assert not primary
        step=receipt['inherited_four'];old=step['receipt'];primary=step['weight']
        assert isinstance(primary,int) and primary>0 and Fraction(old['alpha'])==0
        assert old['T']>=json.loads(Path('gamma-result.json').read_text())['threshold']-1
        primary_table=array('q')
        verify_full_four(rec,old['T'],certificate=old,local_sink=primary_table)
        assert len(primary_table)==len(masks) and sha256(primary_table.tobytes()).hexdigest()==step['table_sha256']
        print('PASS preceding Q4 local score',old['bound'],step['table_sha256'],flush=True)
    faces = lookup_faces(order)
    S = 2**46
    peak = None
    chosen=set(receipt.get('palette',[]));chosen_values={};outside=None
    vertex=None
    if 'vertex_moments' in receipt:
        from vertex_moments import exact_cost
        vertex=exact_cost(receipt['vertex_moments'])
    star=None
    if 'edge_triplets' in receipt:
        from edge_triplets import verify_weights
        edge=receipt['edge_triplets']
        base=edge.get('population_weights',edge['weights'])
        verify_weights(edge['population'],base)
        if 'population_weights' in edge or 'slices' in edge:
            from edge_cubic_slices import combined
            assert combined(edge['population_weights'],edge['slices'])==edge['weights']
        with open('check-edge-weights.bin','wb') as out:array('q',edge['weights']).tofile(out)
        build('edge_triplets')
        run('./edge_triplets','full_masks.bin','check-edge-prices.bin','check-edge-weights.bin')
        star=array('q');star.frombytes(Path('check-edge-prices.bin').read_bytes())
        assert len(star)==len(masks)
    sqprice=None
    if 'square_cuts' in receipt:
        from square_moments import factor_text
        sq=receipt['square_cuts'];terms=sq['terms']
        assert all(len(v)==len(sq['names']) for v,a in terms)
        Path('check-square-weights.txt').write_text(factor_text([v for v,a in terms],[a for v,a in terms]))
        build('square_moments')
        run('./square_moments','full_masks.bin','check-square-prices.bin','check-square-names.bin','check-square-weights.txt')
        names4=array('i');names4.frombytes(Path('check-square-names.bin').read_bytes())
        assert names4.tolist()==sq['names']
        sqprice=array('q');sqprice.frombytes(Path('check-square-prices.bin').read_bytes())
        assert len(sqprice)==len(masks)
    labelled=None
    if 'labelled_square' in receipt:
        from shared_square import exact_table
        if sqprice is None:build('square_moments')
        exact_table('check-labelled-costs.txt',receipt['labelled_square'])
        run('./square_moments','full_masks.bin','check-labelled-prices.bin','check-labelled-keys.bin',
            '--oriented','check-labelled-costs.txt')
        labelled=array('q');labelled.frombytes(Path('check-labelled-prices.bin').read_bytes())
        assert len(labelled)==len(masks)
    corner=None
    if 'corner_pairs' in receipt:
        from corner_cuts import write_table
        write_table('check-corner-table.bin',receipt['corner_pairs'])
        build('corner_pairs')
        run('./corner_pairs','full_masks.bin','check-corner-prices.bin','check-corner-table.bin')
        corner=array('q');corner.frombytes(Path('check-corner-prices.bin').read_bytes())
        assert len(corner)==len(masks)
    tree=None
    if 'tree_cuts' in receipt:
        from tree_four_cuts import write_prices
        write_prices('check-tree-terms.txt',receipt['tree_cuts'])
        build('tree_four')
        run('./tree_four','full_masks.bin','check-tree-prices.bin','check-tree-terms.txt')
        tree=array('q');tree.frombytes(Path('check-tree-prices.bin').read_bytes())
        assert len(tree)==len(masks)
    link=None
    if 'edge_link' in receipt:
        from edge_link_prices import combine_file
        combine_file('check-link-prices.txt',receipt['edge_link'])
        build('edge_link_views');build('edge_link_cost')
        run('./edge_link_views','full_masks.bin','check-link-views.bin','check-link-keys.bin')
        run('./edge_link_cost','check-link-views.bin','check-link-keys.bin','check-link-prices.txt','check-link-cost.bin')
        link=array('q');link.frombytes(Path('check-link-cost.bin').read_bytes())
        assert len(link)==len(masks)
    dc=None
    if 'degree_support' in receipt:
        from degree_support import write_prices
        write_prices('check-degree-prices.txt',receipt['degree_support'])
        build('degree_views');build('degree_support_cost')
        run('./degree_views','full_masks.bin','check-degree-views.bin')
        run('./degree_support_cost','check-degree-views.bin','check-degree-prices.txt','check-degree-cost.bin')
        dc=array('q');dc.frombytes(Path('check-degree-cost.bin').read_bytes())
        assert len(dc)==len(masks)
    assert all(isinstance(i,int) and 0<=i<len(masks) for i in chosen)
    matching_budget=receipt.get('exterior_matching_anchors',0)
    lift7=receipt.get('lifted_four_threshold')
    if matching_budget:
        assert type(matching_budget) is int and 0<matching_budget<len(masks)-len(chosen) and chosen
    if matching_budget or lift7 is not None:
        matching_prices=array('q')
    for idx,(g, score, other) in enumerate(zip(masks, scores, mixed)):
        a, b, c, d = g & 255, (g >> 8) & 255, (g >> 16) & 255, g >> 24
        total = 0
        for x, y, z, w in faces:
            v = by_mask[x[a] | y[b] | z[c] | w[d]]
            assert v >= 0
            total += v
        e = g.bit_count()
        numerator = 4*total + 32*cost4.get(g, 0) + (32-e)*cost1[0] + e*cost1[1]
        if vertex:numerator+=32*vertex(g)
        if star is not None:numerator+=32*star[idx]
        if sqprice is not None:numerator+=32*sqprice[idx]
        if labelled is not None:numerator+=32*labelled[idx]
        if corner is not None:numerator+=32*corner[idx]
        if tree is not None:numerator+=32*tree[idx]
        if dc is not None:numerator+=32*dc[idx]
        if link is not None:numerator+=32*link[idx]
        if primary_table is not None:numerator+=32*(-(-primary*primary_table[idx]//S))-primary*e
        if components is not None:numerator+=32*sum(-(-k*components[7*idx+j]//S) for j,k in enumerate(blocks) if k)
        value = (numerator - (slope + lam + mu)*e)*S + 32*(lam*score + mu*other)
        if exact_price_sink is not None:
            exact_price_sink.write(value.to_bytes(16, 'little', signed=True))
        if four_prices is not None:four_prices.append(-(-value//(32*S)))
        if local_sink is not None:local_sink.append(-(-(32*S*threshold+value)//(32*(1680*S-slope))))
        if matching_budget or lift7 is not None:
            rounded=-(-value//(32*S))
            matching_prices.append(rounded);value=rounded*(32*S)
        if peak is None or value > peak:
            peak = value
        if chosen:
            if idx in chosen:chosen_values[idx]=value
            elif outside is None or outside<value:outside=value
    if only_local_prices:
        assert four_prices is not None and len(four_prices)==len(masks)
        return
    if chosen:
        from verify_face_palette import get_histograms
        nested=receipt.get('six_palette')
        witnesses={}
        native=None
        if Path('verify_five_layers.cpp').is_file():
            build('verify_five_layers')
            native='./verify_five_layers'
        five=get_histograms(masks,chosen,witnesses=witnesses if nested is not None or lift7 is not None else None,
                            **({'native':native} if native else {}))
        assert five and outside is not None
        exterior=-(-(9*peak+outside)//10)
        if bound_exterior is not None:
            exterior = bound_exterior(peak, outside, chosen)
        if matching_budget:
            import subprocess
            with open('matching-check-scores.bin','wb') as o:matching_prices.tofile(o)
            with open('matching-check-palette.bin','wb') as o:array('i',sorted(chosen)).tofile(o)
            build('five_exterior_matching')
            parts=subprocess.check_output(['./five_exterior_matching','full_masks.bin','matching-check-scores.bin',
                'matching-check-palette.bin',str(matching_budget)],text=True).split()
            assert parts[:2]==['exterior','sum'] and parts[3]=='original' and int(parts[4])*(32*S)==9*peak+outside
            exterior=min(exterior,-(-int(parts[2])*(32*S)//10))
            print('PASS incidence-compatible exterior Q5 price',parts[2],'from previous',parts[4],flush=True)
        totals=[sum(chosen_values[i] for i in row) for row in five]
        peak=max(exterior,-(-max(totals)//10))
        print('PASS independent Q5 facet histograms',len(five),'from',len(chosen),'four-cube types',flush=True)
        if nested is not None:
            from verify_face_palette import write_six_seeds,read_six_histograms
            write_six_seeds('check-six-seeds.bin',five,nested,witnesses)
            build('verify_six_palette')
            seventh=receipt.get('seven_palette')
            run('./verify_six_palette','check-six-seeds.bin','check-six-histograms.bin',*(['check-seven-seeds.bin'] if seventh is not None else []))
            selected=set(nested)
            rows=read_six_histograms('check-six-histograms.bin',selected)
            other=max([exterior]+[-(-t//10) for j,t in enumerate(totals,1) if j not in selected])
            ceiling=-(-(11*peak+other)//12)
            peak=max([ceiling]+[-(-sum(totals[j-1] for j in row)//120) for row in rows])
            print('PASS independent Q6 facet histograms',len(rows),'from',len(selected),'five-face profiles',flush=True)
            if seventh is not None:
                from seven_palette import verify_seven_price
                peak=verify_seven_price('check-seven-seeds.bin','check-six-seeds.bin',rows,seventh,totals,ceiling,peak)
        if lift7 is not None:
            from verify_lifted_four import lifted_price
            assert nested is None and not matching_budget
            unit=32*S
            outside_sum=9*max(matching_prices)+outside//unit
            assert all(t%unit==0 for t in totals)
            score=lifted_price(masks,matching_prices,five,[t//unit for t in totals],witnesses,outside_sum,lift7,build,run)
            peak=-(-score*unit//1680)
    assert peak == receipt['inter'] and 1680*S > slope
    bound = (threshold + Fraction(peak, 32*S)) / (1680*S - slope)
    assert bound == Fraction(receipt['bound'])
    print('PASS joint four-cube envelope over', len(masks), 'graphs', bound, float(bound), flush=True)
    return bound
