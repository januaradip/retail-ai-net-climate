from figstyle import apply_figure_style
import numpy as np, pandas as pd, matplotlib.pyplot as plt
apply_figure_style()
# fig_gapmap.png
# Step 1: Strand A studies (n = 116) from the extraction table S2, grouped by technology cluster.
# Step 2: Columns count studies in the cluster, those in the quantitative set, quantitative studies with field or real retailer data, field studies, studies that mention the technology's footprint, and studies that convert it to CO2e or quantify rebound.
# Step 3: Cell shading is the count as a share of the cluster's included studies; numbers are counts.
d = pd.read_csv("../data/S2_extraction.csv")
a = d[d.technology_cluster != "Burden (B)"]
order = [("Refrigeration", "Refrigeration control,\nfault and leak detection"), ("Pricing", "Pricing and markdown"), ("Forecasting", "Forecasting and\nreplenishment"),
         ("Store energy", "Store energy"), ("Sensing/CV", "Freshness sensing and\ncomputer vision"), ("Interaction", "Consumer interaction\nand conceptual")]
cols = ["Included", "Own\nenvironmental\nfigure", "Field or\nretailer\ndata", "Field\nmeasurement", "Footprint\nmentioned", "Footprint\nin CO$_2$e", "Rebound\nquantified"]
M = []
for k, _ in order:
    s = a[a.technology_cluster == k]; q = s[s.quantitative_set]
    M.append([len(s), len(q), q.evidence_level.isin(["Field", "Model (real data)"]).sum(), (q.evidence_level == "Field").sum(),
              (s.technology_footprint == "Mentioned").sum(), 0, 0])
M = np.array(M); tot = M.sum(0)
share = M / M[:, :1]
fig, ax = plt.subplots(figsize=(7.2, 4.0))
show = share.copy(); show[:, 0] = np.nan
ax.imshow(show, cmap="Greens", vmin=0, vmax=0.7, aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        ax.text(j, i, str(M[i, j]), ha="center", va="center", fontsize=9, color="black" if (j == 0 or share[i, j] < 0.45) else "white", fontweight="bold" if j == 0 else "normal")
ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols, fontsize=8.5); ax.xaxis.tick_top()
ax.set_yticks(range(len(order))); ax.set_yticklabels([o[1] for o in order], fontsize=8.5)
ax.set_yticks(np.arange(-.5, len(order), 1), minor=True); ax.set_xticks(np.arange(-.5, len(cols), 1), minor=True)
ax.grid(which="minor", color="white", lw=1.5); ax.tick_params(which="both", length=0)
for sp in ax.spines.values(): sp.set_visible(False)
ax.set_xlabel("All %d strand A studies: %s" % (tot[0], " · ".join(str(v) for v in tot[1:])), fontsize=8.5)
fig.savefig("fig_gapmap.png"); plt.close(fig)
plt.close(fig)
