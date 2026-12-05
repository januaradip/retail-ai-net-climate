"""Sell-more substitution test for the pricing/markdown studies.
Forecasting and replenishment avoid waste by ordering less, so the avoided production is credited in full.
Markdown and dynamic pricing avoid waste by selling more; the food sold avoids production emissions only to the
extent that it replaces a purchase that would otherwise have been made. The substitution share s scales their benefit
(on top of the household displacement of scenario B). Results: number of estimates with P(net > 0) > 90%."""
import json, numpy as np
import netbenefit as nbm
rng = np.random.default_rng(7); N = nbm.N
SELL_MORE = nbm.SELL_MORE
CASES = {'s = 1 (attributional upper bound)': lambda: np.full(N, 1.0), 's ~ U(0.5, 1) (base case)': lambda: rng.uniform(0.5, 1.0, N), 's = 0.5': lambda: np.full(N, 0.5),
         's = 0.25': lambda: np.full(N, 0.25), 's ~ U(0, 1)': lambda: rng.uniform(0.0, 1.0, N)}
res = {}
for name, fs in CASES.items():
    s = fs(); out = []
    for sid, lab, lo, hi, ev, mech, kind, g in nbm.S:
        ben = rng.uniform(lo, hi, N) if hi > lo else np.full(N, lo)
        bur = nbm.stack(kind, nbm.GRID[g])
        rb = (1 - nbm.RHO) if mech == 'waste' else 1.0
        f = s if sid in SELL_MORE else 1.0
        nb = ben * f * rb - bur
        d = nbm.DEFL['sim'] if (ev == 'sim' or (ev == 'lab' and mech == 'waste')) else 1.0
        nbc = ben * d * f * rb - bur
        out.append(dict(id=sid, label=lab, sell_more=sid in SELL_MORE, P=round(float((nb > 0).mean()) * 100, 1), P50=round(float(np.median(nb)), 2),
                        PC=round(float((nbc > 0).mean()) * 100, 1), C50=round(float(np.median(nbc)), 2)))
    nben = sum(o['P'] > 90 for o in out); nbur = sum(o['P'] < 10 for o in out)
    res[name] = dict(beneficial=nben, burdening=nbur, uncertain=len(out) - nben - nbur,
                     C_median_positive=sum(o['C50'] > 0 for o in out), C_P95=sum(o['PC'] > 95 for o in out), rows=out)
json.dump(res, open('substitution_results.json', 'w'), indent=1)
if __name__ == '__main__':
    print('sell-more estimates:', sum(r[0] in SELL_MORE for r in nbm.S))
    for k, v in res.items():
        print(k, 'B:', v['beneficial'], v['uncertain'], v['burdening'], '| C med>0', v['C_median_positive'], 'P>95', v['C_P95'], [(o['label'][:22], o['P']) for o in v['rows'] if o['sell_more'] and o['P'] <= 90])
