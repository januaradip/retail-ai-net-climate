"""Additional robustness checks requested in internal review (seed 42, N = 100,000).
(a) classification thresholds 90/10 vs 80/20 vs 95/5;
(b) realisation share: the fraction of each claim that must materialise for a net benefit,
    and P(NB > 0) when the realised share is unknown (uniform 0-1);
(c) a wider evidence deflator for non-field food-waste estimates;
(d) the quantitative set without conference papers.
Results feed Supplementary Table S8."""
import json
import numpy as np
import netbenefit as nb

N = nb.N
CONF = {'68', '71', '64', '11', '20'}          # conference papers among the harmonised estimates
rows = nb.rows


def classify(p, hi, lo):
    return 'beneficial' if p > hi else ('burdening' if p < lo else 'uncertain')


# (a) thresholds
thr = {}
for hi, lo in ((90, 10), (80, 20), (95, 5)):
    for sc in ('pA', 'pB', 'pC'):
        c = [classify(r[sc], hi, lo) for r in rows]
        thr[f'{hi}/{lo} {sc[1]}'] = {k: c.count(k) for k in ('beneficial', 'uncertain', 'burdening')}

# re-simulate benefits and burdens for (b)-(d)
rng = np.random.default_rng(42)
uni = lambda a, b: rng.uniform(a, b, N)
RHO = uni(0.0, 0.30)
SUB = np.random.default_rng(43).uniform(0.5, 1.0, N)   # sell-more substitution share (base case)
real, wide, noconf = [], [], []
for sid, lab, lo, hi, ev, mech, kind, g in nb.S:
    ben = uni(lo, hi) if hi > lo else np.full(N, lo)
    if sid in nb.SELL_MORE: ben = ben * SUB
    bur = nb.stack(kind, nb.GRID[g])
    rb = (1 - RHO) if mech == 'waste' else 1.0
    nonemp = ev == 'sim' or (ev == 'lab' and mech == 'waste')
    # (b) required realisation share and P(NB>0) with an unknown share
    share_req = bur / (ben * rb)
    s = uni(0.0, 1.0)
    real.append(dict(id=sid, label=lab, ev=ev, share_req_p50=round(float(np.median(share_req)) * 100, 1),
                     share_req_p95=round(float(np.percentile(share_req, 95)) * 100, 1),
                     p_unknown_share=round(float((ben * rb * s - bur > 0).mean()) * 100, 1)))
    # (c) wider deflator: non-empirical waste estimates x U(0.25, 1.0); model-based waste estimates x U(0.5, 1.0)
    d = uni(0.25, 1.0) if nonemp else (uni(0.5, 1.0) if (ev == 'model' and mech == 'waste') else 1.0)
    x = ben * d * rb - bur
    wide.append(dict(id=sid, med=float(np.median(x)), p=float((x > 0).mean())))
    # (d) scenario C without conference papers
    if sid not in CONF:
        dc = nb.DEFL['sim'] if nonemp else 1.0
        y = ben * dc * rb - bur
        noconf.append(dict(id=sid, med=float(np.median(y)), p=float((y > 0).mean())))

summ = lambda r: dict(n=len(r), net_pos_median=sum(o['med'] > 0 for o in r), p_gt_90=sum(o['p'] > 0.9 for o in r),
                      p_lt_10=sum(o['p'] < 0.1 for o in r), fails=[o['id'] for o in r if o['med'] <= 0])
out = dict(thresholds=thr, realisation=real,
           realisation_summary=dict(max_share_req_p50=max(r['share_req_p50'] for r in real if r['id'] != '91a'),
                                    n_share_req_below_10=sum(r['share_req_p50'] < 10 for r in real),
                                    n_share_req_below_25=sum(r['share_req_p50'] < 25 for r in real),
                                    n_p_unknown_gt_90=sum(r['p_unknown_share'] > 90 for r in real)),
           wide_deflator=summ(wide), no_conference=summ(noconf))
json.dump(out, open('robustness2_results.json', 'w'), indent=1)
if __name__ == '__main__':
    for k, v in thr.items():
        print(k, v)
    for r in sorted(real, key=lambda r: -r['share_req_p50']):
        print(f"{r['label'][:36]:36s} {r['ev']:5s} share needed P50 {r['share_req_p50']:6.1f}%  P95 {r['share_req_p95']:6.1f}%  P(NB>0 | U(0,1) share) {r['p_unknown_share']:5.1f}%")
    print('summary', out['realisation_summary'])
    print('wide deflator', out['wide_deflator'])
    print('no conference', out['no_conference'])
