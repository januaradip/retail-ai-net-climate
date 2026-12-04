from figstyle import apply_figure_style
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
apply_figure_style()
# fig1_framework.png
# Step 1: Conceptual diagram of the review framework along the path of a fresh product, from supplier to household.
# Step 2: Technologies act at the store stages where they change a decision (green); device burdens arise in production and operation of the devices (red); rebound and burden shifting act outside the store (orange).
# Step 3: The net-benefit equation and break-even reduction are those of Section 3.6 (Eq. 1).
GREEN, RED, ORANGE, GREY = "#e3f1e3", "#f8e6e6", "#f7ead6", "#efeeea"
def box(ax, x, y, w, h, text, fc="#ffffff", fs=7, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012", fc=fc, ec="#444444", lw=0.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", linespacing=1.25)
def arrow(ax, x0, y0, x1, y1, color="#444444", ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.8, color=color, linestyle=ls))
fig, ax = plt.subplots(figsize=(7.2, 4.6)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
stages = ["Supplier", "Order and\nbackroom", "Refrigerated\nshelf", "Markdown", "Checkout", "Household", "Waste"]
xs = [0.02 + i * 0.141 for i in range(7)]; w, h, y = 0.115, 0.10, 0.50
ax.add_patch(Rectangle((xs[1] - 0.012, 0.135), xs[4] + w - xs[1] + 0.024, 0.80, fill=False, ls="--", lw=0.8, ec="#666666"))
ax.text(xs[1] - 0.004, 0.915, "Store boundary (one store-year)", fontsize=7, color="#555555", va="top")
for i, (x, s) in enumerate(zip(xs, stages)):
    box(ax, x, y, w, h, s, fc=GREY)
    if i < 6: arrow(ax, x + w, y + h / 2, xs[i + 1], y + h / 2)
ben = {1: "Forecasting,\nreplenishment:\norder less", 2: "Refrigeration\ncontrol, fault\nand leak\ndetection;\nfreshness\nsensing", 3: "Markdown,\ndynamic\npricing, ESL:\nsell more"}
for i, t in ben.items():
    box(ax, xs[i] - 0.005, 0.68, w + 0.01, 0.20, t, fc=GREEN, fs=6.5); arrow(ax, xs[i] + w / 2, 0.68, xs[i] + w / 2, y + h)
bur = {1: "Servers and\ncompute", 2: "Sensors,\ngateways,\ncameras", 3: "Shelf labels,\nitem-level tags"}
for i, t in bur.items():
    box(ax, xs[i] - 0.005, 0.25, w + 0.01, 0.13, t, fc=RED, fs=6.5); arrow(ax, xs[i] + w / 2, 0.38, xs[i] + w / 2, y)
ax.text(xs[1], 0.20, "Device burden = embodied (production, replacement)\n+ operational (electricity × grid intensity)", fontsize=6.5, ha="left", va="center", color="#8b1a1a", linespacing=1.3)
box(ax, xs[5] - 0.005, 0.70, w + 0.01, 0.16, "Displacement:\nrescued food\nwasted at home", fc=ORANGE, fs=6.5); arrow(ax, xs[5] + w / 2, 0.70, xs[5] + w / 2, y + h)
box(ax, xs[0] - 0.005, 0.70, w + 0.01, 0.16, "Transport:\ntransfers\nbetween sites", fc=ORANGE, fs=6.5); arrow(ax, xs[0] + w / 2, 0.70, xs[0] + w / 2, y + h)
box(ax, xs[5] - 0.005, 0.25, 2 * 0.141 - 0.02, 0.13, "Other impact categories:\nresource use, toxicity\nof electronics", fc=ORANGE, fs=6.5)
box(ax, 0.06, 0.015, 0.88, 0.085, "Net benefit per store-year:  NB = W · r · s · EF$_{food}$ + ΔE · EF$_{grid}$ + ΔL · GWP − B$_{device}$\nBreak-even reduction:  r* = B$_{device}$ / (W · s · EF$_{food}$)", fs=7)
ax.text(0.99, 0.985, "Enabling effects (green)  ·  device burden (red)  ·  rebound and burden shifting (orange)", fontsize=6.5, ha="right", va="top", color="#444444")
fig.savefig("fig1_framework.png"); plt.close(fig)
