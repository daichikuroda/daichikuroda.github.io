"""Generate the figures of the linkage research page (/research/linkage/).

Usage (from the repository root):  python3 _scripts/linkage_figures.py assets/img/research
Writes linkage-rules.svg (Figure 1), local-separation.svg (Figure 3) and linkage-conditions.svg (Figure 4)
of that page, and pruning.svg (Figure 3 of the overview, /research/); Figure 2 comes from
_scripts/linkage_dendrograms.py. The four-point example is Example 1 of the paper
(Dreveton, Kuroda, Grossglauser & Thiran, NeurIPS 2026). Every claim drawn is checked below.
"""
import itertools, math, sys

OUT = sys.argv[1]
TEAL, AMBER, RED, PURPLE = "#0d6470", "#b26b12", "#b8433a", "#7b5ea7"
INK, MUTED, LINE, GREY = "#1b2329", "#6b757d", "#e3e0d8", "#8a949b"
PANEL = "#f5f8f8"
FONT = 'font-family="Inter, Helvetica, Arial, sans-serif"'


def head(w, h, title, desc, defs=""):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" {FONT} role="img" aria-labelledby="t d">',
        f'<title id="t">{title}</title>',
        f'<desc id="d">{desc}</desc>',
        f'<rect width="{w}" height="{h}" rx="12" fill="#ffffff"/>',
        defs,
    ]


