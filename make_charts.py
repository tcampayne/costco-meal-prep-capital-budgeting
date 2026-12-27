"""Regenerate the README charts: python make_charts.py"""
import matplotlib.pyplot as plt

import model as m

INK, MUTED, BLUE, PEACH, GREY = "#1B2036", "#5B647D", "#5B5BE0", "#F08A5D", "#B9C0D4"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GREY, "figure.dpi": 160})

rows = m.one_at_a_time()[::-1]
base = m.project_npv() / 1e6
fig, ax = plt.subplots(figsize=(9, 4.6))
for i, (label, lo, hi) in enumerate(rows):
    lo, hi = lo / 1e6, hi / 1e6
    ax.barh(i, lo - base, left=base, color=PEACH, height=.6)
    ax.barh(i, hi - base, left=base, color=BLUE, height=.6)
    ax.text(lo - 4, i, f"{'−' if lo < 0 else ''}${abs(lo):.0f}M", ha="right", va="center", fontsize=9, color=MUTED, zorder=5, bbox=dict(fc="white", ec="none", pad=1.5))
    ax.text(hi + 4, i, f"${hi:.0f}M", ha="left", va="center", fontsize=9, color=MUTED)
ax.axvline(0, color=INK, lw=1)
ax.axvline(base, color=GREY, lw=1, ls=":")
ax.set_yticks(range(len(rows)), [r[0] for r in rows])
ax.set_xlim(-190, 190); ax.set_xlabel("Projected NPV at 20%, $M (dotted line: base case)")
ax.set_title("Multipack volume moves the decision most", loc="left", weight="bold")
ax.spines["left"].set_visible(False); ax.tick_params(left=False)
fig.tight_layout(); fig.savefig("charts/drivers.png")

flows = [f / 1e6 for f in m.cash_flows()]
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.bar(range(8), flows, color=[PEACH if f < 0 else BLUE for f in flows], width=.62)
for i, f in enumerate(flows):
    ax.text(i, f + (5 if f >= 0 else -5), f"{'−' if f < 0 else ''}${abs(f):.0f}M", ha="center", va="bottom" if f >= 0 else "top", fontsize=9)
ax.axhline(0, color=INK, lw=1); ax.set_ylim(-170, 180)
ax.set_xticks(range(8), [f"Year {i}" for i in range(8)]); ax.set_yticks([])
ax.spines[["left", "bottom"]].set_visible(False); ax.tick_params(bottom=False)
ax.set_title("Projected base-case cash flow", loc="left", weight="bold")
fig.tight_layout(); fig.savefig("charts/cash_flows.png")
