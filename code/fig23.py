from figstyle import apply_figure_style, set_frame, panel_letter, goodness_arrow
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import MaxNLocator
apply_figure_style()
def box(ax, x, y, w, h, text, fc="#ffffff"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.005,rounding_size=0.01", fc=fc, ec="#444444", lw=0.8))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=7)
def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.8, color="#444444"))

# Methods:
# Step 1: Record counts per database and strand come from the Scopus, IEEE Xplore and Web of Science exports (27-28 Nov 2026).
# Step 2: Duplicates were removed by DOI and normalised title; remaining counts come from the screening log.
# Step 3: Full-text exclusions are grouped by exclusion code; snowballing records are shown as a separate source.
fig, ax = plt.subplots(figsize=(7.2, 5.4)); ax.set_xlim(0, 1); ax.set_ylim(0.08, 0.98); ax.axis("off")
W = 0.40
box(ax, 0.02, 0.86, W, 0.11, "Records from databases (n = 921)\nScopus: A 210, B 142\nIEEE Xplore: 333\nWeb of Science: A 140, B 96")
box(ax, 0.55, 0.88, 0.40, 0.07, "Duplicates removed (n = 253)")
box(ax, 0.02, 0.70, W, 0.07, "Records screened, title/abstract\n(n = 668)")
box(ax, 0.55, 0.70, 0.40, 0.07, "Records excluded (n = 491)")
box(ax, 0.02, 0.52, W, 0.07, "Full texts assessed (n = 177)\ninclude 95, uncertain 82")
box(ax, 0.55, 0.47, 0.40, 0.17, "Full texts excluded (n = 30)\nE3 environment only as motivation: 14\nE2 no digital system evaluated: 9\nE4 out-of-scope setting: 4\nHousehold scope: 2\nMaterial out of scope: 1")
box(ax, 0.02, 0.34, W, 0.07, "Included from databases (n = 147)\nstrand A 114, strand B 33")
box(ax, 0.55, 0.30, 0.40, 0.11, "Backward snowballing (n = 6)\nexcluded 4 (incl. 1 duplicate)\nincluded 2")
box(ax, 0.02, 0.10, W, 0.14, "Studies in synthesis (n = 149)\nStrand A benefit studies: 116\n  quantitative set 27, mapping set 89\nStrand B burden studies: 33", fc="#f0efec")
arrow(ax, 0.22, 0.86, 0.22, 0.77); arrow(ax, 0.42, 0.915, 0.55, 0.915)
arrow(ax, 0.22, 0.70, 0.22, 0.59); arrow(ax, 0.42, 0.735, 0.55, 0.735)
arrow(ax, 0.22, 0.52, 0.22, 0.41); arrow(ax, 0.42, 0.555, 0.55, 0.555)
arrow(ax, 0.22, 0.34, 0.22, 0.24); arrow(ax, 0.55, 0.33, 0.42, 0.20)
fig.savefig("fig2_prisma.png"); plt.close(fig)

# Methods:
# Step 1: Counts of the 116 included strand A studies (database and snowballing) taken from the extraction sheet.
# Step 2: Panel a counts studies by publication year; panel b counts studies by technology cluster, split into the quantitative set (own environmental figure against a baseline) and the mapping set.
years = list(range(2015, 2027)); n = [5,1,3,8,6,8,12,14,7,14,18,20]
cl = ["Refrigeration control,\nfault and leak detection", "Pricing and markdown", "Forecasting and\nreplenishment", "Store energy", "Freshness sensing and\ncomputer vision", "Consumer interaction\nand conceptual"]
inc = [35,18,17,14,13,19]; q = [7,11,6,2,0,1]
fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1, 1.15]))
a.bar(years, n, color="#4a6fa5", width=0.7); a.set_xlabel("Publication year"); a.set_ylabel("Strand A studies (n)")
a.set_xticks(years[::2]); a.yaxis.set_major_locator(MaxNLocator(integer=True)); panel_letter(a, "a")
yy = list(range(len(cl)))[::-1]
b.barh(yy, q, color="#4a6fa5", label="Quantitative set")
b.barh(yy, [i-j for i, j in zip(inc, q)], left=q, color="#c9d3e3", label="Mapping set")
b.set_yticks(yy); b.set_yticklabels(cl); b.set_xlabel("Included studies (n)")
for y, i in zip(yy, inc): b.text(i + 0.6, y, str(i), va="center", fontsize=7)
b.set_xlim(0, 41); b.legend(loc="lower right", fontsize=7); panel_letter(b, "b", dx=-0.62)
fig.tight_layout(); fig.savefig("fig3_studies.png"); plt.close(fig)