def text(x, y, s, size=12, fill=INK, weight="400", anchor="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'


def xs(i):
    """x with a subscript, as SVG text content."""
    return f'<tspan font-style="italic">x</tspan><tspan font-size="0.72em" dy="0.28em">{i}</tspan><tspan dy="-0.28em">​</tspan>'


def panel(ox, oy, w, h, label=None):
    g = [f'<rect x="{ox}" y="{oy}" width="{w}" height="{h}" rx="12" fill="{PANEL}"/>']
    if label:
        g.append(text(ox + w / 2, oy + h + 24, label, 13, INK, "600", "middle"))
    return g


def seg(a, b, col, dash=None, w=1.8):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke="{col}" stroke-width="{w}"{da} stroke-linecap="round"/>'


def dot(p, col, r=4.2, hollow=False):
    if hollow:
        return f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="#ffffff" stroke="{col}" stroke-width="1.6"/>'
    return f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{col}"/>'


def ellipse_around(pts, col, pad=10, dash="4 4", op=0.08, sw=1.3):
    xs_, ys_ = [q[0] for q in pts], [q[1] for q in pts]
    cx, cy = (min(xs_) + max(xs_)) / 2, (min(ys_) + max(ys_)) / 2
    rx, ry = (max(xs_) - min(xs_)) / 2 + pad, (max(ys_) - min(ys_)) / 2 + pad
    return (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" fill-opacity="{op}" '
            f'stroke="{col}" stroke-opacity=".75" stroke-width="{sw}" stroke-dasharray="{dash}"/>')


ARROW = (f'<defs><marker id="arrL" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
         f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>')


def big_arrow(x1, y1, x2, y2, label=None, lx=None, ly=None, anchor="middle"):
    g = [f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{MUTED}" stroke-width="1.6" marker-end="url(#arrL)"/>']
    if label:
        g.append(text(lx if lx is not None else (x1 + x2) / 2, ly if ly is not None else min(y1, y2) - 8, label, 10, MUTED, "400", anchor))
    return g


# ---------------------------------------------------------------- the four-point example and linkage
M = [[0, 1.1, 2, 2.2], [1.1, 0, 3, 2.2], [2, 3, 0, 2.5], [2.2, 2.2, 2.5, 0]]
X4 = [1, 2, 3, 4]
D4 = {frozenset([i + 1, j + 1]): M[i][j] for i in range(4) for j in range(4) if i != j}

SINGLE = lambda d12, d13, d23, n1, n2, n3: min(d13, d23)
COMPLETE = lambda d12, d13, d23, n1, n2, n3: max(d13, d23)
AVERAGE = lambda d12, d13, d23, n1, n2, n3: (n1 * d13 + n2 * d23) / (n1 + n2)
# Lance-Williams centroid linkage, on squared Euclidean distances
CENTROID = lambda d12, d13, d23, n1, n2, n3: (n1 * d13 + n2 * d23) / (n1 + n2) - n1 * n2 * d12 / (n1 + n2) ** 2


def linkage(names, d, rule):
    """Plain linkage: returns the set of clusters and the list of merges. Asserts there are no ties."""
    act = [frozenset([x]) for x in names]
    D = {frozenset([a, b]): d[frozenset([next(iter(a)), next(iter(b))])] for a, b in itertools.combinations(act, 2)}
    tree, merges = set(act), []
    while len(act) > 1:
        pairs = sorted(itertools.combinations(act, 2), key=lambda p: D[frozenset(p)])
        assert len(pairs) == 1 or D[frozenset(pairs[1])] > D[frozenset(pairs[0])], "tie in linkage"
        a, b = pairs[0]
        t = a | b
        merges.append(t)
        tree.add(t)
        act = [c for c in act if c not in (a, b)]
        for c in act:
            D[frozenset([t, c])] = rule(D[frozenset([a, b])], D[frozenset([a, c])], D[frozenset([b, c])], len(a), len(b), len(c))
        act.append(t)
    return tree, merges


def locally_separated(C, names, d):
    out = [z for z in names if z not in C]
    return all(d[frozenset([x, y])] < d[frozenset([x, z])] for x in C for y in C if x != y for z in out)


def all_locally_separated(names, d):
    return {frozenset(C) for r in range(2, len(names)) for C in itertools.combinations(names, r) if locally_separated(C, names, d)}


VALID4 = all_locally_separated(X4, D4)
assert VALID4 == {frozenset({1, 2})}
T_single, m_single = linkage(X4, D4, SINGLE)
T_complete, m_complete = linkage(X4, D4, COMPLETE)
T_average, m_average = linkage(X4, D4, AVERAGE)
assert m_single == [frozenset({1, 2}), frozenset({1, 2, 3}), frozenset({1, 2, 3, 4})]
assert m_complete == m_average == [frozenset({1, 2}), frozenset({1, 2, 4}), frozenset({1, 2, 3, 4})]
# the dissimilarity from {x1, x2} to x3 and x4 after the first merge
after = {name: (rule(1.1, 2, 3, 1, 1, 1), rule(1.1, 2.2, 2.2, 1, 1, 1)) for name, rule in
         [("single", SINGLE), ("average", AVERAGE), ("complete", COMPLETE)]}
assert after == {"single": (2, 2.2), "average": (2.5, 2.2), "complete": (3, 2.2)}


# ---------------------------------------------------------------- Figure 1: the linkage rule decides
W, H = 720, 272
svg = head(W, H, "Different linkage rules build different trees from the same data",
           "Three panels. (a) A 4 by 4 dissimilarity matrix on points x1 to x4. "
           "(b) After x1 and x2 merge, the new cluster is 2.2 from x4 under every rule, but 2, 2.5 or 3 from x3 under single, average or complete linkage. "
           "(c) Single linkage then merges x3, while average and complete linkage merge x4, giving two different trees.", ARROW)
PW, PH, oy = 226, 222, 12

# (a) the matrix
ox = 12
svg += panel(ox, oy, PW, PH, "(a) Dissimilarities")
cell, mx, my = 38, ox + 44, oy + 44
for i in range(4):
    svg.append(text(mx - 14, my + i * cell + 23, xs(i + 1), 12, MUTED, "600", "middle"))
    svg.append(text(mx + i * cell + 19, my - 10, xs(i + 1), 12, MUTED, "600", "middle"))
    for j in range(4):
        v = M[i][j]
        shade = 0.06 + 0.55 * (1 - (v - 1) / 2.2) if i != j else 0
        svg.append(f'<rect x="{mx + j * cell}" y="{my + i * cell}" width="{cell}" height="{cell}" fill="{TEAL}" fill-opacity="{shade:.2f}" stroke="{PANEL}" stroke-width="2"/>')
        svg.append(text(mx + j * cell + 19, my + i * cell + 23, f"{v:g}" if i != j else "0", 12, INK if i != j else MUTED, "400", "middle"))
svg.append(text(ox + PW / 2, oy + PH - 12, "darker = closer", 10, MUTED, "400", "middle"))

# (b) the dissimilarity from the new cluster {x1, x2}
ox = 12 + PW + 12
svg += panel(ox, oy, PW, PH, "(b) After merging " + xs(1) + " and " + xs(2))
svg.append(text(ox + 16, oy + 28, "Dissimilarity from {" + xs(1) + ", " + xs(2) + "}:", 11, INK, "600"))
svg.append(dot((ox + 22, oy + 45), TEAL, r=4))
svg.append(text(ox + 32, oy + 49, "to " + xs(3) + ": depends on the rule", 10.5, TEAL, "400"))
svg.append(f'<path d="M{ox + 22} {oy + 58}v12" stroke="{AMBER}" stroke-width="1.6" stroke-dasharray="3 2"/>')
svg.append(text(ox + 32, oy + 68, "to " + xs(4) + ": 2.2 for every rule", 10.5, AMBER, "400"))
lo, hi = 1.8, 3.2
L, R = ox + 22, ox + PW - 22
sx = lambda v: L + (v - lo) / (hi - lo) * (R - L)
ya = oy + 132
svg.append(f'<path d="M{L} {ya}H{R}" stroke="{GREY}" stroke-width="1.2"/>')
for v in [2, 2.5, 3]:
    svg.append(f'<path d="M{sx(v):.1f} {ya}v4" stroke="{GREY}" stroke-width="1.2"/>')
    svg.append(text(sx(v), ya + 16, f"{v:g}", 10, MUTED, "400", "middle"))
x4v = sx(2.2)
svg.append(f'<path d="M{x4v:.1f} {ya - 40}V{ya + 6}" stroke="{AMBER}" stroke-width="1.6" stroke-dasharray="4 3"/>')
for name, v in [("single", 2), ("average", 2.5), ("complete", 3)]:
    svg.append(dot((sx(v), ya - 14), TEAL, r=5))
    svg.append(text(sx(v), ya - 26, name, 10, TEAL, "600", "middle"))
svg.append(text(ox + PW / 2, ya + 42, "Single linkage finds " + xs(3) + " closer", 10.5, INK, "400", "middle"))
svg.append(text(ox + PW / 2, ya + 56, "and merges it next; average and", 10.5, INK, "400", "middle"))
svg.append(text(ox + PW / 2, ya + 70, "complete linkage merge " + xs(4) + " next.", 10.5, INK, "400", "middle"))


def tree(ox, oy, order, joins, cols, w=180, h=120, bad=None):
    """A small dendrogram. order: leaf order; joins: list of (members, level 1..3) bottom-up."""
    g = []
    lx = {k: ox + 18 + i * (w - 36) / (len(order) - 1) for i, k in enumerate(order)}
    yl = oy + h
    lev = lambda L_: oy + h - L_ * (h - 10) / 3
    pos = {frozenset([k]): (lx[k], yl) for k in order}
    for members, L_ in joins:
        members = frozenset(members)
        kids = [c for c in pos if c < members and not any(c < o < members for o in pos)]
        xs_ = [pos[c][0] for c in kids]
        y = lev(L_)
        col = cols.get(members, INK)
        dash = ' stroke-dasharray="4 3"' if bad and members in bad else ""
        g.append(f'<path d="M{min(xs_):.1f} {y:.1f}H{max(xs_):.1f}" stroke="{col}" stroke-width="2.2" stroke-linecap="round"{dash}/>')
        for c in kids:
            g.append(f'<path d="M{pos[c][0]:.1f} {y:.1f}V{pos[c][1]:.1f}" stroke="{col}" stroke-width="2.2" stroke-linecap="round"{dash}/>')
        pos[members] = (sum(xs_) / len(xs_), y)
    root = frozenset(order)
    g.append(f'<path d="M{pos[root][0]:.1f} {pos[root][1]:.1f}v-9" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')
    for k in order:
        g.append(dot((lx[k], yl), INK, r=4))
        g.append(text(lx[k], yl + 18, xs(k), 12, INK, "600", "middle"))
    return g, pos


# (c) the two trees
ox = 12 + 2 * (PW + 12)
svg += panel(ox, oy, PW, PH, "(c) Two different trees")
g, _ = tree(ox + 10, oy + 40, [1, 2, 3, 4], [({1, 2}, 1), ({1, 2, 3}, 2), ({1, 2, 3, 4}, 3)], {frozenset({1, 2}): TEAL}, w=100, h=110)
svg += g
g, _ = tree(ox + 116, oy + 40, [1, 2, 4, 3], [({1, 2}, 1), ({1, 2, 4}, 2), ({1, 2, 3, 4}, 3)], {frozenset({1, 2}): TEAL}, w=100, h=110)
svg += g
svg.append(text(ox + 60, oy + 196, "single", 11, INK, "600", "middle"))
svg.append(text(ox + 166, oy + 196, "average, complete", 11, INK, "600", "middle"))
svg.append("</svg>")
open(f"{OUT}/linkage-rules.svg", "w").write("\n".join(svg) + "\n")


# ---------------------------------------------------------------- Figure 3: locally well-separated clusters
def pdist(P):
    return {frozenset([a, b]): math.dist(P[a], P[b]) for a in P for b in P if a != b}


W, H = 720, 272
svg = head(W, H, "Locally well-separated clusters",
           "Three panels. (a) A cluster in which, seen from a member x, every other member is closer than any point outside; the same holds for every member. "
           "(b) A stretched-out group: from its end point y, an outside point z is closer than the far end w, so the group is not locally well separated. "
           "(c) All the locally well-separated clusters of a small data set. They are nested, and one of them splits into three parts at once.", ARROW)
PW, PH, oy = 226, 222, 12

# (a) a locally well-separated cluster
ox = 12
svg += panel(ox, oy, PW, PH, "(a) Locally well separated")
A_in = {"x": (70, 92), "m1": (98, 78), "m2": (106, 108), "m3": (80, 124), "m4": (56, 116)}
A_out = {"o1": (176, 58), "o2": (160, 104), "o3": (190, 140), "o4": (150, 170)}
PA = {**A_in, **A_out}
dA = pdist(PA)
assert locally_separated(list(A_in), list(PA), dA)
near = min(A_out, key=lambda z: dA[frozenset(["x", z])])
q = lambda k: (ox + PA[k][0], oy + PA[k][1])
svg.append(ellipse_around([q(k) for k in A_in], TEAL, pad=13))
for k in A_in:
    if k != "x":
        svg.append(seg(q("x"), q(k), TEAL))
svg.append(seg(q("x"), q(near), MUTED, "4 3"))
for k in A_in:
    svg.append(dot(q(k), TEAL))
for k in A_out:
    svg.append(dot(q(k), GREY))
svg.append(text(q("x")[0] - 12, q("x")[1] + 4, '<tspan font-style="italic">x</tspan>', 12, INK, "600", "middle"))
svg.append(text(ox + PW / 2, oy + PH - 28, "From each member, the other members", 10.5, INK, "400", "middle"))
svg.append(text(ox + PW / 2, oy + PH - 14, "are closer than any outside point.", 10.5, INK, "400", "middle"))

# (b) not locally well separated: a stretched-out group
ox = 12 + PW + 12
svg += panel(ox, oy, PW, PH, "(b) Not locally well separated")
B_in = {"y": (40, 104), "b1": (78, 98), "b2": (116, 94), "b3": (154, 92), "w": (190, 90)}
B_out = {"z": (48, 158), "o2": (170, 150)}
PB = {**B_in, **B_out}
dB = pdist(PB)
assert not locally_separated(list(B_in), list(PB), dB)
assert dB[frozenset(["y", "z"])] < dB[frozenset(["y", "w"])]
q = lambda k: (ox + PB[k][0], oy + PB[k][1])
svg.append(ellipse_around([q(k) for k in B_in], GREY, pad=13, op=0.06))
svg.append(seg(q("y"), q("w"), TEAL))
svg.append(seg(q("y"), q("z"), RED, "4 3", w=2))
for k in B_in:
    svg.append(dot(q(k), TEAL))
for k in B_out:
    svg.append(dot(q(k), GREY))
for k, dx, dy in [("y", -4, -12), ("w", 4, -12), ("z", 11, 4)]:
    svg.append(text(q(k)[0] + dx, q(k)[1] + dy, f'<tspan font-style="italic">{k}</tspan>', 12, INK, "600", "middle"))
svg.append(text(ox + PW / 2, oy + PH - 28, f"From <tspan font-style='italic'>y</tspan>, the outside point <tspan font-style='italic'>z</tspan> is closer", 10.5, INK, "400", "middle"))
svg.append(text(ox + PW / 2, oy + PH - 14, "than the far end <tspan font-style='italic'>w</tspan> of the group.", 10.5, INK, "400", "middle"))

# (c) all the locally well-separated clusters of a small data set
ox = 12 + 2 * (PW + 12)
svg += panel(ox, oy, PW, PH, "(c) All of them form a hierarchy")
PC = {"a": (30, 62), "b": (42, 68), "c": (80, 64), "d": (92, 58), "e": (60, 110),
      "f": (156, 72), "g": (168, 80), "h": (172, 124)}
dC = pdist(PC)
VALIDC = all_locally_separated(list(PC), dC)
assert VALIDC == {frozenset(s) for s in ["ab", "cd", "fg", "fgh", "abcde"]}
q = lambda k: (ox + 8 + PC[k][0], oy + 30 + PC[k][1])
svg.append(ellipse_around([q(k) for k in "abcde"], TEAL, pad=16))
svg.append(ellipse_around([q(k) for k in "fgh"], AMBER, pad=15))
for grp, col in [("ab", TEAL), ("cd", TEAL), ("fg", AMBER)]:
    svg.append(ellipse_around([q(k) for k in grp], col, pad=8, dash="2 3", op=0.14))
for k in PC:
    svg.append(dot(q(k), TEAL if k in "abcde" else AMBER))
svg.append(text(ox + PW / 2, oy + PH - 28, "Nested, but not always in pairs:", 10.5, INK, "400", "middle"))
svg.append(text(ox + PW / 2, oy + PH - 14, "the teal cluster splits into three parts.", 10.5, INK, "400", "middle"))
svg.append("</svg>")
open(f"{OUT}/local-separation.svg", "w").write("\n".join(svg) + "\n")


# ---------------------------------------------------------------- pruning (Figure 3 of the overview page)
W, H = 720, 244
svg = head(W, H, "Pruning makes the trees of different linkage rules agree",
           "Three panels. (a) The single linkage tree of the four-point example contains the cluster {x1, x2, x3}, which is not locally well separated. "
           "(b) The average and complete linkage tree contains {x1, x2, x4}, which is not locally well separated either. "
           "(c) Removing these clusters gives the same tree in both cases: x1 and x2 merge, then all four points merge at once.", ARROW)
PW, PH, oy = 226, 196, 12
cols = {frozenset({1, 2}): TEAL, frozenset({1, 2, 3}): RED, frozenset({1, 2, 4}): RED}
bad = {frozenset({1, 2, 3}), frozenset({1, 2, 4})}
assert all(not locally_separated(c, X4, D4) for c in bad)
for ix, (order, joins, label, note1, note2) in enumerate([
        ([1, 2, 3, 4], [({1, 2}, 1), ({1, 2, 3}, 2), ({1, 2, 3, 4}, 3)], "(a) Single linkage",
         xs(2) + " is closer to " + xs(4) + " (2.2)", "than to " + xs(3) + " (3)"),
        ([1, 2, 4, 3], [({1, 2}, 1), ({1, 2, 4}, 2), ({1, 2, 3, 4}, 3)], "(b) Average, complete",
         xs(1) + " is closer to " + xs(3) + " (2)", "than to " + xs(4) + " (2.2)")]):
    ox = 12 + ix * (PW + 12)
    svg += panel(ox, oy, PW, PH, label)
    g, pos = tree(ox + 33, oy + 26, order, joins, cols, w=160, h=104, bad=bad)
    svg += g
    members = joins[1][0]
    px, py = pos[frozenset(members)]
    svg.append(f'<path d="M{px - 6:.1f} {py - 6:.1f}l12 12M{px + 6:.1f} {py - 6:.1f}l-12 12" stroke="{RED}" stroke-width="2.4" stroke-linecap="round"/>')
    svg.append(text(ox + PW / 2, oy + PH - 30, note1, 10.5, RED, "400", "middle"))
    svg.append(text(ox + PW / 2, oy + PH - 16, note2, 10.5, RED, "400", "middle"))
ox = 12 + 2 * (PW + 12)
svg += panel(ox, oy, PW, PH, "(c) After pruning: the same tree")
pruned = {c for c in T_single if c in VALID4 or len(c) in (1, 4)}
assert pruned == {c for c in T_complete if c in VALID4 or len(c) in (1, 4)} == {c for c in T_average if c in VALID4 or len(c) in (1, 4)}
g, _ = tree(ox + 33, oy + 26, [1, 2, 3, 4], [({1, 2}, 1), ({1, 2, 3, 4}, 3)], cols, w=160, h=104)
svg += g
svg.append(text(ox + PW / 2, oy + PH - 30, "Not binary: three branches", 10.5, INK, "400", "middle"))
svg.append(text(ox + PW / 2, oy + PH - 16, "meet at the top.", 10.5, INK, "400", "middle"))
svg.append("</svg>")
open(f"{OUT}/pruning.svg", "w").write("\n".join(svg) + "\n")


# ---------------------------------------------------------------- Figure 4: the two conditions
W, H = 720, 340
svg = head(W, H, "The two conditions on a linkage rule",
           "Three panels. (a) Monotonicity across merges: A, B and C are closer to one another than to D; after A and B merge, the merged cluster and C are still closer to each other than to D. "
           "(b) Dominance preservation: A and B are closer to each other than to C or D; after C and D merge, A and B are still closer to each other than to the merged cluster. "
           "(c) Centroid linkage breaks the second condition: the centroid of C and D lands closer to A than B is, so A joins C and D and the cluster {A, B} is never formed.", ARROW)
PW, PH, oy = 226, 292, 12


def blob(c, r, col, label, lab_dx=0, lab_dy=0):
    g = [f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r}" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".8" stroke-width="1.4"/>']
    g.append(text(c[0] + lab_dx, c[1] + 4.5 + lab_dy, label, 12, col, "700", "middle"))
    return g


def oval(c1, c2, r, col, label):
    (x1, y1), (x2, y2) = c1, c2
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    rx = math.dist(c1, c2) / 2 + r
    return [f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{r}" transform="rotate({ang:.1f} {cx:.1f} {cy:.1f})" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".8" stroke-width="1.4"/>',
            text(cx, cy + 4.5, label, 12, col, "700", "middle")]


def gap(a, b, ra, rb, col, dash=None, w=1.6):
    """segment between the rims of two circles"""
    d = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    return seg((a[0] + ux * ra, a[1] + uy * ra), (b[0] - ux * rb, b[1] - uy * rb), col, dash, w)


def two_lines(ox, y, l1, l2, col=INK):
    return [text(ox + PW / 2, y, l1, 10.5, col, "400", "middle"), text(ox + PW / 2, y + 14, l2, 10.5, col, "400", "middle")]


R0 = 13
# (a) monotonicity across merges
ox = 12
svg += panel(ox, oy, PW, PH, "(a) Monotonicity across merges")
svg.append(text(ox + 14, oy + 22, "Before", 11, MUTED, "600"))
A, B, C, Dp = (ox + 44, oy + 52), (ox + 44, oy + 104), (ox + 92, oy + 78), (ox + 190, oy + 78)
for p, q_, dsh in [(A, C, None), (B, C, None), (C, Dp, "4 3"), (A, Dp, "4 3"), (B, Dp, "4 3")]:
    svg.append(gap(p, q_, R0, R0, TEAL if dsh is None else MUTED, dsh))
for p, lab in [(A, "A"), (B, "B"), (C, "C")]:
    svg += blob(p, R0, TEAL, lab)
svg += blob(Dp, R0, AMBER, "D")
svg += big_arrow(ox + 113, oy + 128, ox + 113, oy + 150, "merge A and B", ox + 122, oy + 143, "start")
svg.append(text(ox + 14, oy + 162, "After", 11, MUTED, "600"))
AB, C2, D2 = (ox + 50, oy + 196), (ox + 104, oy + 196), (ox + 190, oy + 196)
svg.append(gap(AB, C2, 22, R0, TEAL))
svg.append(gap(C2, D2, R0, R0, MUTED, "4 3"))
svg.append(f'<path d="M{AB[0]:.1f} {AB[1] + 22:.1f}C{AB[0] + 40:.1f} {AB[1] + 46:.1f} {D2[0] - 40:.1f} {D2[1] + 46:.1f} {D2[0]:.1f} {D2[1] + R0:.1f}" fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="4 3"/>')
svg.append(f'<ellipse cx="{AB[0]}" cy="{AB[1]}" rx="22" ry="19" fill="{TEAL}" fill-opacity=".14" stroke="{TEAL}" stroke-opacity=".8" stroke-width="1.4"/>')
svg.append(text(AB[0], AB[1] + 4.5, "A∪B", 12, TEAL, "700", "middle"))
svg += blob(C2, R0, TEAL, "C")
svg += blob(D2, R0, AMBER, "D")
svg += two_lines(ox, oy + PH - 30, "A∪B is still closer to C than to D,", "and C closer to A∪B than to D.")

# (b) dominance preservation
ox = 12 + PW + 12
svg += panel(ox, oy, PW, PH, "(b) Dominance preservation")
svg.append(text(ox + 14, oy + 22, "Before", 11, MUTED, "600"))
A, B, C, Dp = (ox + 50, oy + 60), (ox + 50, oy + 104), (ox + 150, oy + 50), (ox + 178, oy + 104)
svg.append(gap(A, B, R0, R0, TEAL))
for p in (A, B):
    for q_ in (C, Dp):
        svg.append(gap(p, q_, R0, R0, MUTED, "4 3"))
svg += blob(A, R0, TEAL, "A")
svg += blob(B, R0, TEAL, "B")
svg += blob(C, R0, AMBER, "C")
svg += blob(Dp, R0, AMBER, "D")
svg += big_arrow(ox + 113, oy + 128, ox + 113, oy + 150, "merge C and D", ox + 122, oy + 143, "start")
svg.append(text(ox + 14, oy + 162, "After", 11, MUTED, "600"))
A2, B2 = (ox + 50, oy + 180), (ox + 50, oy + 224)
CD = ((ox + 150, oy + 186), (ox + 176, oy + 214))
svg.append(gap(A2, B2, R0, R0, TEAL))
mid = ((CD[0][0] + CD[1][0]) / 2, (CD[0][1] + CD[1][1]) / 2)
svg.append(gap(A2, mid, R0, 26, MUTED, "4 3"))
svg.append(gap(B2, mid, R0, 26, MUTED, "4 3"))
svg += blob(A2, R0, TEAL, "A")
svg += blob(B2, R0, TEAL, "B")
svg += oval(CD[0], CD[1], 15, AMBER, "C∪D")
svg += two_lines(ox, oy + PH - 30, "A and B are still closer to each other", "than to C∪D.")

# (c) centroid linkage breaks the second condition (real Euclidean geometry, checked below)
ox = 12 + 2 * (PW + 12)
svg += panel(ox, oy, PW, PH, "(c) Centroid linkage breaks (b)")
G = {"A": (0, 0), "B": (0, -2.1), "C": (-1, 2), "D": (1, 2)}
sq = lambda p, q_: (p[0] - q_[0]) ** 2 + (p[1] - q_[1]) ** 2
dG = {frozenset([a, b]): sq(G[a], G[b]) for a in G for b in G if a != b}
assert all_locally_separated(list(G), dG) == {frozenset("AB"), frozenset("CD")}
T_c, m_c = linkage(list(G), dG, CENTROID)
assert m_c[0] == frozenset("CD") and m_c[1] == frozenset("ACD") and frozenset("AB") not in T_c
for rule in (SINGLE, COMPLETE, AVERAGE):
    assert frozenset("AB") in linkage(list(G), dG, rule)[0]
cen = (0, 2)
assert math.dist(G["A"], cen) < math.dist(G["A"], G["B"]) < min(math.dist(G["A"], G["C"]), math.dist(G["B"], G["C"]))
s, cx0, cy0 = 34, ox + PW / 2, oy + 118
P = lambda p: (cx0 + s * p[0], cy0 - s * p[1])
svg.append(seg(P(G["A"]), P(G["B"]), TEAL, w=2))
svg.append(seg(P(G["A"]), P(G["C"]), MUTED, "4 3"))
svg.append(seg(P(G["A"]), P(G["D"]), MUTED, "4 3"))
svg.append(seg(P(G["A"]), P(cen), RED, "4 3", w=2))
svg.append(seg(P(G["C"]), P(G["D"]), AMBER, w=1.2))
for k in "AB":
    svg.append(dot(P(G[k]), TEAL, r=5))
for k in "CD":
    svg.append(dot(P(G[k]), AMBER, r=5))
cp = P(cen)
svg.append(f'<path d="M{cp[0] - 5:.1f} {cp[1] - 5:.1f}l10 10M{cp[0] + 5:.1f} {cp[1] - 5:.1f}l-10 10" stroke="{RED}" stroke-width="2.2" stroke-linecap="round"/>')
for k, dx, dy in [("A", 14, 5), ("B", 14, 5), ("C", -14, 5), ("D", 14, 5)]:
    svg.append(text(P(G[k])[0] + dx, P(G[k])[1] + dy, k, 12, TEAL if k in "AB" else AMBER, "700", "middle"))
svg.append(text(cp[0], cp[1] - 10, "centroid of C∪D", 10, RED, "600", "middle"))
svg += two_lines(ox, oy + PH - 44, "The centroid of C∪D is closer to A", "than B is, so A joins C∪D")
svg.append(text(ox + PW / 2, oy + PH - 16, "and {A, B} is never formed.", 10.5, INK, "400", "middle"))
svg.append("</svg>")
open(f"{OUT}/linkage-conditions.svg", "w").write("\n".join(svg) + "\n")
print("ok")
