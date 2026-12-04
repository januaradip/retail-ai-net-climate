import json, numpy as np, matplotlib.pyplot as plt, os
from figstyle import apply_figure_style, panel_letter
from matplotlib.lines import Line2D
apply_figure_style(sizes=(10, 9, 8))
D = json.load(open("netbenefit_results.json"))
rows = sorted(D['rows'], key=lambda r: r['ratio_med'])
col = {'field': '#1b6ca8', 'model': '#4fa3a5', 'lab': '#8c7ae6', 'sim': '#c8553d'}
names = {'field': 'Field', 'model': 'Model, real data', 'lab': 'Lab/theory', 'sim': 'Simulation'}
# Step 1: Takes the 19 store-level harmonised benefit estimates (two Chehrazi scenarios) from the review's harmonisation table.
# Step 2: Assigns each study the technology stack it needs (software on existing hardware, IoT monitoring, or electronic shelf labels) and samples that stack's annual life-cycle burden from strand B values (100,000 Monte Carlo draws, seed 42).
# Step 3: Panel a: coloured dots and bars show the claimed benefit (range where reported), grey bars the P5-P95 stack burden with its median; studies are ordered by the median benefit-to-burden ratio, printed at right.
# Step 4: Panel b: share of the archetype store's fresh-waste emissions that each food-waste study claims to avoid, grouped by evidence level (the two Chehrazi scenarios averaged); black ticks are group medians; dashed line is the ESL break-even reduction.
fig, (ax, bx) = plt.subplots(1, 2, figsize=(6.6, 5.8), gridspec_kw=dict(width_ratios=[1.7, 1.1]))
for k, r in enumerate(rows):
    lo, hi = r['benefit']; b5, b50, b95 = r['burden']
    ax.plot([b5, b95], [k, k], color='0.75', lw=5, solid_capstyle='butt', zorder=1)
    ax.plot([b50], [k], marker='|', color='0.35', ms=7, zorder=2)
    if hi > lo: ax.plot([lo, hi], [k, k], color=col[r['ev']], lw=2.2, zorder=3)
    ax.plot([(lo + hi) / 2], [k], 'o', color=col[r['ev']], ms=4.5, zorder=4)
    rt = r['ratio_med']; ax.text(1500, k, f"{rt:.0f}×" if rt >= 1 else f"{rt:.1f}×", va='center', ha='right', fontsize=8, color='0.25')
ax.set_xscale('log'); ax.set_xlim(0.05, 1600)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r['label'] for r in rows], fontsize=8)
ax.set_xlabel('t CO$_2$e per store-year (log scale)')
ax.set_title('benefit ÷ burden', loc='right', fontsize=8, color='0.25', pad=2)
ax.set_ylim(-0.7, len(rows) - 0.3)
panel_letter(ax, 'a', dx=-0.62)
FULL = 87.2 * 1.59
grp = {'sim': [], 'lab': [], 'model': [], 'field': []}
ch = []
for r in D['rows']:
    if r['mech'] == 'waste' and r['ev'] in grp:
        v = 100 * (r['benefit'][0] + r['benefit'][1]) / 2 / FULL
        if r['id'] in ('91a', '91b'): ch.append(v)
        else: grp[r['ev']].append(v)
grp['model'].append(float(np.mean(ch)))   # Chehrazi 2025: mean of its two scenarios, as in the text
order = ['sim', 'lab', 'model', 'field']
for i, e in enumerate(order):
    v = np.array(grp[e]); x = i + np.linspace(-0.12, 0.12, len(v)) if len(v) > 1 else np.array([i])
    bx.scatter(x, v, s=16, color=col[e], zorder=3)
    bx.plot([i - 0.25, i + 0.25], [np.median(v)] * 2, color='k', lw=1.4, zorder=4)
bx.axhline(D['thresholds_pct']['ESL'], color='0.4', ls='--', lw=0.9)
bx.text(3.45, D['thresholds_pct']['ESL'] + 1.2, 'ESL break-even', va='bottom', ha='right', fontsize=8, color='0.3')
bx.set_xticks(range(4)); bx.set_xticklabels([f"Sim.\n{len(grp['sim'])}", f"Lab\n{len(grp['lab'])}", f"Model\n{len(grp['model'])}", f"Field\n{len(grp['field'])}"], fontsize=8); bx.set_xlabel("Evidence level (n)", fontsize=9)
bx.set_xlim(-0.5, 3.5); bx.set_ylim(0, 85)
bx.set_ylabel('Fresh-waste emissions avoided (%)')
panel_letter(bx, 'b', dx=-0.32)
h = [Line2D([], [], color='0.75', lw=5, label='Technology-stack burden (P5–P95)')] + [Line2D([], [], color=col[e], marker='o', lw=2, label=names[e]) for e in ['field', 'model', 'lab', 'sim']]
fig.legend(handles=h, loc='lower center', ncol=5, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.0), handlelength=1.6, columnspacing=1.0)
fig.tight_layout(rect=(0, 0.05, 1, 1), w_pad=1.2)
fig.savefig('fig6_netbenefit_map.png', dpi=400)
plt.close(fig)