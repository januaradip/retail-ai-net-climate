from figstyle import apply_figure_style, set_frame, panel_letter, goodness_arrow, EV_COL, EV_MARK, EV_NAME, BURDEN_COL
import numpy as np, pandas as pd, matplotlib.pyplot as plt
apply_figure_style(sizes=(10, 9, 8))
# Step 1: Supplementary figure: each convertible quantitative study's claimed saving converted to t CO2e per store-year for the 1,500 m2 archetype store with one rule per conversion path (E1 kWh x grid; E2 % x archetype load x grid; W1 % x 87.2 t fresh waste x 1.59 kg CO2e/kg, category factors where one category was reported); markers give the evidence level of the review's four-step ladder, bars the reported range.
# Step 2: The dashed line is the annual ESL system burden of 3.1 t CO2e from the ESL life-cycle study; the fulfilment-centre packaging study is omitted because it is not a store.
# Step 3: Fig. 4a: net benefit = W x r x EF x s - B, with the sell-more substitution share s ~ U(0.5, 1) (seed 43), with W triangular 43.6-87.2-130.8 t, EF triangular 1.0-1.59-2.5 kg CO2e/kg and B lognormal around 3.1 t (sigma 0.17); 100,000 Monte Carlo draws, seed 42.
# Step 4: Line is the median and the band the 5th-95th percentiles; points mark the ESL-only and ESL-with-inventory-data reductions (1.39% and 10.30%).
# Step 5: Fig. 4b: one-at-a-time sensitivity of the ESL break-even r* = B / (W x EF x s) around W 87.2 t, EF 1.59 kg CO2e/kg, B 3.1 t, s 0.75; dark bars the parameter end that raises the threshold, light bars the end that lowers it.
df = pd.read_csv("../data/S5_harmonisation.csv", dtype={"id": str})
for _i, _e in {"24": "model", "14": "model", "7": "model", "31": "model", "120": "model", "20": "model", "6": "lab"}.items(): df.loc[df.id == _i, "ev"] = _e   # ladder after adjudication
f = df[df.mech != "packaging"].copy(); f["grp"] = (f.mech == "energy").astype(int); f = f.sort_values(["grp", "mid"], ascending=[True, False])
sty = {e: dict(marker=EV_MARK[e], color=EV_COL[e], ms=5, mec="none", label=EV_NAME[e]) for e in EV_COL}
f["label"] = f["label"].str.replace("federated FL", "federated forecasting")
# Supplementary figure: harmonised claims by evidence level (formerly panel a of Fig. 4)
fig, a = plt.subplots(figsize=(6.0, 5.8)); fig.subplots_adjust(left=0.47, right=0.97, bottom=0.11, top=0.95)
y = np.arange(len(f))[::-1]; seen = set()
for yi, (_, r) in zip(y, f.iterrows()):
    s = sty[r.ev]
    if r.hi > r.lo: a.plot([r.lo, r.hi], [yi, yi], color=s["color"], lw=2.0, solid_capstyle="round", zorder=1)
    a.plot(r.mid, yi, linestyle="none", zorder=2, label=None if r.ev in seen else s["label"], **{k: v for k, v in s.items() if k != "label"}); seen.add(r.ev)
a.set_yticks(y); a.set_yticklabels(f.label); nw = (f.mech == "waste").sum()
a.axhline(y[nw - 1] - 0.5, color="#cccccc", lw=0.8)
a.text(118, y[1], "food waste", ha="right", va="center", fontsize=8, color="#666666"); a.text(118, y[nw] + 0.1, "energy", ha="right", fontsize=8, color="#666666")
a.axvline(3.1, color=BURDEN_COL, ls="--", lw=1); a.text(5.0, y[0] + 0.75, "ESL burden 3.1 t", color=BURDEN_COL, fontsize=8)
a.set_xlim(0, 120); a.set_ylim(-0.7, len(f) - 0.1); a.set_xlabel("Avoided t CO$_2$e per store-year")
a.legend(loc="lower right", fontsize=8, bbox_to_anchor=(1.0, 0.08))
fig.savefig("figS_harmonised_claims.png"); plt.close(fig)

