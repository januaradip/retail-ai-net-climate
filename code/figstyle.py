"""Shared matplotlib style for the manuscript figures."""
import matplotlib as mpl


def apply_figure_style(sizes=(9, 8, 7)):
    base, label, small = sizes
    mpl.rcParams.update({
        "font.size": base, "axes.labelsize": label, "axes.titlesize": base,
        "xtick.labelsize": small, "ytick.labelsize": small, "legend.fontsize": small,
        "axes.spines.top": False, "axes.spines.right": False,
        "xtick.direction": "out", "ytick.direction": "out",
        "legend.frameon": False, "axes.titleweight": "normal", "axes.titlelocation": "left",
        "savefig.dpi": 400, "savefig.bbox": "tight", "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def set_frame(ax, style="open"):
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(style == "boxed" or (style == "open" and side in ("left", "bottom")))


def panel_letter(ax, letter, dx=-0.18, dy=1.02, fontsize=None):
    ax.text(dx, dy, letter, transform=ax.transAxes, fontweight="bold",
            fontsize=fontsize or mpl.rcParams["font.size"] + 1, va="bottom", ha="left")


def goodness_arrow(ax, text="higher = better", loc="upper left", axis="y", fontsize=None):
    arrow = ("↓ " if text.startswith("lower") else "↑ ") if axis == "y" else ("← " if text.startswith("lower") else "→ ")
    x, ha = (0.02, "left") if "left" in loc else (0.98, "right")
    y, va = (0.98, "top") if "upper" in loc else (0.02, "bottom")
    ax.text(x, y, arrow + text, transform=ax.transAxes, ha=ha, va=va, color="#666666",
            fontsize=fontsize or mpl.rcParams["xtick.labelsize"])

# Shared encoding of the evidence ladder in every figure (Okabe-Ito colour-blind-safe colours plus distinct markers)
EV_COL = {"field": "#0072B2", "model": "#009E73", "lab": "#CC79A7", "sim": "#E69F00"}
EV_MARK = {"field": "o", "model": "s", "lab": "^", "sim": "D"}
EV_NAME = {"field": "Field", "model": "Model, real data", "lab": "Lab/theory", "sim": "Simulation"}
BURDEN_COL = "#b2182b"   # device or technology burden, used consistently across figures
