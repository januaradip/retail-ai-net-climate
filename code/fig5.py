from figstyle import apply_figure_style, set_frame, panel_letter, goodness_arrow, BURDEN_COL
import numpy as np, matplotlib.pyplot as plt
apply_figure_style()
# (ESL sensitivity moved to fig4.py, panel b.) Former step: one-at-a-time sensitivity of the ESL break-even food-waste reduction r* = B / (W x EF x s) around the base case (W 87.2 t, EF 1.59 kg CO2e/kg, B 3.1 t CO2e/yr, substitution share s 0.75), each parameter moved to the ends of its range (W 43.6-130.8 t, EF 1.0-2.5, B 2.4-4.2 t, s 0.5-1).
# Step 2: Break-even reduction for eight always-on camera streams, annual burden = power x 8,760 h x grid intensity + embodied emissions over five years (edge camera measured on a MaixCAM 2 at 1.667 W (YOLO11n detection + ByteTrack, 15 fps; edge_power/), 3.8-29.8 kg embodied; GPU: measured T4 energy of 2.32-2.34 J per frame for the full CARR pipeline, 8 x 15 fps on nine boards (one serial pipeline instance per board, 13.3 frames/s each) or, as a lower bound, three boards at the T4 rated maximum of 70 W; each board with a 50.9 kg PC), divided by W x EF at the base case; logarithmic y axis.
# Step 2b: Dashed line: the same detection and tracking on the T4 (three runs, 33.74 W at 50.4 frames/s), eight streams on three boards, each with a 50.9 kg PC.
# Step 3: Shaded band for the edge camera spans its embodied-emission range; vertical lines mark the Austrian and Indonesian 2024 grid intensities.
W, EF, B = 87.2, 1.59, 3.1
SUBC = 0.75   # central sell-more substitution share, U(0.5, 1); ESL value comes from pricing, a sell-more mechanism
fa = lambda W, EF, B, s=SUBC: B / (W * EF * s) * 100
f = lambda W, EF, B: B / (W * EF) * 100
base = fa(W, EF, B)
fig, b = plt.subplots(figsize=(5.2, 3.8)); fig.subplots_adjust(left=0.13, right=0.97, bottom=0.30, top=0.97)
g = np.linspace(0, 0.8, 81)
edge_lo = 8 * (1.667 * 8.76 * g + 3.8 / 5) / 1000 / (W * EF) * 100
edge_hi = 8 * (1.667 * 8.76 * g + 29.8 / 5) / 1000 / (W * EF) * 100
# measured T4 energy per frame, full pipeline (three runs, max-throughput phase): 2.330, 2.317, 2.343 J; 120 frames/s for 8 x 15 fps; 9 boards at 13.3 frames/s
J = np.array([2.330, 2.317, 2.343]); P8 = 120 * J; NB = 9
t4 = (P8.mean() * 8.76 * g + NB * 50.9 / 5) / 1000 / (W * EF) * 100
t4_lo = (P8.min() * 8.76 * g + NB * 50.9 / 5) / 1000 / (W * EF) * 100; t4_hi = (P8.max() * 8.76 * g + NB * 50.9 / 5) / 1000 / (W * EF) * 100
t4_min = (210 * 8.76 * g + 3 * 50.9 / 5) / 1000 / (W * EF) * 100   # three boards at 70 W rated maximum
b.fill_between(g * 1000, t4_min, t4_hi, color=BURDEN_COL, alpha=0.25, lw=0)
b.plot(g * 1000, t4, color=BURDEN_COL, lw=1.8, label="GPU, full pipeline\n(9 boards; band to 3)")
b.fill_between(g * 1000, edge_lo, edge_hi, color="#0072B2", alpha=0.45, lw=0, label="Edge cameras (measured)")
t4_same = (3 * 33.74 * 8.76 * g + 3 * 50.9 / 5) / 1000 / (W * EF) * 100   # same task as edge, 3 boards
b.plot(g * 1000, t4_same, color=BURDEN_COL, lw=1.2, ls="--", label="GPU, same task as edge\n(3 boards)")
for gx, name in [(0.10348, "Austria"), (0.68025, "Indonesia")]:
    b.axvline(gx * 1000, color="#999999", lw=0.8, ls=":"); b.text(gx * 1000 + 8, 0.0034, name, fontsize=7, color="#666666", ha="left", va="bottom")
b.set_xlim(0, 800); b.set_yscale("log"); b.set_ylim(0.003, 3); b.set_xlabel("Grid intensity (g CO$_2$e/kWh)"); b.set_ylabel("Break-even waste reduction (%)")
fig.legend(*b.get_legend_handles_labels(), loc="lower center", ncol=3, fontsize=7, title="Eight 15 fps streams", title_fontsize=7, bbox_to_anchor=(0.55, 0.0))
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
b.yaxis.set_major_locator(FixedLocator([0.01, 0.03, 0.1, 0.3, 1, 3])); b.yaxis.set_major_formatter(FixedFormatter(["0.01", "0.03", "0.1", "0.3", "1", "3"])); b.yaxis.set_minor_locator(NullLocator())
fig.savefig("fig5_sensitivity.png"); plt.close(fig)
