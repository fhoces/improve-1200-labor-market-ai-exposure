"""Compares the rebuilt chain with the authors' published numbers. Writes out/checks.txt."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib; E = importlib.import_module('03_estimate'); R, M, BOOK = E.R, E.M, E.BOOK
L = []
def p(*x): s = ' '.join(str(k) for k in x); print(s); L.append(s)
def v(ok): return 'passed' if ok else 'FAILED'
m = pd.read_csv(f'{R}/out/measures.csv').set_index('soc2018'); s = pd.read_csv(f'{R}/inputs/authors_later/soc_data.csv').set_index('soc2018')
p('C1 the six measures against the authors\' later file, all', len(s), 'codes')
for k in M:
    a, b = m[k].reindex(s.index), s[k]; d = (a - b).abs().max(); same = (a.isna() == b.isna()).all()
    p('  ', k, 'values', b.notna().sum(), 'largest difference %.1e' % d, v(d < 1e-5 and same and len(m) == len(s)))
r2 = json.load(open(f'{R}/out/tier2_results.json')); r1 = json.load(open(f'{R}/out/tier1_results.json'))
n = (len(m.dropna(how='all')), len(m.dropna()), r2['with_controls']['n']); p('C2 occupations with any measure, with all six, after the drop:', n, 'published (867, 779, 778)', v(n == (867, 779, 778)))
d = pd.read_csv(f'{R}/out/tier2_occupations.csv', dtype={'major': str}); w = E.workbook().merge(d, on='soc2018', suffixes=('_a', '')); p('   same 778 codes', v(len(w) == 778 == len(d)), '| dropped by leverage:', r2['largest_hat_values'][0][0])
for k in M + ['score', 'variance']: x = (w[k].astype(float) - w[k + '_a'].astype(float)).abs().max(); p('C3', k, 'against the workbook, largest difference %.1e' % x, v(x < 1e-5))
t = {a: b for a, b in pd.read_excel(BOOK, sheet_name='TA2', skiprows=5).iloc[:, :2].dropna().values}; t['genaiexp_estz_core'] = t.pop('genai_exp_estz_core')
x = max(abs(t[k] - r2['weights'][k]) for k in M); p('C3 weights against Table A2, largest difference %.1e' % x, v(x < 5e-4))
p('C4 slope without controls %.4f, published 0.0547' % r2['no_controls']['b'], v(round(r2['no_controls']['b'], 4) == .0547), '| specification 2 %.4f, published 0.1251' % r2['no_controls']['spec2_b'], v(round(r2['no_controls']['spec2_b'], 4) == .1251))
def fifths(k, sheet, name):
    q = pd.read_excel(BOOK, sheet_name=sheet, skiprows=6, header=None).dropna(how='all'); q = q[pd.to_numeric(q[0], errors='coerce').notna()]
    g = d.groupby(pd.qcut(d[k], 5, labels=False, duplicates='drop'))[['variance', 'score']].mean()
    p(name, '(mean variance, mean score by fifth; ours / published)')
    for i in range(5): p('   fifth', i + 1, '%.3f / %.3f' % (g.variance[i], q[1].iloc[i]), '| %.2f / %.2f' % (g.score[i], q[4].iloc[i]))
    dv = np.abs(g.variance.values - q[1].astype(float).values); ds = np.abs(g.score.values - q[4].astype(float).values); p('   largest gap: variance %.3f, score %.2f' % (dv.max(), ds.max()), v(dv.max() < .0005 and ds.max() < .005))
fifths('women', 'F4', 'C5 women share, Figure 4'); fifths('salary', 'F3', 'C6 salary, Figure 3')
c = r2['with_controls']; p('C7 other numbers of Table A4 (ours, published), for information')
for k, y in [('se', .0088), ('r2', .2357), ('women', -.1211), ('women_se', .0995), ('log_salary', -.0466), ('log_salary_se', .0303), ('spec2_b', .1164), ('spec2_se', .0199), ('spec2_r2', .2061), ('spec2_women', -.0414), ('spec2_women_se', .1123), ('spec2_log_salary', -.0371), ('spec2_log_salary_se', .0345)]: p('  ', k, '%.4f' % c[k], y, '%+.1f percent' % (100 * (c[k] / y - 1)))
for n_, r in (('tier 2, from the source files', r2), ('tier 1, the authors\' scores', r1)):
    b = r['with_controls']['b']; g = b / .0617 - 1; p('MAIN', n_, ': %.4f, published 0.0617, %+.2f percent, rule 4 percent:' % (b, 100 * g), v(abs(g) <= .04 and r['with_controls']['n'] == 778), '| rounds to 0.0617:', round(b, 4) == .0617)
open(f'{R}/out/checks.txt', 'w').write('\n'.join(L) + '\n')
