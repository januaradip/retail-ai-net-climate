from figstyle import apply_figure_style, set_frame, panel_letter, goodness_arrow
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import MaxNLocator
apply_figure_style()
def box(ax, x, y, w, h, text, fc="#ffffff"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.005,rounding_size=0.01", fc=fc, ec="#444444", lw=0.8))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=7.5, linespacing=1.15)
def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.8, color="#444444"))

# Methods:
# Step 1: Record counts per database and strand come from the Scopus, IEEE Xplore and Web of Science exports (27-28 Nov 2026).
# Step 2: Duplicates were removed by DOI and normalised title; remaining counts come from the screening log.
# Step 3: Full-text exclusions are grouped by exclusion code; snowballing records are shown as a separate source.
fig, ax = plt.subplots(figsize=(7.2, 6.0)); ax.set_xlim(0, 1.005); ax.set_ylim(0.0, 1.0); ax.axis("off")
ax.text(0.27, 0.985, "Identification via databases", ha="center", va="top", fontsize=8, fontweight="bold")
ax.text(0.885, 0.985, "Identification via other methods", ha="center", va="top", fontsize=8, fontweight="bold")
for y0, y1, lab in [(0.80, 0.96, "Identification"), (0.30, 0.78, "Screening"), (0.02, 0.28, "Included")]:
    ax.add_patch(FancyBboxPatch((0.0, y0), 0.045, y1 - y0, boxstyle="round,pad=0.002,rounding_size=0.008", fc="#dfe8f1", ec="none"))
    ax.text(0.0225, (y0 + y1) / 2, lab, rotation=90, ha="center", va="center", fontsize=7.5, fontweight="bold")
L, LW, R, RW, O, OW = 0.06, 0.39, 0.475, 0.265, 0.765, 0.225
box(ax, L, 0.81, LW, 0.14, "Records from databases (n = 921)\nScopus: strand A 210, strand B 142\nIEEE Xplore: 333 (A and B)\nWeb of Science: A 140, B 96")
box(ax, R, 0.845, RW, 0.07, "Duplicates removed\nbefore screening (n = 253)")
box(ax, O, 0.815, OW, 0.11, "Records from backward\nsnowballing (n = 6)\nDuplicate removed (n = 1)")
box(ax, L, 0.67, LW, 0.08, "Records screened, title and abstract\n(n = 668; A 514, B 154)")
box(ax, R, 0.67, RW, 0.08, "Records excluded\n(n = 491; A 369, B 122)")
box(ax, L, 0.53, LW, 0.08, "Reports sought for retrieval\n(n = 177; A 145, B 32)")
box(ax, R, 0.515, RW, 0.11, "Full text not retrieved\n(n = 8; A 7, B 1): assessed\non title and abstract")
box(ax, O, 0.67, OW, 0.08, "Reports sought\nfor retrieval (n = 5)")
box(ax, O + 0.42 * OW, 0.525, 0.58 * OW, 0.075, "Not retrieved\n(n = 0)")
box(ax, L, 0.37, LW, 0.09, "Reports assessed for eligibility (n = 177)\nfull text 169, title and abstract 8")
box(ax, R, 0.31, RW, 0.15, "Reports excluded (n = 30)\nX3 outcome: 14\nX2 intervention: 9\nX1 setting: 6\nX5 device not in retail: 1")
box(ax, O, 0.31, OW, 0.15, "Reports assessed (n = 5)\nexcluded 3:\nX4 design 2\nX1 setting 1")
box(ax, L, 0.04, LW, 0.18, "Studies included (n = 149)\nfrom databases 147, snowballing 2\nStrand A benefit studies: 116\n(quantitative set 27, mapping set 89)\nStrand B burden studies: 33", fc="#f0efec")
c = L + LW / 2
for y0, y1 in [(0.81, 0.75), (0.67, 0.61), (0.53, 0.46), (0.37, 0.22)]: arrow(ax, c, y0, c, y1)
for y in (0.88, 0.71, 0.57, 0.415): arrow(ax, L + LW, y, R, y)
oc = O + OW / 2
arrow(ax, oc, 0.815, oc, 0.75); ol = O + 0.2 * OW; arrow(ax, ol, 0.67, ol, 0.46); arrow(ax, O + 0.71 * OW, 0.67, O + 0.71 * OW, 0.60)
box(ax, O, 0.09, OW, 0.08, "Studies included\n(n = 2)")
arrow(ax, oc, 0.31, oc, 0.17); arrow(ax, O, 0.13, L + LW, 0.13)
fig.savefig("fig2_prisma.png"); plt.close(fig)

# Methods:
# Step 1: Counts of the 116 included strand A studies (database and snowballing) taken from the extraction sheet.
# Step 2: Panel a counts studies by publication year; panel b counts studies by technology cluster, split into the quantitative set (own environmental figure against a baseline) and the mapping set.
years = list(range(2015, 2027)); n = [5,1,3,8,6,8,12,14,7,14,18,20]
cl = ["Refrigeration control,\nfault and leak detection", "Pricing and markdown", "Forecasting and\nreplenishment", "Store energy", "Freshness sensing and\ncomputer vision", "Consumer interaction\nand conceptual"]
inc = [34,18,17,15,13,19]; q = [6,11,6,3,0,1]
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