"""Combined score, variance across measures, dropped occupation, regressions.
Tier 2 (default): out/measures.csv + out/controls.csv, everything from public source files.
Tier 1 (--scores workbook): the authors' published z-scores, score and variance (sheets FA4 and F1) + the same controls."""
import argparse, json, os
import numpy as np, pandas as pd, statsmodels.formula.api as smf
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
M = ['AIOE', 'dv_rating_beta', 'human_rating_beta', 'genaiexp_estz_total', 'genaiexp_estz_core', 'ai_applicability_score']
BOOK = os.path.join(R, 'inputs/authors/TBL-Data-AI-Exposure-What-do-we-know-202602-Updated.xlsx')

def score(m):
    """z-scores on the fully covered occupations (population sd), first principal component, variance (divisor n-1)."""
    m = m.dropna(subset=M).copy(); z = (m[M] - m[M].mean()) / m[M].std(ddof=0)
    w = np.linalg.eigh(np.cov(z.T.values))[1][:, -1]; w = w * np.sign(w.sum())
    d = z.copy(); d['score'] = z.values @ w; d['variance'] = z.var(axis=1, ddof=1)
    d['variance_excl'] = z.drop(columns='dv_rating_beta').var(axis=1, ddof=1); d.insert(0, 'soc2018', m.soc2018.values)
    return d, dict(zip(M, w))

def drop_leverage(d):
    """the page drops one occupation 'with significant leverage': here the largest hat value of variance on score"""
    h = smf.ols('variance ~ score', d).fit().get_influence().hat_matrix_diag
    top = pd.DataFrame({'soc2018': d.soc2018, 'hat': h}).sort_values('hat', ascending=False)
    return d[d.soc2018 != top.soc2018.iloc[0]], top.head(3).values.tolist()

def regress(d, controls=' + women + log_salary + C(major)', **k):
    a = smf.ols('variance ~ score' + controls, d).fit(**k); b = smf.ols('variance_excl ~ dv_rating_beta' + controls, d).fit(**k)
    r = {'n': int(a.nobs), 'b': a.params['score'], 'se': a.bse['score'], 'r2': a.rsquared, 'spec2_b': b.params['dv_rating_beta'], 'spec2_se': b.bse['dv_rating_beta'], 'spec2_r2': b.rsquared}
    for v in ('women', 'log_salary'):
        if v in a.params: r[v], r[v + '_se'], r['spec2_' + v], r['spec2_' + v + '_se'] = a.params[v], a.bse[v], b.params[v], b.bse[v]
    return r

def workbook():
    z = pd.read_excel(BOOK, sheet_name='FA4', skiprows=5).iloc[:, :7]; z.columns = ['soc2018'] + M; z = z.dropna()
    f = pd.read_excel(BOOK, sheet_name='F1', skiprows=5).iloc[:, :4]; f.columns = ['soc2018', 'title', 'score', 'variance']; f = f.dropna(subset=['soc2018'])
    d = z.merge(f, on='soc2018', validate='1:1'); d['variance_excl'] = d[M].drop(columns='dv_rating_beta').astype(float).var(axis=1, ddof=1)
    return d

if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('--scores', default='sources', choices=['sources', 'workbook']); a = A.parse_args()
    c = pd.read_csv(os.path.join(R, 'out/controls.csv'), dtype={'major': str}); out = {'scores': a.scores}
    if a.scores == 'sources':
        d, w = score(pd.read_csv(os.path.join(R, 'out/measures.csv'))); out['with_all_six'] = len(d); out['weights'] = w
        d, top = drop_leverage(d); out['largest_hat_values'] = top
    else: d = workbook()
    d = d.merge(c, on='soc2018', how='left', validate='1:1'); assert d[['women', 'log_salary', 'score', 'variance']].notna().all().all()
    out['no_controls'] = regress(d, ''); out['with_controls'] = regress(d)
    t = 'tier2' if a.scores == 'sources' else 'tier1'
    d.to_csv(os.path.join(R, f'out/{t}_occupations.csv'), index=False); json.dump(out, open(os.path.join(R, f'out/{t}_results.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))
