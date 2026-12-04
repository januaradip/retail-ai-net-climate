from figstyle import apply_figure_style, set_frame, panel_letter, goodness_arrow
import numpy as np, pandas as pd, matplotlib.pyplot as plt
apply_figure_style(sizes=(10, 9, 8))
# Step 1: Panel a: each convertible quantitative study's claimed saving converted to t CO2e per store-year for the 1,500 m2 archetype store with one rule per conversion path (E1 kWh x grid; E2 % x archetype load x grid; W1 % x 87.2 t fresh waste x 1.59 kg CO2e/kg, category factors where one category was reported); markers give the evidence level of the review's four-step ladder, bars the reported range.
# Step 2: The dashed line is the annual ESL system burden of 3.1 t CO2e from the ESL life-cycle study; the fulfilment-centre packaging study is omitted because it is not a store.
# Step 3: Panel b: net benefit = W x r x EF - B, with W triangular 43.6-87.2-130.8 t, EF triangular 1.0-1.59-2.5 kg CO2e/kg and B lognormal around 3.1 t (sigma 0.17); 100,000 Monte Carlo draws, seed 42.
# Step 4: Line is the median and the band the 5th-95th percentiles; points mark the ESL-only and ESL-with-inventory-data reductions (1.39% and 10.30%).
df = pd.read_csv("harmonisation_v2.csv", dtype={"id": str})
for _i, _e in {"24": "model", "14": "model", "7": "model", "31": "model", "120": "model", "20": "model", "6": "lab"}.items(): df.loc[df.id == _i, "ev"] = _e   # ladder after adjudication
df.to_csv("harmonisation_v2.csv", index=False)
f = df[df.mech != "packaging"].copy(); f["grp"] = (f.mech == "energy").astype(int); f = f.sort_values(["grp", "mid"], ascending=[True, False])
sty = {"field": dict(marker="o", color="#2166ac", ms=5, mec="black", label="field"), "model": dict(marker="s", color="#555555", ms=5, mec="none", label="model (real data)"),
       "sim": dict(marker="D", color="#b0b0b0", ms=5, mec="none", label="simulation"), "lab": dict(marker="^", color="#888888", ms=5, mec="none", label="lab or theory")}
fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 5.8), gridspec_kw=dict(width_ratios=[1.25, 1]))
fig.subplots_adjust(left=0.39, right=0.99, wspace=0.42, bottom=0.11, top=0.95)
y = np.arange(len(f))[::-1]; seen = set()
for yi, (_, r) in zip(y, f.iterrows()):
    s = sty[r.ev]
    if r.hi > r.lo: a.plot([r.lo, r.hi], [yi, yi], color=s["color"], lw=2.0, solid_capstyle="round", zorder=1)
    a.plot(r.mid, yi, linestyle="none", zorder=2, label=None if r.ev in seen else s["label"], **{k: v for k, v in s.items() if k != "label"}); seen.add(r.ev)
a.set_yticks(y); a.set_yticklabels(f.label); nw = (f.mech == "waste").sum()
a.axhline(y[nw - 1] - 0.5, color="#cccccc", lw=0.8)
a.text(118, y[1], "food waste", ha="right", va="center", fontsize=8, color="#666666"); a.text(118, y[nw] + 0.1, "energy", ha="right", fontsize=8, color="#666666")
a.axvline(3.1, color="#b2182b", ls="--", lw=1); a.text(5.0, y[0] + 0.75, "ESL burden 3.1 t", color="#b2182b", fontsize=8)
a.set_xlim(0, 120); a.set_ylim(-0.7, len(f) - 0.1); a.set_xlabel("Avoided t CO$_2$e per store-year")
a.legend(loc="lower right", fontsize=8, bbox_to_anchor=(1.0, 0.08)); panel_letter(a, "a", dx=-1.3)
rng = np.random.default_rng(42); N = 100_000
Wd = rng.triangular(43.6, 87.2, 130.8, N); EF = rng.triangular(1.0, 1.59, 2.5, N); B = rng.lognormal(np.log(3.1), 0.17, N)
rr = np.linspace(0, 0.12, 121); NB = (Wd[None, :] * rr[:, None] * EF[None, :]) - B[None, :]
p5, p50, p95 = np.percentile(NB, [5, 50, 95], axis=1)
b.fill_between(rr * 100, p5, p95, color="#2166ac", alpha=0.2, lw=0); b.plot(rr * 100, p50, color="#2166ac", lw=1.8); b.axhline(0, color="black", lw=0.8)
for r0, t, dx, dy, ha in [(0.0139, "ESL only", 0.5, -2.6, "left"), (0.1030, "ESL + inventory\ndata", -0.6, 2.5, "right")]:
    v = np.median(Wd * r0 * EF - B); b.plot(r0 * 100, v, "o", color="black", ms=4); b.text(r0 * 100 + dx, v + dy, t, fontsize=8, ha=ha)
b.set_xticks([0, 4, 8, 12]); b.set_xlabel("Food-waste reduction (%)"); b.set_ylabel("Net benefit (t CO$_2$e per year)"); panel_letter(b, "b")
fig.savefig("fig4_harmonisation_breakeven.png"); plt.close(fig)