# Fig. 4: ESL break-even. (a) net benefit against the waste cut; (b) one-at-a-time sensitivity of the break-even cut
rng = np.random.default_rng(42); N = 100_000
Wd = rng.triangular(43.6, 87.2, 130.8, N); EF = rng.triangular(1.0, 1.59, 2.5, N); B = rng.lognormal(np.log(3.1), 0.17, N)
SUB = np.random.default_rng(43).uniform(0.5, 1.0, N)   # sell-more substitution share (base case)
rr = np.linspace(0, 0.12, 121); NB = (Wd[None, :] * rr[:, None] * EF[None, :] * SUB[None, :]) - B[None, :]
p5, p50, p95 = np.percentile(NB, [5, 50, 95], axis=1)
fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.2), gridspec_kw=dict(width_ratios=[0.85, 1.15]))
fig.subplots_adjust(left=0.08, right=0.98, wspace=0.62, bottom=0.17, top=0.92)
a.fill_between(rr * 100, p5, p95, color="#555555", alpha=0.18, lw=0); a.plot(rr * 100, p50, color="#222222", lw=1.8); a.axhline(0, color="black", lw=0.8)
for r0, t, dx, dy, ha in [(0.0139, "ESL only", 0.5, -2.2, "left"), (0.1030, "ESL + inventory\ndata", -0.5, 1.6, "right")]:
    v = np.median(Wd * r0 * EF * SUB - B); a.plot(r0 * 100, v, "o", color="black", ms=4); a.text(r0 * 100 + dx, v + dy, t, fontsize=8, ha=ha)
a.set_xticks([0, 4, 8, 12]); a.set_xlabel("Food-waste reduction (%)"); a.set_ylabel("Net benefit (t CO$_2$e per year)"); panel_letter(a, "a", dx=-0.30)
W0, EF0, B0, SUBC = 87.2, 1.59, 3.1, 0.75
fa = lambda W, EF, B, s=SUBC: B / (W * EF * s) * 100
base = fa(W0, EF0, B0)
par = [("Store fresh-waste mass\n(43.6–130.8 t)", fa(130.8, EF0, B0), fa(43.6, EF0, B0)),
       ("Food-waste emission factor\n(1.0–2.5 kg CO$_2$e/kg)", fa(W0, 2.5, B0), fa(W0, 1.0, B0)),
       ("ESL system burden\n(2.4–4.2 t CO$_2$e/yr)", fa(W0, EF0, 2.4), fa(W0, EF0, 4.2)),
       ("Substitution share s\n(0.5–1)", fa(W0, EF0, B0, 1.0), fa(W0, EF0, B0, 0.5))]
par.sort(key=lambda p: p[2] - p[1])
for i, (lab, lo, hi) in enumerate(par):
    b.barh(i, hi - base, left=base, color="#4d4d4d", height=0.55)
    b.barh(i, lo - base, left=base, color="#bdbdbd", height=0.55)
    b.text(lo - 0.08, i, "%.1f" % lo, va="center", ha="right", fontsize=7); b.text(hi + 0.08, i, "%.1f" % hi, va="center", ha="left", fontsize=7)
b.axvline(base, color="black", lw=0.8); b.set_yticks(range(len(par))); b.set_yticklabels([p[0] for p in par], fontsize=7.5)
b.set_xlim(0.5, 7.2); b.set_xlabel("ESL break-even waste reduction (%)"); b.text(base + 0.05, len(par) - 0.55, "base %.2f%%" % base, fontsize=7)
panel_letter(b, "b", dx=-0.70)
fig.savefig("fig4_esl_breakeven.png"); plt.close(fig)
