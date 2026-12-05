"""Robustness of the net-benefit map (scenario C) to the author-set assumptions.
One-at-a-time stress tests, an all-adverse combination, three store archetypes and a combined
technology stack. Seed 42, N = 100,000. Results feed Table 8 and Supplementary Table S7."""
import json, numpy as np
import netbenefit as nb
N = 100_000
S, GRID = nb.S, nb.GRID
FIELD, SIMMED = nb.field_w, nb.sim_med
BASE = dict(ef_scale=1.0, rho=(0.0, 0.30), defl_sim=FIELD / SIMMED, server_w=200, stores=(1, 10),
            nodes=(20, 100), esl_scale=1.0, grid=None, scale=1.0, stack_all=False, ef_fixed=None, cat_restrict=False, sw_extra_mwh=(0.0, 0.0),
            sub=(0.5, 1.0), cloud_mwh=(0.0, 0.0))

# category shares of archetype fresh waste: fruit & vegetables 85% (Scholz 2013/2015 data); bread is not in the
# archetype inventory; its share is set to 5-20% of fresh waste (assumption)
CAT = {'31': (0.85, 0.85), '28': (0.05, 0.20)}

def run(p, seed=42):
    rng = np.random.default_rng(seed)
    uni = lambda a, b: rng.uniform(a, b, N); tri = lambda a, m, b: rng.triangular(a, m, b, N)
    ef = (np.full(N, p['ef_fixed']) if p['ef_fixed'] else tri(1.0, 1.59, 2.5)) / 1.59 * p['ef_scale']   # relative to the 1.59 used in harmonisation
    esl = rng.lognormal(np.log(3.1), 0.17, N) * p['esl_scale'] * p['scale']
    def stack(kind, g):
        if kind == 'ESL': return esl
        if kind == 'IoT':
            n = uni(*p['nodes']) * p['scale']
            return n * (tri(0.6, 1.4, 3.2) / 5 + uni(7.04, 7.69) * g) / 1000 + (uni(112.7, 129.5) / 5 + uni(20, 60) * 8.76 * g) / 1000
        return (1 / uni(*p['stores'])) * (p['server_w'] / 1000 * 8760 * g + uni(500, 1500) / 4) / 1000 + uni(*p['sw_extra_mwh']) * g
    rho = uni(*p['rho'])
    sub = np.random.default_rng(seed + 1).uniform(*p['sub'], N)   # sell-more substitution share
    out = []
    for sid, lab, lo, hi, ev, mech, kind, g in S:
        gi = GRID[p['grid']] if p['grid'] else GRID[g]
        ben = (uni(lo, hi) if hi > lo else np.full(N, lo)) * (p['defl_sim'] if (ev == 'sim' or (ev == 'lab' and mech == 'waste')) else 1.0)
        if p['cat_restrict'] and sid in CAT: ben = ben * uni(*CAT[sid])          # single-category claim applied to that category's share of fresh waste
        if sid in nb.SELL_MORE: ben = ben * sub
        if mech == 'waste': ben = ben * (1 - rho) * ef * p['scale']   # waste benefit scales with store waste and EF
        bur = sum(stack(k, gi) for k in ('SW', 'IoT', 'ESL')) if p['stack_all'] else stack(kind, gi)
        bur = bur + uni(*p['cloud_mwh']) * gi   # cloud/SaaS and data layer (hosted compute, storage, transfer, POS integration), MWh/yr x t/MWh
        x = ben - bur
        out.append(dict(id=sid, med=float(np.median(x)), p=float((x > 0).mean()), ratio=float(np.median(ben / bur))))
    return out

def summ(r):
    return dict(net_pos_median=sum(o['med'] > 0 for o in r), robust_p95=sum(o['p'] > 0.95 for o in r),
                min_ratio=round(min(o['ratio'] for o in r), 2), fails=[o['id'] for o in r if o['med'] <= 0])

TESTS = [('Base (scenario C)', {}),
 ('Waste emission factor fixed at 1.0 kg CO2e/kg', dict(ef_scale=0.629)),
 ('Waste emission factor 2.5 kg CO2e/kg (FAO global mean)', dict(ef_fixed=2.5)),
 ('Waste emission factor 3.8 kg CO2e/kg (US retail, ReFED)', dict(ef_fixed=3.8)),
 ('Rebound 0-50%', dict(rho=(0.0, 0.5))),
 ('Rebound fixed at 50%', dict(rho=(0.5, 0.5))),
 ('Simulation deflator halved (0.25)', dict(defl_sim=FIELD / SIMMED / 2)),
 ('Server 400 W, not shared', dict(server_w=400, stores=(1, 1.0001))),
 ('IoT 100-300 nodes', dict(nodes=(100, 300))),
 ('ESL burden x1.5', dict(esl_scale=1.5)),
 ('All grids at Indonesia (0.68 kg/kWh)', dict(grid='IDN')),
 ('Small store (0.25x waste and devices)', dict(scale=0.25)),
 ('Hypermarket (3x waste and devices)', dict(scale=3.0)),
 ('Substitution share s = 1 (attributional upper bound)', dict(sub=(1.0, 1.0))),
 ('Substitution share s = 0.25', dict(sub=(0.25, 0.25))),
 ('Single-category claims restricted to their category', dict(cat_restrict=True)),
 ('Software upper bound: 400 W server, not shared, + 1-3 MWh/yr retraining and data', dict(server_w=400, stores=(1, 1.0001), sw_extra_mwh=(1.0, 3.0))),
 ('Cloud/SaaS and data layer, 0.5-5 MWh/yr for every study', dict(cloud_mwh=(0.5, 5.0))),
 ('Full stack SW+IoT+ESL for every study', dict(stack_all=True)),
 ('All adverse combined, own stack', dict(ef_scale=0.629, rho=(0.5, 0.5), sub=(0.25, 0.25), defl_sim=FIELD / SIMMED / 2, server_w=400, stores=(1, 1.0001),
                               nodes=(100, 300), esl_scale=1.5, grid='IDN')),
 ('All adverse combined, full stack', dict(ef_scale=0.629, rho=(0.5, 0.5), sub=(0.25, 0.25), defl_sim=FIELD / SIMMED / 2, server_w=400, stores=(1, 1.0001),
                               nodes=(100, 300), esl_scale=1.5, grid='IDN', stack_all=True)),
 ('All adverse, full stack, small store', dict(ef_scale=0.629, rho=(0.5, 0.5), sub=(0.25, 0.25), defl_sim=FIELD / SIMMED / 2, server_w=400, stores=(1, 1.0001),
                               nodes=(100, 300), esl_scale=1.5, grid='IDN', stack_all=True, scale=0.25))]
res = []
for name, ch in TESTS:
    p = dict(BASE); p.update(ch); s = summ(run(p)); s['test'] = name; res.append(s)
json.dump(res, open('sensitivity_results.json', 'w'), indent=1)
if __name__ == '__main__':
    for s in res: print(f"{s['test'][:44]:44s} netpos {s['net_pos_median']:2d}/19  P>95% {s['robust_p95']:2d}  minratio {s['min_ratio']:6.2f}  fails {s['fails']}")
