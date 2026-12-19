#!/usr/bin/env python3
"""usage: score.py <eval-dir> [--set heldout] [--notes ARM] [--pairs CONTROL ARM]

Default: one row per arm with each judge's 0-100 score, the judge gap, the paired
difference from control over tasks with a 95% CI, a verdict, pass^k on the gates,
words and output tokens, and per-criterion means. Then judge disagreements, length
bias, and missing cells. A trial with no output scores 0 and fails its gates
(intention-to-treat); a missing judgment is skipped and listed so a rerun can fill it.
A win needs a CI above zero and a gain larger than the A/A arm's (aa.md) gap.
--notes prints every judge note for an arm.
--pairs writes pairs.md (blind A/B per task, rep 1) and pairs-key.txt for a human read.

Adapted from sorrycc/skills eval-skill (MIT License) for Dark Skill Forge.
"""
import glob
import json
import math
import os
import random
import re
import statistics as st
import sys

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    print(__doc__.strip())
    sys.exit(0 if len(sys.argv) >= 2 else 1)

D = sys.argv[1].rstrip("/")


def arg(flag, n=1):
    if flag not in sys.argv:
        return None
    idx = sys.argv.index(flag) + 1
    vals = sys.argv[idx : idx + n]
    if len(vals) < n:
        sys.exit(f"missing value(s) for {flag}")
    return vals


SET = (arg("--set") or ["tasks"])[0]
O = os.path.join(D, "out", SET)

with open(os.path.join(D, "rubric.md"), encoding="utf-8") as fh:
    rubric = fh.read()
W = {k: int(w) for k, w in re.findall(r"^- ([A-Za-z0-9_]+) \(w(\d+)\)", rubric, re.M)}
G = re.findall(r"^- ([A-Za-z0-9_]+) \(gate\)", rubric, re.M)
if not W and not G:
    sys.exit("rubric.md must define at least one (wN) or (gate) criterion")

with open(os.path.join(D, f"{SET}.txt"), encoding="utf-8") as fh:
    tasks = [line for line in fh.read().splitlines() if line.strip()]
with open(os.path.join(D, "judges.txt"), encoding="utf-8") as fh:
    judges = [line.strip().replace(":", "_").replace("/", "_") for line in fh if line.strip()]

T95 = {
    1: 12.71,
    2: 4.30,
    3: 3.18,
    4: 2.78,
    5: 2.57,
    6: 2.45,
    7: 2.36,
    8: 2.31,
    9: 2.26,
    10: 2.23,
    15: 2.13,
    20: 2.09,
    30: 2.04,
}


def mean(xs):
    return st.mean(xs) if xs else float("nan")


def read_gen(base, ext):
    path = os.path.join(O, "gen", f"{base}.{ext}")
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


gen = {os.path.basename(f)[:-4] for f in glob.glob(os.path.join(O, "gen", "*.txt"))}
variant_arms = {os.path.basename(f)[:-3] for f in glob.glob(os.path.join(D, "variants", "*.md"))}
arms = sorted({b.rsplit(".", 2)[0] for b in gen} | variant_arms)
reps = max((int(b.rsplit(".r", 1)[1]) for b in gen), default=0)
cells = [f"{v}.t{t}.r{r}" for v in arms for t in range(1, len(tasks) + 1) for r in range(1, reps + 1)]

J = {}  # (judge, base) -> parsed reply
for f in glob.glob(os.path.join(O, "judge", "*.json")):
    j, b = os.path.basename(f)[:-5].split("__", 1)
    try:
        with open(f, encoding="utf-8") as fh:
            matches = re.findall(r"\{[^{}]*\}", fh.read())
        if not matches:
            continue
        d = json.loads(matches[-1])
        d["ok"] = all(d.get(g) == "pass" for g in G)
        if not d["ok"]:
            d["s"] = 0.0
        elif W:
            vals = {}
            for k in W:
                val = float(d[k])
                if not (1.0 <= val <= 5.0):
                    raise ValueError(f"criterion {k} out of 1..5 range: {val}")
                vals[k] = val
                d[k] = val
            d["s"] = 100.0 * sum(w * (vals[k] - 1.0) for k, w in W.items()) / (4.0 * sum(W.values()))
        else:
            d["s"] = 100.0
        J[(j, b)] = d
    except Exception:
        pass

if arg("--notes"):
    v = arg("--notes")[0]
    for (j, b), d in sorted(J.items(), key=lambda x: (x[0][1], x[0][0])):
        if b.rsplit(".", 2)[0] == v:
            cell_suffix = ".".join(b.rsplit(".", 2)[1:])
            print(f"{cell_suffix} {j.split('_', 1)[-1]} {d['s']:.0f}: {d.get('note', '')}")
    sys.exit(0)

