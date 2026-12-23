"""Variants named in writing before the first estimate. None replaces the main number. Writes out/sensitivity.tsv."""
import importlib, os, subprocess, sys
import pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); E = importlib.import_module('03_estimate'); R = E.R; T = os.path.join(R, 'out/variants'); os.makedirs(T, exist_ok=True)
def run(s, *a): subprocess.run([sys.executable, os.path.join(H, s), *a], check=True, stdout=subprocess.DEVNULL)
def controls(n, *a): f = f'{T}/controls_{n}.csv'; run('02_controls.py', '--out', f, *a); return pd.read_csv(f, dtype={'major': str})
base, _ = E.drop_leverage(E.score(pd.read_csv(f'{R}/out/measures.csv'))[0]); main = pd.read_csv(f'{R}/out/controls.csv', dtype={'major': str}); rows = []
def add(n, d, c=main, f=' + women + log_salary + C(major)', **k):
    r = E.regress(d.merge(c, on='soc2018', validate='1:1'), f, **k); rows.append([n, r['n'], round(r['b'], 4), round(r['se'], 4), round(r['r2'], 4), '%+.1f' % (100 * (r['b'] / .0617 - 1)), round(r.get('women', float('nan')), 4), round(r.get('women_se', float('nan')), 4), round(r['spec2_b'], 4)])
add('main', base)
add('no minimum size for the women share', base, controls('nomin', '--minemp', '0'))
add('CPS 2025, eleven months', base, controls('cps2025', '--women', 'cps2025'))
add('without the women share', base, f=' + log_salary + C(major)'); add('without salary', base, f=' + women + C(major)')
add('without major occupation', base, f=' + women + log_salary'); add('major occupation only', base, f=' + C(major)'); add('no controls', base, f='')
add('robust standard errors (HC1)', base, cov_type='HC1')
add('the dropped occupation kept', E.score(pd.read_csv(f'{R}/out/measures.csv'))[0])
run('01_measures.py', '--multi', 'mean', '--out', f'{T}/measures_mean.csv'); a = E.score(pd.read_csv(f'{T}/measures_mean.csv'))[0]
add('crosswalk by mean, no zeros, nothing dropped', a); b, top = E.drop_leverage(a); print('largest leverage in the mean variant', top[:2])
add('the same, on the occupations also in the main sample', a[a.soc2018.isin(base.soc2018)])
d = pd.DataFrame(rows, columns=['variant', 'n', 'coefficient', 'se', 'r2', 'percent_from_0.0617', 'women', 'women_se', 'spec2']); d.to_csv(f'{R}/out/sensitivity.tsv', sep='\t', index=False); print(d.to_string())
