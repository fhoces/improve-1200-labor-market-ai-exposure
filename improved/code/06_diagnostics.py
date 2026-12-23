"""Written AFTER the main number, because checks C5 and C6 fell short. It asks only which reading of the salary and of the
women share gives the authors' averages by fifth (Figures 3 and 4). The coefficient is printed beside each reading for
information. No reading here replaces the main number. Every reading tried is in the output, out/diagnostics.tsv."""
import importlib, os, sys
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); E = importlib.import_module('03_estimate'); R = E.R; I = R + '/inputs'
d = pd.read_csv(R + '/out/tier2_occupations.csv', dtype={'major': str}); rows = []
def target(s):
    q = pd.read_excel(E.BOOK, sheet_name=s, skiprows=6, header=None); q = q[pd.to_numeric(q[0], errors='coerce').notna()]; return q[[1, 4]].astype(float).values
F = {'salary': target('F3'), 'women': target('F4')}
def add(kind, name, v):
    x = d.assign(**{kind: v.values}); x['log_salary'] = np.log(x.salary)
    g = x.groupby(pd.qcut(x[kind], 5, labels=False, duplicates='drop'))[['variance', 'score']].mean().values
    gap = np.abs(g - F[kind]).max(axis=0) if g.shape == (5, 2) else [np.nan] * 2; y = x.dropna(subset=['women', 'salary']); r = E.regress(y)
    rows.append([kind, name, round(gap[0], 4), round(gap[1], 3), r['n'], round(r['b'], 4), round(r['r2'], 4), round(r['women'], 4), round(r['women_se'], 4), round(r['log_salary'], 4), round(r['log_salary_se'], 4)])
w = pd.read_csv(I + '/oews/national_M2024_dl.csv', dtype=str)
for c in ['A_MEAN', 'A_MEDIAN', 'H_MEAN']: w[c + '_n'] = pd.to_numeric(w[c].str.replace(',', ''), errors='coerce')
det = w[w.O_GROUP == 'detailed'].set_index('OCC_CODE'); mj = w[w.O_GROUP == 'major'].set_index('OCC_CODE'); mj.index = mj.index.str[:2]; br = w[w.O_GROUP == 'broad'].set_index('OCC_CODE')
for c in ['A_MEAN', 'A_MEDIAN', 'H_MEAN']:
    raw = d.soc2018.map(det[c + '_n']); m = d.major.map(mj[c + '_n'])
    add('salary', c + ', filled with the major occupation' + (' (main)' if c == 'A_MEAN' else ''), raw.fillna(m))
    add('salary', c + ', filled with the plain mean of the matched occupations of the major group', raw.fillna(raw.groupby(d.major).transform('mean')))
    add('salary', c + ', filled with the median of the matched occupations of the major group', raw.fillna(raw.groupby(d.major).transform('median')))
    b = raw.fillna((d.soc2018.str[:6] + '0').map(br[c + '_n'])); add('salary', c + ', broad code first, then major', b.fillna(m))
    add('salary', c + ', not filled', raw)
t = pd.read_csv(R + '/out/employed_by_occ_sex_cps2024.csv').set_index('occ'); t['emp'] = t.men + t.women
for y in ('cps2024', 'cps2025'):
    f = f'{R}/out/employed_by_occ_sex_{y}.csv'
    if not os.path.exists(f): continue
    t = pd.read_csv(f).set_index('occ'); t['emp'] = t.men + t.women; cen = d.census2018.astype(int)
    size = d.groupby('census2018').soc2018.transform('size'); mshare = pd.read_csv(R + '/out/variants/controls_' + ('nomin' if y == 'cps2024' else y) + '.csv', dtype={'major': str})
    e = t.assign(major=cen.drop_duplicates().set_axis(cen.drop_duplicates()).map(dict(zip(cen, d.major)))); g = e.groupby('major')[['women', 'emp']].sum(); ms = d.major.map(g.women / g.emp)
    for mn in (0, 50000, 75000):
        raw = cen.map((t.women / t.emp).where(t.emp >= mn))
        add('women', f'{y}, minimum {mn}, filled with the major occupation', raw.fillna(ms))
        add('women', f'{y}, minimum {mn}, filled with the plain mean of the group', raw.fillna(raw.groupby(d.major).transform('mean')))
        add('women', f'{y}, minimum {mn}, only one-to-one Census codes, rest filled', raw.where(size == 1).fillna(ms))
add('women', 'major occupation share for all', ms)
# second round, after the first showed that one-to-one codes with CPS 2024 and 50,000 come closest to Figure 4
c = pd.read_excel(I + '/crosswalk/2018-occupation-code-list-and-crosswalk.xlsx', sheet_name='2018 Census Occ Code List', header=None).iloc[:, [2, 3]].dropna().astype(str); listed = set(c[3].str.strip())
t = pd.read_csv(f'{R}/out/employed_by_occ_sex_cps2024.csv').set_index('occ'); t['emp'] = t.men + t.women; cen = d.census2018.astype(int)
g = t.assign(major=t.index.map(dict(zip(cen, d.major)))).groupby('major')[['women', 'emp']].sum(); ms = d.major.map(g.women / g.emp)
raw = cen.map((t.women / t.emp).where(t.emp >= 50000)).where(d.soc2018.isin(listed))
add('women', 'cps2024, minimum 50000, only SOC codes written out in the Census list, rest filled', raw.fillna(ms))
add('women', 'the same, shares rounded to 0.1 percent as in the BLS table', raw.round(3).fillna(ms.round(3)))
print('occupations with their own share in that reading:', int(raw.notna().sum()), 'of', len(d), '| in the main reading:', int((~d.women_filled).sum()))
o = pd.DataFrame(rows, columns=['variable', 'reading', 'gap_variance', 'gap_score', 'n', 'coefficient', 'r2', 'women', 'women_se', 'log_salary', 'log_salary_se']).sort_values(['variable', 'gap_score']); o.to_csv(R + '/out/diagnostics.tsv', sep='\t', index=False); print(o.to_string())
