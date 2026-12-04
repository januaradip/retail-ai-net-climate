from figstyle import apply_figure_style, set_frame, panel_letter, goodness_arrow
import numpy as np, matplotlib.pyplot as plt
apply_figure_style()
# Step 1: Panel a: one-at-a-time sensitivity of the ESL break-even food-waste reduction r* = B / (W x EF) around the base case (W 87.2 t, EF 1.59 kg CO2e/kg, B 3.1 t CO2e/yr), each parameter moved to the ends of its range (W 43.6-130.8 t, EF 1.0-2.5, B 2.4-4.2 t).
# Step 2: Panel b: break-even reduction for eight always-on camera streams, annual burden = power x 8,760 h x grid intensity + embodied emissions over five years (edge camera measured on a MaixCAM 2 at 1.667 W (YOLO11n detection + ByteTrack, 15 fps; edge_power/), 3.8-29.8 kg embodied; GPU: measured T4 energy of 2.32-2.34 J per frame for the full CARR pipeline, 8 x 15 fps on nine boards (one serial pipeline instance per board, 13.3 frames/s each) or, as a lower bound, three boards at the T4 rated maximum of 70 W; each board with a 50.9 kg PC), divided by W x EF at the base case.
# Step 2b: Dashed line: the same detection and tracking on the T4 (three runs, 33.74 W at 50.4 frames/s), eight streams on three boards, each with a 50.9 kg PC.
# Step 3: Shaded band for the edge camera spans its embodied-emission range; vertical lines mark the Austrian and Indonesian 2024 grid intensities.
W, EF, B = 87.2, 1.59, 3.1
f = lambda W, EF, B: B / (W * EF) * 100
base = f(W, EF, B)
par = [("Store fresh-waste mass\n(43.6–130.8 t)", f(130.8, EF, B), f(43.6, EF, B)),
       ("Food-waste emission factor\n(1.0–2.5 kg CO$_2$e/kg)", f(W, 2.5, B), f(W, 1.0, B)),
       ("ESL system burden\n(2.4–4.2 t CO$_2$e/yr)", f(W, EF, 2.4), f(W, EF, 4.2))]
par.sort(key=lambda p: p[2] - p[1])
fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1.1, 1]))
fig.subplots_adjust(left=0.27, right=0.98, wspace=0.45, bottom=0.18, top=0.92)
for i, (lab, lo, hi) in enumerate(par):
    a.barh(i, hi - base, left=base, color="#b2182b", height=0.55)
    a.barh(i, lo - base, left=base, color="#2166ac", height=0.55)
    a.text(lo - 0.08, i, "%.1f" % lo, va="center", ha="right", fontsize=7); a.text(hi + 0.08, i, "%.1f" % hi, va="center", ha="left", fontsize=7)
a.axvline(base, color="black", lw=0.8); a.set_yticks(range(len(par))); a.set_yticklabels([p[0] for p in par])
a.set_xlim(0.5, 5.3); a.set_xlabel("ESL break-even waste reduction (%)"); a.text(base + 0.05, 2.45, "base %.2f%%" % base, fontsize=7)
panel_letter(a, "a", dx=-0.62)
g = np.linspace(0, 0.8, 81)
edge_lo = 8 * (1.667 * 8.76 * g + 3.8 / 5) / 1000 / (W * EF) * 100
edge_hi = 8 * (1.667 * 8.76 * g + 29.8 / 5) / 1000 / (W * EF) * 100
# measured T4 energy per frame, full pipeline (three runs, max-throughput phase): 2.330, 2.317, 2.343 J; 120 frames/s for 8 x 15 fps; 9 boards at 13.3 frames/s
J = np.array([2.330, 2.317, 2.343]); P8 = 120 * J; NB = 9
t4 = (P8.mean() * 8.76 * g + NB * 50.9 / 5) / 1000 / (W * EF) * 100
t4_lo = (P8.min() * 8.76 * g + NB * 50.9 / 5) / 1000 / (W * EF) * 100; t4_hi = (P8.max() * 8.76 * g + NB * 50.9 / 5) / 1000 / (W * EF) * 100
t4_min = (210 * 8.76 * g + 3 * 50.9 / 5) / 1000 / (W * EF) * 100   # three boards at 70 W rated maximum
b.fill_between(g * 1000, t4_min, t4_hi, color="#b2182b", alpha=0.25, lw=0)
b.plot(g * 1000, t4, color="#b2182b", lw=1.8, label="GPU, full pipeline\n(9 boards; band to 3)")
b.fill_between(g * 1000, edge_lo, edge_hi, color="#2166ac", alpha=0.35, lw=0, label="Edge cameras (measured)")
t4_same = (3 * 33.74 * 8.76 * g + 3 * 50.9 / 5) / 1000 / (W * EF) * 100   # same task as edge, 3 boards
b.plot(g * 1000, t4_same, color="#b2182b", lw=1.2, ls="--", label="GPU, same task as edge\n(3 boards)")
for gx, name in [(0.10348, "Austria"), (0.68025, "Indonesia")]:
    b.axvline(gx * 1000, color="#999999", lw=0.8, ls=":"); b.text(gx * 1000 - 10, 0.55, name, fontsize=7, color="#666666", ha="right", rotation=90)
b.set_xlim(0, 800); b.set_ylim(0, 2.8); b.set_xlabel("Grid intensity (g CO$_2$e/kWh)"); b.set_ylabel("Break-even waste reduction (%)")
b.legend(loc="upper left", fontsize=7, title="8 streams", title_fontsize=7, bbox_to_anchor=(0.16, 1.0)); panel_letter(b, "b")
fig.savefig("fig5_sensitivity.png"); plt.close(fig)
