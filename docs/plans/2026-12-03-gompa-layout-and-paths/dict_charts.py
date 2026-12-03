#!/usr/bin/env python3
"""Charts (KiB = 1024 bytes) for the plan's "Why the director is 74 KB": bytes of zForth dictionary by part, from
tests/forth_dict_breakdown.py (layout 2, origin 18fca127c) and the same probe on the shipped director (b9dfe26ea).

    python3 dict_charts.py        # writes dict-by-group.png, dict-by-piece.png, dict-budget.png beside it
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
INK, MUTE, SHIPPED, NOW, HOT, GRID = "#1f2933", "#6b7785", "#9aa5b1", "#2f6f9f", "#c2562b", "#e4e7eb"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": MUTE, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": MUTE, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})

# bytes, by group (a chunk that mixes groups is counted with the group that fills most of it)
GROUPS = [  # label, shipped, layout 2
    ("Helpers and mg-tick", 307, 603),
    ("Route tables (28 tables, 607 rows)", 0, 14665),
    ("Dancers, stable yak, clouds", 6502, 6683),
    ("Caravan, herder, pack yak", 19027, 8474),
    ("Villagers and prayer wheels", 7521, 25233),
    ("Weather and scenery", 3384, 6216),
    ("Camera, cuts, visibility cells", 11573, 12225),
]
assert sum(g[1] for g in GROUPS) == 48314 and sum(g[2] for g in GROUPS) == 74099

fig, ax = plt.subplots(figsize=(11.5, 5.6), dpi=120)
ys = range(len(GROUPS))[::-1]
for y, (name, a, b) in zip(ys, GROUPS):
    ax.barh(y + .19, a / 1024, .36, color=SHIPPED, label="Shipped (47.2 KiB)" if y == ys[0] else None)
    ax.barh(y - .19, b / 1024, .36, color=HOT if "wheels" in name or "tables" in name else NOW,
            label="Layout 2 (72.4 KiB)" if y == ys[0] else None)
    if a: ax.text(a / 1024 + .3, y + .19, f"{a/1024:.1f}", va="center", color=MUTE, fontsize=10)
    ax.text(b / 1024 + .3, y - .19, f"{b/1024:.1f}", va="center", fontsize=10)
ax.set_yticks(list(ys)); ax.set_yticklabels([g[0] for g in GROUPS])
ax.set_xlabel("KiB of the 128 KiB zForth dictionary"); ax.set_xlim(0, 29.5)
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("Where the director's bytes go: shipped against layout 2  (orange = new cost)", loc="left", fontsize=12)
ax.legend(frameon=False, loc="lower right")
fig.tight_layout(); fig.savefig(OUT / "dict-by-group.png"); plt.close(fig)

# bytes, by piece, in program order
PIECES = [("helpers", 489), ("tables", 14665), ("mg-s0", 1787), ("s1", 1790), ("s2", 1468), ("s3", 1638),
          ("s4", 1517), ("s5", 1786), ("s6", 1939), ("s7", 1538), ("s8", 1694), ("s9", 2773), ("s10", 2084),
          ("s11", 1373), ("s12", 1373), ("s13", 4101), ("s14", 7607), ("s15", 5922), ("s16", 1596), ("s17", 1823),
          ("s18", 2797), ("s19", 12225), ("tick", 114)]
colour = {"tables": HOT, "s11": HOT, "s12": HOT, "s13": HOT, "s14": HOT, "s15": HOT}
fig, ax = plt.subplots(figsize=(11.5, 4.8), dpi=120)
ax.bar(range(len(PIECES)), [b / 1024 for _, b in PIECES], color=[colour.get(n, NOW) for n, _ in PIECES])
ax.set_xticks(range(len(PIECES))); ax.set_xticklabels([n for n, _ in PIECES], rotation=60, ha="right", fontsize=9)
for i, (n, b) in enumerate(PIECES):
    if b > 4000: ax.text(i, b / 1024 + .25, f"{b/1024:.1f}", ha="center", fontsize=9)
ax.annotate("camera, cuts, cells\n(almost unchanged from shipped)", xy=(21, 12.3), xytext=(16.2, 13.6), fontsize=9, color=MUTE,
            arrowprops=dict(arrowstyle="-", color=MUTE))
ax.annotate("prayer wheels: 208 wheels,\n308 pass terms, 19.9 KiB", xy=(14.5, 7.9), xytext=(8.5, 10.4), fontsize=9, color=HOT,
            arrowprops=dict(arrowstyle="-", color=HOT))
ax.set_ylabel("KiB"); ax.set_ylim(0, 16.5); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("The director in program order: helpers, tables, then mg-s0 to mg-s19 (the actors' statements)", loc="left", fontsize=12)
fig.tight_layout(); fig.savefig(OUT / "dict-by-piece.png"); plt.close(fig)

# the whole dictionary
TOTAL = 131072
fig, ax = plt.subplots(figsize=(11.5, 2.6), dpi=120)
parts = [("", 2051, MUTE), ("director 72.4 KiB", 74099, NOW), ("left in the verifier's VM 53.6 KiB", 54922, GRID)]
x = 0
for label, n, c in parts:
    ax.barh(0, n / 1024, left=x / 1024, color=c, edgecolor="white")
    ax.text((x + n / 2) / 1024, 0, label, ha="center", va="center", fontsize=10,
            color="white" if c != GRID else INK)
    x += n
ax.annotate("the engine's own constants and\nbootstrap come out of this part\n(not measured)", xy=(100, .42), xytext=(86, 1.2), fontsize=9, color=HOT,
            arrowprops=dict(arrowstyle="-", color=HOT), annotation_clip=False)
ax.set_xlim(0, 128); ax.set_ylim(-.5, 2.0); ax.set_yticks([]); ax.set_xlabel("KiB (the dictionary is 128 KiB = 131 072 bytes)")
ax.axvline(128, color=INK, lw=1)
ax.annotate("bootstrap 2.0 KiB", xy=(1, .4), xytext=(1, .75), fontsize=9, color=MUTE, va="center", arrowprops=dict(arrowstyle="-", color=MUTE))
fig.tight_layout(); fig.savefig(OUT / "dict-budget.png"); plt.close(fig)