if arg("--pairs"):
    a, b = arg("--pairs", 2)
    out, key = [], []
    for i, task in enumerate(tasks, 1):
        pair = [a, b]
        random.shuffle(pair)
        key.append(f"task {i}: A={pair[0]} B={pair[1]}")
        out.append(f"## Task {i}\n\n> {task}\n")
        out += [
            f"### {label}\n\n{read_gen(f'{arm}.t{i}.r1', 'txt') or '(no output)'}\n"
            for label, arm in zip("AB", pair)
        ]
    with open(os.path.join(D, "pairs.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    with open(os.path.join(D, "pairs-key.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(key) + "\n")
    print(f"wrote {D}/pairs.md (key in pairs-key.txt)")
    sys.exit(0)


def trial(b):
    if b not in gen:
        return 0.0, False
    ds = [J[(j, b)] for j in judges if (j, b) in J]
    return (mean([d["s"] for d in ds]), all(d["ok"] for d in ds)) if ds else (None, None)


def by_task(v):
    out = []
    for t in range(1, len(tasks) + 1):
        ts = [trial(f"{v}.t{t}.r{r}") for r in range(1, reps + 1)]
        ts = [x for x in ts if x[0] is not None]
        out.append((mean([s for s, _ in ts]), bool(ts) and all(ok for _, ok in ts)))
    return out


def paired(v):
    if "control" not in arms:
        return None
    ds = [
        a[0] - c[0]
        for a, c in zip(by_task(v), by_task("control"))
        if not math.isnan(a[0]) and not math.isnan(c[0])
    ]
    if len(ds) < 2:
        return None
    m = mean(ds)
    sd = st.stdev(ds)
    t_crit = T95[max(k for k in T95 if k <= len(ds) - 1)] if len(ds) <= 31 else 1.96
    h = t_crit * sd / (len(ds) ** 0.5)
    return m, m - h, m + h


aa = paired("aa") if "aa" in arms else None
floor = abs(aa[0]) if aa else 0.0
jn = [j.split("_", 1)[-1][:15] for j in judges]
print(f"{SET}: {len(tasks)} tasks x {reps} trials")
print(
    f"{'arm':12}"
    + "".join(f"{j:>16}" for j in jn)
    + f"{'gap':>6}  {'Δ control [95% CI]':>22} {'verdict':>8}{'pass^k':>7}{'words':>6}{'tok':>6}  "
    + " ".join(f"{k[:6]:>6}" for k in W)
)
for v in arms:
    bs = [c for c in cells if c.startswith(v + ".")]
    per = [mean([J[(j, b)]["s"] for b in bs if (j, b) in J]) for j in judges]
    valid_per = [x for x in per if not math.isnan(x)]
    gap = max(valid_per) - min(valid_per) if valid_per else float("nan")
    p = paired(v)
    if v == "control":
        ci, verdict = "", "base"
    elif p is None:
        ci, verdict = "n/a", ""
    else:
        ci = f"{p[0]:+.1f} [{p[1]:+.1f}, {p[2]:+.1f}]"
        verdict = (
            "floor"
            if v == "aa"
            else "win"
            if p[1] > 0 and p[0] > floor
            else "loss"
            if p[2] < 0
            else "tie"
        )
    pk = f"{sum(ok for _, ok in by_task(v)) / len(tasks):.0%}" if G and tasks else "-"
    words = mean([len(read_gen(b, "txt").split()) for b in bs if b in gen])
    tok = mean([int(read_gen(b, "tok") or 0) for b in bs if b in gen])
    crit = [mean([J[(j, b)][k] for j in judges for b in bs if (j, b) in J and k in J[(j, b)]]) for k in W]
    print(
        f"{v:12}"
        + "".join(f"{x:16.1f}" for x in per)
        + f"{gap:6.1f}  {ci:>22} {verdict:>8}{pk:>7}{words:6.0f}{tok:6.0f}  "
        + " ".join(f"{c:6.1f}" for c in crit)
    )

print("\njudge disagreement > 1 point (fix the criterion wording, then rejudge):")
flag = False
for v in arms:
    bs = [c for c in cells if c.startswith(v + ".")]
    for k in W:
        ms = [mean([J[(j, b)][k] for b in bs if (j, b) in J and k in J[(j, b)]]) for j in judges]
        valid_ms = [m for m in ms if not math.isnan(m)]
        if len(valid_ms) > 1 and max(valid_ms) - min(valid_ms) > 1:
            flag = True
            print(f"  {v} {k}: " + " ".join(f"{n}={m:.1f}" for n, m in zip(jn, ms)))
    fails = [sum(1 for b in bs if (j, b) in J and not J[(j, b)]["ok"]) for j in judges]
    if G and len(set(fails)) > 1:
        flag = True
        print(f"  {v} gate fails: " + " ".join(f"{n}={x}" for n, x in zip(jn, fails)))
if not flag:
    print("  none")

placebo = set()
for v in arms:
    vpath = os.path.join(D, "variants", f"{v}.md")
    if os.path.exists(vpath):
        with open(vpath, encoding="utf-8") as fh:
            body = re.sub(r"(?s)\A---\n.*?\n---\n", "", fh.read()).strip()
        if not body:
            placebo.add(v)

pts = [
    (len(read_gen(b, "txt").split()), d["s"])
    for (j, b), d in J.items()
    if d["ok"] and b.rsplit(".", 2)[0] not in placebo
]
if len(pts) > 2 and len({w for w, _ in pts}) > 1 and len({s for _, s in pts}) > 1:
    print(f"\nlength bias: corr(words, score) = {st.correlation(*zip(*pts)):.2f}")

miss_gen = [c for c in cells if c not in gen]
miss_j = [f"{j}__{b}" for b in cells if b in gen for j in judges if (j, b) not in J]
if miss_gen:
    print(f"\nfailed trials, scored 0 (rerun run.sh to retry): {' '.join(miss_gen)}")
if miss_j:
    print(f"\nmissing judgments, skipped (rerun run.sh to retry): {' '.join(miss_j)}")
