"""Net-benefit map for the harmonised benefit studies (archetype store, t CO2e per store-year).
Reproduces the ESL break-even of the main text and adds (i) technology-stack burdens for every
harmonised store-level study, (ii) a rebound (displacement) scenario and (iii) an evidence-adjusted
scenario. All parameters are documented in PARAMS and in Supplementary Table S6."""
import csv, json, numpy as np
rng = np.random.default_rng(42); N = 100_000
tri = lambda a, m, b: rng.triangular(a, m, b, N)
uni = lambda a, b: rng.uniform(a, b, N)
GRID = dict(THA=0.55473, USA=0.38378, DEU=0.33638, ITA=0.2814, AUT=0.10348, IDN=0.68025, GLOBAL=0.48)  # kg CO2e/kWh
# --- archetype and ESL (main text) ---
W = tri(43.6, 87.2, 130.8); EF = tri(1.0, 1.59, 2.5)            # t fresh waste; kg CO2e/kg
B_esl = rng.lognormal(np.log(3.1), 0.17, N)                       # t CO2e/yr, Larochelle et al. (2026)
# sell-more substitution share (base case): markdown and dynamic pricing avoid waste by selling more, and the food
# sold displaces production only to the extent that it replaces another purchase; s ~ U(0.5, 1), s = 1 as upper bound
SELL_MORE = {'13', '28', '91a', '91b', '6', '40', '8', '64', '11', '31'}
SUB = np.random.default_rng(43).uniform(0.5, 1.0, N)
rstar1 = B_esl / (W * EF)            # waste cut needed if the food sold displaced production in full (s = 1)
rstar = B_esl / (W * EF * SUB)       # ESL-enabled pricing is a sell-more mechanism: base case
# --- technology stacks (t CO2e per store-year) ---
def stack(kind, grid):
    if kind == 'ESL':
        return B_esl
    if kind == 'IoT':   # monitoring/control: sensor nodes + gateway/industrial PC
        n = uni(20, 100)
        node = n * (tri(0.6, 1.4, 3.2) / 5 + uni(7.04, 7.69) * grid) / 1000          # Pirson & Bol 2021; Lukyanov et al. 2021
        ipc = (uni(112.7, 129.5) / 5 + uni(20, 60) * 8.76 * grid) / 1000              # Zhang et al. 2026; 20-60 W continuous
        return node + ipc
    if kind == 'SW':    # software on existing hardware: share of one 200 W server across 1-10 stores + embodied
        share = 1 / uni(1, 10)
        return share * (0.2 * 8760 * grid + uni(500, 1500) / 4) / 1000
    raise ValueError(kind)
S = [  # id, label, lo, hi, evidence, mechanism, stack, grid
 ('33','Saengsikhiao 2024, chiller REMS',32.09,32.09,'field','energy','IoT','THA'),
 ('32','Thomyapitak 2024, AC REMS',3.04,4.86,'field','energy','IoT','THA'),
 ('68','Kim & Braun 2017, rooftop MPC†',3.18,13.0,'field','energy','IoT','USA'),
 ('71','Nutaro 2015, defrost on demand',3.32,3.32,'lab','energy','SW','USA'),
 ('S1','Maiorino 2022, ANN on/off',1.44,5.88,'lab','energy','SW','ITA'),
 ('24','Haffmans 2024, sensor-bias FTC',1.39,5.70,'model','energy','SW','GLOBAL'),
 ('13','Zhou 2026, clearance pricing',27.78,31.74,'field','waste','SW','GLOBAL'),
 ('28','Sanders 2024, dynamic pricing',29.12,29.12,'model','waste','ESL','GLOBAL'),
 ('91a','Chehrazi 2025, ESL only',1.93,1.93,'model','waste','ESL','GLOBAL'),
 ('91b','Chehrazi 2025, ESL + inventory',14.28,14.28,'model','waste','ESL','GLOBAL'),
 ('14','Yin 2026, censored demand',48.1,48.1,'model','waste','SW','GLOBAL'),
 ('7','Grasmann & Musliu 2026, ML forecast',37.43,37.43,'model','waste','SW','GLOBAL'),
 ('6','Haijema 2026, expiry discount',49.91,49.91,'lab','waste','SW','GLOBAL'),
 ('40','Scholz & Kulko 2022, dynamic pricing',26.34,74.87,'sim','waste','ESL','GLOBAL'),
 ('8','Riesenegger & Hübner 2026, markdown',110.92,110.92,'sim','waste','SW','GLOBAL'),
 ('64','Moustafa 2018, dynamic pricing',69.32,69.32,'sim','waste','ESL','GLOBAL'),
 ('11','Soundaryan 2026, e-cart markdown',48.53,48.53,'sim','waste','ESL','GLOBAL'),
 ('31','Li 2024, vegetable pricing',19.12,19.12,'model','waste','ESL','GLOBAL'),
 ('20','Turazza 2025, federated forecasting',6.93,6.93,'model','waste','SW','GLOBAL'),
]
# allowable-budget only (stack size depends on unit volume not reported)
ALLOW = [('120','Nikolicic 2021, RFID dairy',10.18,'RFID label 9.3-26.6 g CO2e (Chen et al. 2026)',(9.3e-6,26.6e-6)),
         ('99','Kabadurmus 2023, smart packaging',37.43,'extra 0.06 kg CO2e per pack (+59.7% on 0.1 kg; Stramarkou et al. 2022)',(0.0597*0.1e-3,0.0597*0.1e-3))]
