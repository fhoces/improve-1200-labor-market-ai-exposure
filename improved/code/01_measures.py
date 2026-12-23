"""The six exposure measures on SOC 2018 codes, from the files their own authors posted.
Reads inputs/exposure, inputs/crosswalk, inputs/onet. Writes out/measures.csv (one line per SOC 2018 code).
Switch: --multi mean   averages over the linked 2010 codes and leaves codes with no ability data missing
        (a sensitivity; the default, sum with zeros, is what the authors' later file shows)."""
import argparse, io, os, sys, zipfile
import numpy as np, pandas as pd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); I = os.path.join(R, 'inputs')
A = argparse.ArgumentParser(); A.add_argument('--multi', choices=['sum', 'mean'], default='sum'); A.add_argument('--out', default=os.path.join(R, 'out/measures.csv')); a = A.parse_args()

# 1. BLS crosswalk, SOC 2010 to SOC 2018
x = pd.read_excel(f'{I}/crosswalk/soc_2010_to_2018_crosswalk.xlsx', skiprows=8).dropna(how='all')
x = pd.DataFrame({'s10': x['2010 SOC Code'].str.strip(), 's18': x['2018 SOC Code'].str.strip()}).dropna().drop_duplicates()
codes = sorted(x.s18.unique())

# 2. O*NET ability importance, one unit vector per six-digit code
def abilities(rel):
    z = zipfile.ZipFile(f'{I}/onet/db_{rel}_text.zip'); n = [k for k in z.namelist() if k.endswith('/Abilities.txt')][0]
    d = pd.read_csv(io.BytesIO(z.read(n)), sep='\t'); d = d[d['Scale ID'] == 'IM']
    p = d.assign(s=d['O*NET-SOC Code'].str[:7]).pivot_table(index='s', columns='Element ID', values='Data Value', aggfunc='mean').fillna(0)
    return p.div(np.sqrt((p ** 2).sum(axis=1)), axis=0)
o, n = abilities('25_0'), abilities('25_1')
assert list(o.columns) == list(n.columns)
x['sim'] = [float(o.loc[i] @ n.loc[j]) if i in o.index and j in n.index else np.nan for i, j in zip(x.s10, x.s18)]

# 3. measures on SOC 2010 codes: similarity times value, summed over the linked 2010 codes
def carry(v):
    d = x.assign(v=x.s10.map(v)); d['sv'] = d.sim * d.v; g = d.groupby('s18')
    if a.multi == 'mean': return g.sv.mean()
    return g.sv.sum()                                  # missing products count as zero
aioe = pd.read_excel(f'{I}/exposure/AIOE_DataAppendix.xlsx', sheet_name='Appendix A').set_index('SOC Code')['AIOE']
gen = pd.read_csv(f'{I}/exposure/genaiexp_estz_occscores.csv').set_index('soc2010')
m = pd.DataFrame(index=codes)
m['AIOE'] = carry(aioe).where(x.assign(k=x.s10.isin(aioe.index)).groupby('s18').k.any())   # missing when no linked code has a score
m['genaiexp_estz_total'] = carry(gen.genaiexp_estz_total)
m['genaiexp_estz_core'] = carry(gen.genaiexp_estz_core)

# 4. Eloundou and others: mean over the eight-digit occupations
e = pd.read_csv(f'{I}/exposure/occ_level.csv'); e = e.groupby(e['O*NET-SOC Code'].str[:7])[['dv_rating_beta', 'human_rating_beta']].mean()
m['dv_rating_beta'], m['human_rating_beta'] = e.dv_rating_beta, e.human_rating_beta

# 5. Tomlinson and others: a broad code is shared out equally among its detailed codes
t = pd.read_csv(f'{I}/exposure/soc_ai_applicability_scores_2025-08.csv').set_index('SOC Code').ai_applicability_score
v = {}
for c, s in t.items():
    kids = [k for k in codes if k[:6] == c[:6]] if c.endswith('0') else [c]
    for k in kids: v[k] = s / len(kids)
m['ai_applicability_score'] = pd.Series(v)
lost = sorted(set(v) - set(codes))
m = m[['AIOE', 'dv_rating_beta', 'human_rating_beta', 'genaiexp_estz_total', 'genaiexp_estz_core', 'ai_applicability_score']]
m.index.name = 'soc2018'; m.to_csv(a.out)
print('codes', len(m), '| with any measure', m.notna().any(axis=1).sum(), '| with all six', len(m.dropna()))
print('2018 codes fed by several 2010 codes', (x.groupby('s18').size() > 1).sum(), '| no ability data', x.groupby('s18').sim.max().isna().sum(), '| codes of Tomlinson not in SOC 2018 list (dropped)', lost)
