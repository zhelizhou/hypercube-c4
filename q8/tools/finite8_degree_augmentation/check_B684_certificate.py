"""Check the exact Q8 separation arithmetic against a Q4 transcript."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('transcript', type=Path)
    args = parser.parse_args()
    folder = args.certificate
    data = json.loads((folder / 'RESULT.json').read_text())
    score = json.loads((folder / 'LOCAL_PRICE_SCORE.json').read_text())
    text = args.transcript.read_text()
    match = re.search(r'EXACT_RAW_MAX\s+(-?\d+)', text)
    if match:
        assert 'LEGAL_MARKED_COMPLETIONS 13150453' in text
        assert 'STATUS COMPLETE_LEGAL_Q4_MAXIMUM' in text
    else:
        match = re.search(r'EXACT_MAX\s+(-?\d+)\s*/\s*64512', text)
        assert match and 'all 13150453 legal marked completions enumerated' in text

    raw_max = int(match.group(1))
    maximum = Fraction(raw_max, int(score['integer_score_positive_denominator']))
    lower, alpha, beta, error = (Fraction(data[key]) for key in (
        'delta_exact', 'alpha_max_exact', 'beta_max_exact', 'uniform_error_exact'))
    upper = maximum + error + alpha + beta
    assert data['valid_inequality_weight_signs'] is True
    assert lower > Fraction(1, 10**4) and upper < Fraction(1, 10**8)
    assert lower > upper

    result = {
        'status': 'PASS',
        'check': 'exact separation arithmetic against the supplied Q4 transcript',
        'delta': str(lower), 'query_max': str(maximum), 'uniform_error': str(error),
        'alpha_max': str(alpha), 'beta_max': str(beta), 'exact_safe_margin': str(lower - upper),
        'oracle_raw_maximum': raw_max,
        'oracle_stdout_sha256': sha256(args.transcript.read_bytes()).hexdigest(),
        'matrix_sha256': sha256((folder / 'oracle_matrices.txt').read_bytes()).hexdigest(),
        'linear_sha256': sha256((folder / 'oracle_linear.txt').read_bytes()).hexdigest(),
    }
    (folder / 'FINAL_CRITERION_CHECK.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
