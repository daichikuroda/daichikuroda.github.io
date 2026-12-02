// Interactive linkage demo for /research/linkage/ (markup: _includes/linkage-demo.liquid).
// Builds a single, average or complete linkage tree step by step, marks the clusters that are
// locally well separated (every member is closer to every other member than to any point outside),
// and optionally prunes the others. The points can be dragged.
(function () {
  "use strict";

  const root = document.querySelector("[data-linkage-demo]");
  if (!root) return;

  const NS = "http://www.w3.org/2000/svg";
  // Four groups: top left, top right, a chain of three points going down, and a bottom group.
  // No two pairwise distances are equal, so the merge order has no ties.
  const BASE = [
    [15.0, 13.5],
    [21.9, 9.1],
    [19.2, 21.2],
    [26.4, 19.2],
    [76.5, 11.8],
    [83.7, 15.8],
    [78.0, 22.6],
    [87.5, 9.7],
    [33.9, 33.0],
    [41.9, 41.6],
    [52.2, 49.9],
    [63.9, 58.6],
    [72.1, 62.7],
    [68.9, 68.8],
  ];
  const N = BASE.length;
  const RULE_NAMES = { single: "single", average: "average", complete: "complete" };

  const scatter = root.querySelector("[data-ld-scatter]");
  const tree = root.querySelector("[data-ld-tree]");
  const slider = root.querySelector("[data-ld-slider]");
  const stepOut = root.querySelector("[data-ld-stepout]");
  const status = root.querySelector("[data-ld-status]");
  const playBtn = root.querySelector("[data-ld-play]");
  const pruneBox = root.querySelector("[data-ld-prune]");
  const resetBtn = root.querySelector("[data-ld-reset]");
  const ruleBtns = Array.from(root.querySelectorAll("[data-rule]"));

  let pts = BASE.map((p) => p.slice());
  let rule = "single";
  let step = 0;
  let hover = null; // members of the tree node under the pointer
  let timer = null;
  let model = null;

  slider.max = String(N - 1);

  const dist = (i, j) => Math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]);

  // ---------------------------------------------------------------- linkage
  function linkage() {
    // clusters: ids 0..N-1 are points, N.. are merges; d holds dissimilarities between active clusters
    const members = [];
    for (let i = 0; i < N; i++) members.push([i]);
    const d = new Map();
    const key = (a, b) => (a < b ? a + "," + b : b + "," + a);
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) d.set(key(i, j), dist(i, j));
    let active = members.map((_, i) => i);
    const merges = [];
    while (active.length > 1) {
      let best = null;
      for (let x = 0; x < active.length; x++)
        for (let y = x + 1; y < active.length; y++) {
          const v = d.get(key(active[x], active[y]));
          if (best === null || v < best.v) best = { a: active[x], b: active[y], v };
        }
      const id = members.length;
      const na = members[best.a].length;
      const nb = members[best.b].length;
      members.push(members[best.a].concat(members[best.b]));
      merges.push({ id, a: best.a, b: best.b, height: best.v, members: members[id] });
      active = active.filter((c) => c !== best.a && c !== best.b);
      for (const c of active) {
        const da = d.get(key(best.a, c));
        const db = d.get(key(best.b, c));
        let v;
        if (rule === "single") v = Math.min(da, db);
        else if (rule === "complete") v = Math.max(da, db);
        else v = (na * da + nb * db) / (na + nb);
        d.set(key(id, c), v);
      }
      active.push(id);
    }
    for (const m of merges) m.valid = m.members.length === N || locallySeparated(m.members);
    return { members, merges };
  }

  function locallySeparated(C) {
    const inside = new Set(C);
    const outside = [];
    for (let z = 0; z < N; z++) if (!inside.has(z)) outside.push(z);
    for (const x of C) {
      let far = 0;
      for (const y of C) if (y !== x) far = Math.max(far, dist(x, y));
      for (const z of outside) if (dist(x, z) <= far) return false;
    }
    return true;
  }

  // leaf order and x positions from the full tree
  function layout(m) {
    const order = [];
    const visit = (c) => {
      if (c < N) order.push(c);
      else {
        const mg = m.merges[c - N];
        visit(mg.a);
        visit(mg.b);
      }
    };
    visit(N + m.merges.length - 1);
    const x = {};
    order.forEach((leaf, i) => (x[leaf] = 22 + (i * (320 - 44)) / (N - 1)));
    return x;
  }

  function recompute() {
    model = linkage();
    model.leafX = layout(model);
  }

  // ---------------------------------------------------------------- drawing helpers
  function el(name, attrs, parent) {
    const e = document.createElementNS(NS, name);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  function hull(points) {
    const p = points.slice().sort((u, v) => u[0] - v[0] || u[1] - v[1]);
    if (p.length < 3) return p;
    const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lower = [];
    for (const q of p) {
      while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], q) <= 0) lower.pop();
      lower.push(q);
    }
    const upper = [];
    for (let i = p.length - 1; i >= 0; i--) {
      const q = p[i];
      while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], q) <= 0) upper.pop();
      upper.push(q);
    }
    return lower.slice(0, -1).concat(upper.slice(0, -1));
  }

  // ---------------------------------------------------------------- render
  function render() {
    const built = model.merges.slice(0, step);
    const newest = step > 0 ? model.merges[step - 1] : null;
    const prune = pruneBox.checked;

    // active clusters after `step` merges
    const parent = {};
    for (const m of built) parent[m.a] = parent[m.b] = m.id;
    const top = (c) => (parent[c] === undefined ? c : top(parent[c]));
    const clusterOf = {};
    for (let i = 0; i < N; i++) clusterOf[i] = top(i);

    // scatter: every cluster formed so far, largest first, so that nested clusters show on top
    scatter.textContent = "";
    const level = {};
    for (let i = 0; i < N; i++) level[i] = 0;
    for (const m of model.merges) level[m.id] = 1 + Math.max(level[m.a], level[m.b]);
    const drawn = built.filter((m) => m.members.length < N && (!prune || m.valid)).sort((u, v) => v.members.length - u.members.length);
    for (const m of drawn) {
      const col = m.valid ? "var(--accent)" : "var(--faint)";
      const active = clusterOf[m.members[0]] === m.id;
      const op = newest && newest.id === m.id ? 0.34 : active ? 0.2 : 0.1;
      el(
        "polygon",
        {
          points: hull(m.members.map((i) => pts[i]))
            .map((q) => q.join(","))
            .join(" "),
          style: `fill: ${col}; stroke: ${col}; fill-opacity: ${op}; stroke-opacity: ${op}`,
          "stroke-width": 4 + 2.2 * level[m.id],
          "stroke-linejoin": "round",
          "stroke-linecap": "round",
        },
        scatter
      );
    }
    const hoverSet = new Set(hover || []);
    for (let i = 0; i < N; i++) {
      const c = el(
        "circle",
        {
          cx: pts[i][0],
          cy: pts[i][1],
          r: 1.7,
          style: hoverSet.has(i) ? "fill: var(--accent); stroke: var(--accent-strong); stroke-width: 0.8" : "fill: var(--fg)",
          "data-i": i,
        },
        scatter
      );
      c.style.cursor = "grab";
    }

    // tree
    tree.textContent = "";
    const base = 232;
    const topY = 16;
    const hmax = model.merges[model.merges.length - 1].height;
    const y = (h) => base - (h / hmax) * (base - topY);
    const X = Object.assign({}, model.leafX);
    const Y = {};
    for (let i = 0; i < N; i++) Y[i] = base;
    for (const m of model.merges) {
      X[m.id] = (X[m.a] + X[m.b]) / 2;
      Y[m.id] = y(m.height);
    }
    const shown = built.filter((m) => !prune || m.valid);
    const shownIds = new Set(shown.map((m) => m.id));
    // children in the drawn tree: skip pruned nodes
    const kids = (c) => {
      if (c < N || shownIds.has(c)) return [c];
      const m = model.merges[c - N];
      return kids(m.a).concat(kids(m.b));
    };
    if (prune) {
      for (const m of shown) {
        const ch = kids(m.a).concat(kids(m.b));
        X[m.id] = ch.reduce((s, c) => s + X[c], 0) / ch.length;
      }
    }
    if (newest && !prune) {
      el("line", { x1: 8, x2: 312, y1: Y[newest.id], y2: Y[newest.id], style: "stroke: var(--line-strong)", "stroke-dasharray": "3 3" }, tree);
    }
    for (const m of shown) {
      const ch = prune ? kids(m.a).concat(kids(m.b)) : [m.a, m.b];
      const isRoot = m.members.length === N;
      const col = m.valid && !isRoot ? "var(--accent)" : "var(--fg)";
      const w = newest && newest.id === m.id ? 3 : 1.8;
      const xs = ch.map((c) => X[c]);
      const g = el("g", { style: `stroke: ${col}; cursor: pointer`, "stroke-width": w, "stroke-linecap": "round", fill: "none" }, tree);
      el("line", { x1: Math.min(...xs), x2: Math.max(...xs), y1: Y[m.id], y2: Y[m.id] }, g);
      for (const c of ch) el("line", { x1: X[c], x2: X[c], y1: Y[m.id], y2: Y[c] }, g);
      // wide invisible target for hovering
      el(
        "rect",
        {
          x: Math.min(...xs) - 3,
          y: Y[m.id] - 6,
          width: Math.max(...xs) - Math.min(...xs) + 6,
          height: 12,
          style: "fill: transparent; stroke: none",
        },
        g
      );
      g.addEventListener("pointerenter", () => {
        hover = m.members;
        render();
      });
      g.addEventListener("pointerleave", () => {
        hover = null;
        render();
      });
    }
    for (let i = 0; i < N; i++) {
      el("circle", { cx: X[i], cy: base, r: 3.2, style: hoverSet.has(i) ? "fill: var(--accent)" : "fill: var(--fg)" }, tree);
    }
    el("text", { x: 8, y: 250, style: "fill: var(--muted); font: 11px var(--sans)" }, tree).textContent =
      "height: dissimilarity at which the clusters merge";

    // controls and status
    slider.value = String(step);
    stepOut.textContent = `${step} / ${N - 1}`;
    ruleBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.rule === rule)));
    if (step === 0) status.textContent = "Start: every point is a cluster of its own.";
    else {
      const sz = (c) => (c < N ? 1 : model.merges[c - N].members.length);
      const p = Math.min(sz(newest.a), sz(newest.b));
      const q = Math.max(sz(newest.a), sz(newest.b));
      const what = q === 1 ? "merges two points" : p === 1 ? `adds a point to a cluster of ${q}` : `merges clusters of ${p} and ${q} points`;
      const v =
        newest.members.length === N
          ? "The tree is complete."
          : newest.valid
            ? "The new cluster is locally well separated."
            : "The new cluster is not locally well separated" + (prune ? ", so pruning removes it." : ".");
      status.textContent = `Step ${step}: ${RULE_NAMES[rule]} linkage ${what}. ${v}`;
    }
  }

  // ---------------------------------------------------------------- interaction
  function setStep(s) {
    step = Math.max(0, Math.min(N - 1, s));
    render();
  }

  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    playBtn.textContent = "Play";
    playBtn.setAttribute("aria-label", "Play");
  }

  playBtn.addEventListener("click", () => {
    if (timer) return stop();
    if (step >= N - 1) setStep(0);
    playBtn.textContent = "Pause";
    playBtn.setAttribute("aria-label", "Pause");
    timer = setInterval(() => {
      if (step >= N - 1) return stop();
      setStep(step + 1);
    }, 800);
  });
  slider.addEventListener("input", () => {
    stop();
    setStep(Number(slider.value));
  });
  ruleBtns.forEach((b) =>
    b.addEventListener("click", () => {
      rule = b.dataset.rule;
      recompute();
      render();
    })
  );
  pruneBox.addEventListener("change", render);
  resetBtn.addEventListener("click", () => {
    pts = BASE.map((p) => p.slice());
    recompute();
    render();
  });

  // dragging points
  let drag = null;
  function toData(ev) {
    const r = scatter.getBoundingClientRect();
    return [Math.max(2, Math.min(98, ((ev.clientX - r.left) / r.width) * 100)), Math.max(2, Math.min(78, ((ev.clientY - r.top) / r.height) * 80))];
  }
  scatter.addEventListener("pointerdown", (ev) => {
    const i = ev.target.getAttribute && ev.target.getAttribute("data-i");
    if (i === null || i === undefined) return;
    drag = Number(i);
    scatter.setPointerCapture(ev.pointerId);
    ev.preventDefault();
  });
  scatter.addEventListener("pointermove", (ev) => {
    if (drag === null) return;
    pts[drag] = toData(ev);
    recompute();
    render();
  });
  const endDrag = () => (drag = null);
  scatter.addEventListener("pointerup", endDrag);
  scatter.addEventListener("pointercancel", endDrag);

  recompute();
  render();
})();
