"""Second check, by an agent that did not build the chain. Two questions, no change to the main number:
1. what the authors' own file holds where several older occupation codes meet in one new code, and where O*NET has no ability data;
2. how much the 4 percent rule says about the share of women: the main regression with that share shuffled at random.
Writes out/second_check.txt."""
import importlib, os, sys
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); E = importlib.import_module('03_estimate'); R = E.R; I = R + '/inputs'; L = []
def p(*x): s = ' '.join(str(k) for k in x); print(s); L.append(s)
sys.argv = sys.argv[:1] + ['--out', os.devnull]; C = importlib.import_module('01_measures')   # its crosswalk with similarities, x
d = pd.read_csv(R + '/out/tier2_occupations.csv', dtype={'major': str}).set_index('soc2018'); s = pd.read_csv(I + '/authors_later/soc_data.csv').set_index('soc2018').loc[d.index]
src = {'AIOE': C.aioe, 'genaiexp_estz_total': C.gen.genaiexp_estz_total, 'genaiexp_estz_core': C.gen.genaiexp_estz_core}
x = C.x[C.x.s18.isin(d.index)]; linked = x.groupby('s18').size(); parts = {}
for k, v in src.items():
    t = x.assign(v=x.s10.map(v)); t['sv'] = t.sim * t.v; g = t.dropna(subset=['sv']).groupby('s18').sv; parts[k] = g.size()
    m = g.size()[g.size() > 1].index; z = d.index.difference(g.size().index)
    p(k, '| codes with several products', len(m), '| largest difference from the authors: sum %.1e, mean %.2f' % ((g.sum()[m] - s[k][m]).abs().max(), (g.mean()[m] - s[k][m]).abs().max()),
      '| codes with no product', len(z), '| the authors have', sorted(set(s[k][z])), 'there, and a score exists for a linked 2010 code in', int(t[t.s18.isin(z)].groupby('s18').v.apply(lambda q: q.notna().any()).sum()))
added = parts['AIOE'][parts['AIOE'] > 1].index; zero = d.index.difference(parts['AIOE'].index)
assert all(set(parts[k][parts[k] > 1].index) == set(added) and set(d.index.difference(parts[k].index)) == set(zero) for k in src)
assert (len(added), len(zero)) == (16, 28)
p('of', len(d), 'occupations:', (linked > 1).sum(), 'are linked to several 2010 codes;', len(added), 'of them get a sum of several products;', len(zero), 'have zero on the three measures')
p('added up:', ' '.join(added)); p('zero:', ' '.join(zero))
p('mean variance: added up %.2f, all others %.2f; median %.2f and %.2f' % (d.variance[added].mean(), d.variance.drop(added).mean(), d.variance[added].median(), d.variance.drop(added).median()))
rng = np.random.default_rng(1); G = pd.get_dummies(d.major).values.astype(float)
def coef(w): return np.linalg.lstsq(np.column_stack([d.score, w, d.log_salary, G]), d.variance.values, rcond=None)[0][0]
main = coef(d.women.values); assert abs(main - E.regress(d.reset_index())['b']) < 1e-9
b = np.array([coef(rng.permutation(d.women.values)) for _ in range(1000)])
p('share of women shuffled at random, 1000 times: coefficient %.4f to %.4f, median %.4f, within 4 percent of 0.0617 in %.0f percent' % (b.min(), b.max(), np.median(b), 100 * np.mean(np.abs(b / .0617 - 1) <= .04)))
open(R + '/out/second_check.txt', 'w').write('\n'.join(L) + '\n')