# --- evidence gradient from the pricing/markdown cluster (share of archetype fresh waste avoided) ---
FULL = 87.2 * 1.59  # t CO2e if all fresh waste avoided
pct = lambda t: 100 * t / FULL
sim_w = [r[2:4] for r in S if r[4] == 'sim' and r[5] == 'waste']
sim_med = float(np.median([(a + b) / 2 for a, b in sim_w])); field_w = (27.78 + 31.74) / 2
model_w = [r[2:4] for r in S if r[4] == 'model' and r[5] == 'waste' and r[0] != '91a' and r[0] != '91b'] + [(8.105, 8.105)]  # Chehrazi: mean of its two scenarios
model_med = float(np.median([(a + b) / 2 for a, b in model_w]))
lab_w = [r[2:4] for r in S if r[4] == 'lab' and r[5] == 'waste']
DEFL = dict(field=1.0, model=1.0, lab=1.0, sim=field_w / sim_med)  # simulation shrunk to the field level
RHO = uni(0.0, 0.30)   # share of rescued food wasted downstream (mixed evidence: Tsalis 2024; Giordano 2019; van Lin 2020)
rows = []
for sid, lab, lo, hi, ev, mech, kind, g in S:
    ben = uni(lo, hi) if hi > lo else np.full(N, lo)
    bur = stack(kind, GRID[g])
    nb_a = ben - bur
    sub = SUB if sid in SELL_MORE else 1.0
    ben = ben * sub
    rb = (1 - RHO) if mech == 'waste' else 1.0
    nb_b = ben * rb - bur
    d = DEFL['sim'] if (ev == 'sim' or (ev == 'lab' and mech == 'waste')) else 1.0   # non-empirical waste estimates shrunk to the field level
    nb_c = ben * d * rb - bur
    q = lambda x: [round(float(np.percentile(x, p)), 2) for p in (5, 50, 95)]
    rows.append(dict(id=sid, label=lab, ev=ev, mech=mech, sell_more=sid in SELL_MORE, stack=kind, grid=g, benefit=[lo, hi], burden=q(bur),
                     ratio_med=round(float(np.median(ben / bur)), 1),
                     A=q(nb_a), pA=round(float((nb_a > 0).mean()) * 100, 1),
                     B=q(nb_b), pB=round(float((nb_b > 0).mean()) * 100, 1),
                     C=q(nb_c), pC=round(float((nb_c > 0).mean()) * 100, 1)))
allow = [dict(id=i, label=l, benefit=b, unit=u, max_units_million=[round(b / x[1] / 1e6, 2), round(b / x[0] / 1e6, 2)]) for i, l, b, u, x in ALLOW]
out = dict(rstar=[round(float(np.percentile(rstar, p)) * 100, 2) for p in (5, 50, 95)], rstar_s1=[round(float(np.percentile(rstar1, p)) * 100, 2) for p in (5, 50, 95)], sim_median_t=round(sim_med, 1), field_t=round(field_w, 2),
           model_median_t=round(model_med, 2), deflator_sim=round(DEFL['sim'], 3), pct=dict(sim=round(pct(sim_med), 1), model=round(pct(model_med), 1), field=round(pct(field_w), 1), lab=[round(pct((a + b) / 2), 1) for a, b in lab_w]), n=dict(sim=len(sim_w), model=len(model_w), lab=len(lab_w)),
           rows=rows, allow=allow)
json.dump(out, open('netbenefit_results.json', 'w'), indent=1)
with open('netbenefit_results.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['id', 'study', 'evidence', 'mechanism', 'stack', 'grid', 'benefit_lo', 'benefit_hi', 'burden_P5', 'burden_P50', 'burden_P95',
                                   'NB_A_P50', 'P_A', 'NB_B_P50', 'P_B', 'NB_C_P5', 'NB_C_P50', 'NB_C_P95', 'P_C'])
    for r in rows: w.writerow([r['id'], r['label'], r['ev'], r['mech'], r['stack'], r['grid'], *r['benefit'], *r['burden'], r['A'][1], r['pA'], r['B'][1], r['pB'], *r['C'], r['pC']])
if __name__ == '__main__':
    print('r* (%):', out['rstar'], '| sim median', out['sim_median_t'], 'field', out['field_t'], 'model', out['model_median_t'], 'deflator', out['deflator_sim'], out['pct'])
    for r in rows: print(f"{r['label'][:36]:36s} {r['stack']:3s} bur {r['burden'][1]:6.2f} ratio {r['ratio_med']:7.1f}  A {r['A'][1]:7.2f} ({r['pA']:5.1f}%)  B {r['B'][1]:7.2f} ({r['pB']:5.1f}%)  C {r['C'][1]:7.2f} ({r['pC']:5.1f}%)")
    for a in allow: print(a)
# --- additivity check and stack break-even thresholds ---
waste_mids = [(r['benefit'][0] + r['benefit'][1]) / 2 for r in rows if r['mech'] == 'waste' and r['id'] != '91a']
thr = {k: round(float(np.median(stack(k, GRID['GLOBAL' if k != 'IoT' else 'THA']) / (W * EF * (SUB if k == 'ESL' else 1.0)))) * 100, 2) for k in ('SW', 'IoT', 'ESL')}
out.update(waste_claims_n=len(waste_mids), waste_claims_sum=round(sum(waste_mids), 1), waste_ceiling=round(FULL, 1), thresholds_pct=thr)
json.dump(out, open('netbenefit_results.json', 'w'), indent=1)
if __name__ == '__main__':
    print('waste claims', len(waste_mids), 'sum', round(sum(waste_mids), 1), 'vs ceiling', round(FULL, 1), '| break-even % by stack', thr)
