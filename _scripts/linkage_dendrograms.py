"""Draw the dendrograms of four linkage rules on the Iris data (Figure 2 of /research/linkage/).

Usage (from the repository root):  python3 _scripts/linkage_dendrograms.py assets/img/research
Needs numpy, scipy and scikit-learn (for the Iris data). Writes linkage-dendrograms.svg.
The numbers quoted in the caption are recomputed and checked here: 149 distinct flowers,
Euclidean distances; 43.5% of the non-root internal clusters are shared by the single, average
and complete linkage trees, as reported in the paper (Table 1, Iris, Euclidean).
"""
import sys
import numpy as np
from scipy.cluster.hierarchy import dendrogram, linkage, to_tree
from sklearn.datasets import load_iris

OUT = sys.argv[1]
TEAL, AMBER, PURPLE = "#0d6470", "#b26b12", "#7b5ea7"
INK, MUTED, PANEL = "#1b2329", "#6b757d", "#f5f8f8"
FONT = 'font-family="Inter, Helvetica, Arial, sans-serif"'
SPECIES = [("setosa", TEAL), ("versicolor", AMBER), ("virginica", PURPLE)]


def text(x, y, s, size=12, fill=INK, weight="400", anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


X, y = load_iris(return_X_y=True)
_, keep = np.unique(X, axis=0, return_index=True)
keep = np.sort(keep)
X, y = X[keep], y[keep]
n = len(X)
assert n == 149

RULES = [("single", "Single linkage"), ("average", "Average linkage"), ("complete", "Complete linkage"), ("ward", "Ward's linkage")]
Z = {m: linkage(X, method=m) for m, _ in RULES}


def clusters(Zm):
    members = {i: frozenset([i]) for i in range(n)}
    out = []
    for k, (a, b, _, _) in enumerate(Zm):
        members[n + k] = members[int(a)] | members[int(b)]
        out.append(members[n + k])
    return set(out[:-1])  # non-root internal clusters


def mean_leaf_depth(Zm):
    def depths(node, d=0):
        return [d] if node.is_leaf() else depths(node.left, d + 1) + depths(node.right, d + 1)
    return float(np.mean(depths(to_tree(Zm))))


shared = clusters(Z["single"]) & clusters(Z["average"]) & clusters(Z["complete"])
assert round(100 * len(shared) / (n - 2), 1) == 43.5
depth = {m: mean_leaf_depth(Z[m]) for m, _ in RULES}
assert round(depth["single"]) == 20 and all(7.5 <= depth[m] <= 9.5 for m in ("average", "complete", "ward"))

W, H = 720, 520
PW, PH = 348, 226
svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" {FONT} role="img" aria-labelledby="t d">',
    '<title id="t">Four linkage rules on the Iris data</title>',
    '<desc id="d">Four dendrograms of the same 149 flowers. Single linkage gives a long, lopsided tree; '
    'average, complete and Ward linkage give bushier trees with different shapes. A colored strip under each tree shows the species of each flower.</desc>',
    f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff"/>',
]
for k, (m, title) in enumerate(RULES):
    ox, oy = 12 + (k % 2) * (PW + 12), 12 + (k // 2) * (PH + 24)
    svg.append(f'<rect x="{ox}" y="{oy}" width="{PW}" height="{PH}" rx="12" fill="{PANEL}"/>')
    svg.append(text(ox + 14, oy + 22, title, 13, INK, "600"))
    d = dendrogram(Z[m], no_plot=True)
    L, R, top, base = ox + 16, ox + PW - 16, oy + 40, oy + PH - 30
    hmax = max(max(dc) for dc in d["dcoord"])
    sx = lambda v: L + (v - 5) / (10 * n - 10) * (R - L)
    sy = lambda h: base - h / hmax * (base - top)
    path = []
    for ic, dc in zip(d["icoord"], d["dcoord"]):
        path.append("M" + "L".join(f"{sx(a):.1f} {sy(b):.1f}" for a, b in zip(ic, dc)))
    svg.append(f'<path d="{"".join(path)}" fill="none" stroke="{INK}" stroke-width="0.8" stroke-linejoin="round"/>')
    step = (R - L) / (n - 1)
    for i, leaf in enumerate(d["leaves"]):
        x = L + i * step
        svg.append(f'<rect x="{x - step / 2:.2f}" y="{base + 4}" width="{step + 0.2:.2f}" height="8" fill="{SPECIES[y[leaf]][1]}"/>')
    svg.append(text(ox + PW - 14, oy + 22, f"leaves sit {depth[m]:.0f} merges deep on average", 10, MUTED, "400", "end"))
lx = 12
for name, col in SPECIES:
    svg.append(f'<rect x="{lx + 2}" y="{H - 22}" width="12" height="8" fill="{col}"/>')
    svg.append(text(lx + 20, H - 14.5, f"Iris {name}", 11, INK))
    lx += 120
svg.append("</svg>")
open(f"{OUT}/linkage-dendrograms.svg", "w").write("\n".join(svg) + "\n")
print("ok", {m: round(v, 1) for m, v in depth.items()}, "shared", len(shared))
