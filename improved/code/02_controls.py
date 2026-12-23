"""Controls by SOC 2018 code: share of women (CPS), annual mean wage (OEWS May 2024), major occupation.
Writes out/controls.csv. Fill rule of the page: a missing value takes the value of the major occupation.
Switches: --women cps2024 (default) | cps2025    --minemp 50000 (default; 0 = no minimum size)"""
import argparse, glob, gzip, io, os, zipfile
import numpy as np, pandas as pd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); I = os.path.join(R, 'inputs')
A = argparse.ArgumentParser(); A.add_argument('--women', default='cps2024', choices=['cps2024', 'cps2025']); A.add_argument('--minemp', type=float, default=50000)
A.add_argument('--out', default=os.path.join(R, 'out/controls.csv')); a = A.parse_args()
soc = pd.read_csv(os.path.join(R, 'out/measures.csv')).soc2018.tolist()

def opened(f):   # the Census file for January 2024 is a zip archive under a .gz name
    if open(f, 'rb').read(2) == b'PK':
        z = zipfile.ZipFile(f); return io.TextIOWrapper(z.open(z.namelist()[0]), encoding='latin-1')
    return gzip.open(f, 'rt', encoding='latin-1')

# 1. employed people by Census occupation code and sex
yy = a.women[-2:]; cache = os.path.join(R, f'out/employed_by_occ_sex_{a.women}.csv')
if not os.path.exists(cache):
    parts, files = [], sorted(glob.glob(f'{I}/cps/*{yy}pub.dat.gz'))
    for f in files:   # positions of the record layout, 1-based: age 122-123, sex 129-130, PEMLR 180-181, weight 846-855 (4 decimals), occupation 860-863
        d = pd.read_fwf(opened(f), colspecs=[(121, 123), (128, 130), (179, 181), (845, 855), (859, 863)], names=['age', 'sex', 'mlr', 'w', 'occ'], header=None, dtype=str)
        d = d.apply(pd.to_numeric, errors='coerce'); d = d[d.mlr.isin([1, 2]) & (d.age >= 16)]
        print(os.path.basename(f), 'employed, millions', round(d.w.sum() / 1e10, 2), '| no occupation code', int((~(d.occ > 0)).sum()))
        parts.append(d.groupby(['occ', 'sex']).w.sum() / 1e4)
    t = (pd.concat(parts).groupby(level=[0, 1]).sum() / len(files)).unstack('sex').fillna(0); t.columns = ['men', 'women']
    t.to_csv(cache)
t = pd.read_csv(cache).set_index('occ'); t['emp'] = t.men + t.women
print(a.women, 'occupations', len(t), '| employed, millions', round(t.emp.sum() / 1e6, 2), '| share of women', round(t.women.sum() / t.emp.sum(), 4), '| under the minimum size', (t.emp < a.minemp).sum())

# 2. Census code of each SOC 2018 code: the Census list; the more specific pattern wins
c = pd.read_excel(f'{I}/crosswalk/2018-occupation-code-list-and-crosswalk.xlsx', sheet_name='2018 Census Occ Code List', header=None)
c = c.iloc[:, [2, 3]].dropna().astype(str); c.columns = ['cen', 'soc']; c['soc'] = c.soc.str.strip()
c = c[c.cen.str.match(r'^\d{4}$') & c.soc.str.match(r'^\d\d-[\dX]{4}$')]
c['stem'] = c.soc.str.replace(r'[0X]+$', '', regex=True)
def census(s):
    k = c[[s.startswith(q) for q in c.stem]]
    return int(k.loc[k.stem.str.len().idxmax(), 'cen']) if len(k) else np.nan
r = pd.DataFrame({'soc2018': soc}); r['census2018'] = r.soc2018.map(census); r['major'] = r.soc2018.str[:2]
print('SOC codes with no Census code', r[r.census2018.isna()].soc2018.tolist())

# 3. share of women, with the minimum size and the fill
maj = c.assign(occ=c.cen.astype(int), major=c.soc.str[:2]).drop_duplicates('occ').set_index('occ').major
g = t.assign(major=t.index.map(maj)).groupby('major')[['women', 'emp']].sum(); print('employment with no major group, millions', round((t.emp.sum() - g.emp.sum()) / 1e6, 3))
share = (t.women / t.emp).where(t.emp >= a.minemp)
r['women'] = r.census2018.map(share); r['women_filled'] = r.women.isna(); r['women'] = r.women.fillna(r.major.map(g.women / g.emp))

# 4. salary
w = pd.read_csv(f'{I}/oews/national_M2024_dl.csv', dtype=str); w['v'] = pd.to_numeric(w.A_MEAN.str.replace(',', ''), errors='coerce')
det = w[w.O_GROUP == 'detailed'].set_index('OCC_CODE').v; mj = w[w.O_GROUP == 'major']; mj = pd.Series(mj.v.values, index=mj.OCC_CODE.str[:2])
r['salary'] = r.soc2018.map(det); r['salary_filled'] = r.salary.isna(); r['salary'] = r.salary.fillna(r.major.map(mj)); r['log_salary'] = np.log(r.salary)
r.to_csv(a.out, index=False)
print('filled from the major occupation, all codes: women', r.women_filled.sum(), '| salary', r.salary_filled.sum(), '| still missing', r[['women', 'salary']].isna().sum().tolist())
