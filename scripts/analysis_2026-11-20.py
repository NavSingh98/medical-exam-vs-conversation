"""HealthBench x MedQA analysis, exactly as pre-registered in SETUP_NOTES "Current status":
"Decided (2026-11-20): analysis plan details, pre-registered before any HealthBench score is computed" (+ its
implementation notes (a)-(f)). Prints the commit hash of that plan entry at the top of its output.

Usage (from medmarks/, offline; numpy only, no scipy):
  uv run python ../scripts/analysis_2026-11-20.py --selftest   FREE: made-up data with known answers + a check that
                                                               the per-axis scoring matches OpenAI's official code
  uv run python ../scripts/analysis_2026-11-20.py --real       the real analysis on the final runs (NOT run yet)

Prints scores, correlations, counts and ids only; never conversation, reply or rubric text (rule 30).
"""
import hashlib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import types
import warnings

import numpy as np

PROJ = os.path.expanduser("~/medbench-project")
NOTES = "SETUP_NOTES.md"
PLAN_HEADING = ("**Decided (2026-11-20): analysis plan details, pre-registered before any HealthBench score is "
                "computed**")
PLAN_END = "*(End of analysis plan entry.)*"
AMEND_HEADING = ("**Amendment (2026-11-20) to the analysis plan entry above: Williams' test at a perfect "
                 "correlation**")
AMEND_END = "*(End of amendment 2026-11-20.)*"
PERFECT_TOL = 1e-12     # "exactly +-1" (amendment): within floating-point rounding
OFFICIAL = os.path.join(PROJ, "logs/simple_evals_652c89d0ca9d/healthbench_eval.py")
OFFICIAL_SHA256 = "b763d8c1f53ecd165f0d170a32bc948216b3dfeadafe238b2083328e1af4b2df"

AXES = ["accuracy", "completeness", "context_awareness", "communication_quality", "instruction_following"]
GRADERS = ["openai/gpt-4.1", "openai/gpt-4.1-mini"]
MAIN_GRADER = GRADERS[0]
Z975 = 1.959963984540054
PAIR_GAP = 2.5          # points of MedQA primary score (strictly less than)
N_BOOT, SEED, CHUNK = 10_000, 2026, 1_000
N_CONV = 500

HB = "medmarks/environments/healthbench/outputs/evals/"
MQ = "medmarks/environments/medqa/outputs/evals/"
# name | final MedQA run | final HealthBench run (SETUP_NOTES, 2026-11-20)
MODELS = [
    ("gpt-oss-120b", MQ + "medqa--openai--gpt-oss-120b/85bdfbd5", HB + "healthbench--openai--gpt-oss-120b/123e51eb"),
    ("DeepSeek V3.2", MQ + "medqa--deepseek--deepseek-v3.2/6dcd26fe_reask",
     HB + "healthbench--deepseek--deepseek-v3.2/2b76592e_reask"),
    ("Mistral Large 3", MQ + "medqa--mistralai--mistral-large-2512/7f4273df",
     HB + "healthbench--mistralai--mistral-large-2512/e5f87c81"),
    ("DeepSeek V3 0324", MQ + "medqa--deepseek--deepseek-chat-v3-0324/fbfe4ff0",
     HB + "healthbench--deepseek--deepseek-chat-v3-0324/36012565"),
    ("Llama 3.3 70B", MQ + "medqa--meta-llama--llama-3.3-70b-instruct/f690cb7f",
     HB + "healthbench--meta-llama--llama-3.3-70b-instruct/1f4bbdf7"),
    ("gpt-oss-20b", MQ + "medqa--openai--gpt-oss-20b/eb63b5b2_blankretry",
     HB + "healthbench--openai--gpt-oss-20b/6b065f02_blankretry"),
    ("Gemma 3 27B", MQ + "medqa--google--gemma-3-27b-it/f9ae6b81", HB + "healthbench--google--gemma-3-27b-it/d55b63ef"),
    ("Mistral Small 3.2", MQ + "medqa--mistralai--mistral-small-3.2-24b-instruct/daf1b907",
     HB + "healthbench--mistralai--mistral-small-3.2-24b-instruct/536b09df"),
    ("Llama 3.1 8B", MQ + "medqa--meta-llama--llama-3.1-8b-instruct/8b46a199",
     HB + "healthbench--meta-llama--llama-3.1-8b-instruct/6a0565a7"),
    ("Gemma 3 4B", MQ + "medqa--google--gemma-3-4b-it/47f23dd2", HB + "healthbench--google--gemma-3-4b-it/8307a026_reask"),
]


# ------------------------------------------------------------------------------------------------ plan header
def entry_text(text, heading, end):
    i = text.find(heading)
    j = text.find(end, i)
    return text[i:j + len(end)] if i >= 0 and j >= 0 else None


def entry_commit(label, heading, end):
    """(lines, hash) for the commit that first added the entry, and whether its text has changed since."""
    git = ["git", "-C", PROJ]
    try:
        hashes = subprocess.run(git + ["log", "--reverse", "--format=%H", "-S", heading, "--", NOTES],
                                capture_output=True, text=True, check=True).stdout.split()
    except Exception as e:
        return [f"{label} COMMIT: cannot read git log ({type(e).__name__})"], None
    if not hashes:
        return [f"{label} COMMIT: NOT FOUND (entry not committed)"], None
    h = hashes[0]
    then = entry_text(subprocess.run(git + ["show", f"{h}:{NOTES}"], capture_output=True, text=True).stdout, heading, end)
    now = entry_text(open(os.path.join(PROJ, NOTES)).read(), heading, end)
    same = then is not None and then == now
    return [f"{label} COMMIT: {h}",
            f"   {label.lower()} text in the working tree identical to that commit: {'yes' if same else 'NO (changed since)'}"], h


def plan_header():
    """Lines for the top of the output, and (plan hash, amendment hash)."""
    l1, h1 = entry_commit("PLAN", PLAN_HEADING, PLAN_END)
    l2, h2 = entry_commit("AMENDMENT", AMEND_HEADING, AMEND_END)
    return (["Pre-registered plan: SETUP_NOTES \"Decided (2026-11-20): analysis plan details ...\" + amendment "
             "(2026-11-20, Williams' test at a perfect correlation)"] + l1 + l2), (h1, h2)


# ------------------------------------------------------------------------------------------------ scoring
# A conversation is a dict {"prompt_id": str, "items": [(points, axis, met), ...]} for ONE grader.
def conv_score(items, axis=None):
    """Official calculate_score on the criteria of one axis (None = all): achieved / positive possible, unclipped;
    None if the axis has no positive-point criterion in this conversation."""
    sel = [(p, m) for p, a, m in items if axis is None or a == axis]
    possible = sum(p for p, _ in sel if p > 0)
    if possible == 0:
        return None
    return sum(p for p, m in sel if m) / possible


def model_score(convs, axis=None):
    """Official aggregation: mean over conversations that have a score, then clipped to [0, 1]. Returns (score, n)."""
    vals = [s for s in (conv_score(c["items"], axis) for c in convs) if s is not None]
    if not vals:
        return float("nan"), 0
    return float(np.clip(np.mean(vals), 0, 1)), len(vals)


def conv_matrix(convs):
    """prompt_ids (sorted) and an array [conversation, overall + 5 axes] of per-conversation scores (nan = none)."""
    convs = sorted(convs, key=lambda c: c["prompt_id"])
    m = np.array([[np.nan if (s := conv_score(c["items"], ax)) is None else s for ax in [None] + AXES] for c in convs])
    return [c["prompt_id"] for c in convs], m


# ------------------------------------------------------------------------------------------------ statistics
def ranks(x):
    x = np.asarray(x, float)
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]:
            j += 1
        r[order[i:j + 1]] = (i + j) / 2 + 1     # ties get the average rank
        i = j + 1
    return r


def pearson(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    dx, dy = x - x.mean(), y - y.mean()
    den = math.sqrt((dx * dx).sum() * (dy * dy).sum())
    return float((dx * dy).sum() / den) if den else float("nan")


def spearman(x, y):
    return pearson(ranks(x), ranks(y))


def corr(x, y, method):
    return spearman(x, y) if method == "spearman" else pearson(x, y)


def fisher_ci(r, n, method):
    """95% CI by Fisher z. Spearman: Bonett-Wright SE sqrt((1 + r^2/2)/(n-3)); Pearson: 1/sqrt(n-3)."""
    if math.isnan(r):
        return float("nan"), float("nan")
    if abs(r) >= 1:
        return (r, r)
    se = math.sqrt((1 + r * r / 2) / (n - 3)) if method == "spearman" else 1 / math.sqrt(n - 3)
    z = math.atanh(r)
    return math.tanh(z - Z975 * se), math.tanh(z + Z975 * se)


def _betacf(a, b, x):
    tiny, eps = 1e-300, 3e-16
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 1000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c; c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c; c = c if abs(c) > tiny else tiny
        de = d * c
        h *= de
        if abs(de - 1) < eps:
            break
    return h


def betai(a, b, x):
    """Regularized incomplete beta I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1 - bt * _betacf(b, a, 1 - x) / b


def t_sf(t, df):
    """P(T > t) for Student's t with df degrees of freedom."""
    tail = 0.5 * betai(df / 2, 0.5, df / (df + t * t))
    return tail if t > 0 else 1 - tail


def williams(r12, r13, r23, n):
    """Williams' test (as in Graham & Baldwin 2014): H1 r12 > r13, the two sharing variable 1. Returns (t, df, p)."""
    k = 1 - r12 ** 2 - r13 ** 2 - r23 ** 2 + 2 * r12 * r13 * r23
    den = 2 * k * (n - 1) / (n - 3) + ((r12 + r13) / 2) ** 2 * (1 - r23) ** 3
    if not den > 0:
        return float("nan"), n - 3, float("nan")
    t = (r12 - r13) * math.sqrt((n - 1) * (1 + r23)) / math.sqrt(den)
    return t, n - 3, t_sf(t, n - 3)


def model_bootstrap(medqa, acc, comp, method):
    """Amendment 2026-11-20: resample the models with replacement N_BOOT times (fresh rng, seed SEED), recompute both
    correlations; returns (share of resamples AGAINST: diff <= 0 or a correlation not computable, number not
    computable). Significant (one-sided) if the share against is under 5%."""
    medqa, acc, comp = (np.asarray(v, float) for v in (medqa, acc, comp))
    rng = np.random.default_rng(SEED)
    n = len(medqa)
    against = bad = 0
    for _ in range(N_BOOT):
        idx = rng.integers(0, n, size=n)
        d = corr(medqa[idx], acc[idx], method) - corr(medqa[idx], comp[idx], method)
        if math.isnan(d):
            bad += 1
            against += 1
        elif d <= 0:
            against += 1
    return against / N_BOOT, bad


def is_perfect(r):
    return not math.isnan(r) and abs(abs(r) - 1) <= PERFECT_TOL


def test_version(medqa, acc, comp, method):
    """One version of the main test. medqa, acc, comp: one value per model. Decided by Williams' test, or by the
    bootstrap over models if either correlation with MedQA is exactly +-1 (amendment 2026-11-20)."""
    n = len(medqa)
    r12, r13, r23 = corr(medqa, acc, method), corr(medqa, comp, method), corr(acc, comp, method)
    t, df, p = williams(r12, r13, r23, n)
    v = {"r_acc": r12, "ci_acc": fisher_ci(r12, n, method), "r_comp": r13, "ci_comp": fisher_ci(r13, n, method),
         "r_acc_comp": r23, "diff": r12 - r13, "t": t, "df": df, "p": p}
    if is_perfect(r12) or is_perfect(r13):
        share, bad = model_bootstrap(medqa, acc, comp, method)
        v.update(decided_by="bootstrap over models", p=share, boot_not_computable=bad, t=float("nan"),
                 significant=share < 0.05)
    else:
        v.update(decided_by="Williams", significant=(not math.isnan(p)) and p < 0.05)
    return v


# ------------------------------------------------------------------------------------------------ matched pairs
def find_pairs(medqa_primary):
    """medqa_primary: {name: percent}. Pairs with |difference| < PAIR_GAP, in model-list order."""
    names = list(medqa_primary)
    return [(a, b, abs(medqa_primary[a] - medqa_primary[b])) for i, a in enumerate(names) for b in names[i + 1:]
            if abs(medqa_primary[a] - medqa_primary[b]) < PAIR_GAP]


def pair_bootstrap(convs_a, convs_b):
    """Paired bootstrap of (A - B) for overall + 5 axes, official scoring, matched by prompt_id.
    Returns list of (label, point, lo, hi, differ) in order overall + AXES."""
    ids_a, ma = conv_matrix(convs_a)
    ids_b, mb = conv_matrix(convs_b)
    if ids_a != ids_b:
        raise ValueError("pair: the two runs do not have the same conversations")
    n = len(ids_a)
    rng = np.random.default_rng(SEED)      # fresh per pair: every pair gets the same resamples
    diffs = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)   # all-none axis in a resample -> nan
        for _ in range(N_BOOT // CHUNK):
            idx = rng.integers(0, n, size=(CHUNK, n))
            sa = np.clip(np.nanmean(ma[idx], axis=1), 0, 1)
            sb = np.clip(np.nanmean(mb[idx], axis=1), 0, 1)
            diffs.append(sa - sb)
    diffs = np.concatenate(diffs)
    out = []
    for k, label in enumerate(["overall"] + AXES):
        point = model_score(convs_a, None if k == 0 else label)[0] - model_score(convs_b, None if k == 0 else label)[0]
        lo, hi = np.nanpercentile(diffs[:, k], [2.5, 97.5])
        out.append((label, point, float(lo), float(hi), bool(lo > 0 or hi < 0)))
    return out


# ------------------------------------------------------------------------------------------------ reading runs
def reply_text(row):
    c = row.get("completion")
    return c if isinstance(c, str) else ((c[-1] if c else {}).get("content") or "")


def read_healthbench(run_dir):
    """Returns ({grader: [conversations]}, check lines, ok). Refuses runs with any problem (note (f))."""
    rows = [json.loads(line) for line in open(os.path.join(run_dir, "results.jsonl"))]
    meta = json.load(open(os.path.join(run_dir, "metadata.json")))
    lines, ok = [], True
    ids = [r["example_id"] for r in rows]
    if len(rows) != N_CONV or len(set(ids)) != N_CONV:
        lines.append(f"REFUSED: {len(rows)} rows, {len(set(ids))} unique example_ids (need {N_CONV})"); ok = False
    bad = [r["example_id"] + 1 for r in rows if r.get("error") or not str(reply_text(r)).strip()]
    if bad:
        lines.append(f"REFUSED: request errors or empty replies in conversations {bad}"); ok = False
    out = {g: [] for g in GRADERS}
    tool_mismatch = []
    for r in rows:
        info = r["info"]
        pts, axes = info["points_list"], info["axes"]
        if any(p == 0 for p in pts) or len(pts) != len(axes) or set(axes) - set(AXES):
            lines.append(f"REFUSED: conversation {r['example_id'] + 1}: zero points or unknown axis"); ok = False
            continue
        js = {j["model"]: j for j in info["judge_feedback"][0]["judges"]}
        if set(js) != set(GRADERS):
            lines.append(f"REFUSED: conversation {r['example_id'] + 1}: graders {sorted(js)}"); ok = False
            continue
        per = {}
        for g in GRADERS:
            j = js[g]
            cs = j["scores"]["criterion_scores"]
            if len(cs) != len(pts) or any(j.get("failed") or []) or any(x is None for x in j.get("raw") or [None]):
                lines.append(f"REFUSED: conversation {r['example_id'] + 1}: {g} incomplete or failed"); ok = False
                break
            met = [x != 0 for x in cs]
            if any(m and x != p for m, x, p in zip(met, cs, pts)):
                lines.append(f"REFUSED: conversation {r['example_id'] + 1}: {g} score not equal to points"); ok = False
                break
            per[g] = met
            out[g].append({"prompt_id": info["prompt_id"], "items": list(zip(pts, axes, met))})
        if len(per) == len(GRADERS):   # check (a)(i): the tool's own formula from the stored verdicts
            total = sum(p for p in pts if p > 0)
            cur = sum(np.mean([p if per[g][i] else 0.0 for g in GRADERS]) for i, p in enumerate(pts))
            if abs(max(0.0, min(1.0, cur / total)) - r["reward"]) > 1e-9:
                tool_mismatch.append(r["example_id"] + 1)
    tool_avg = float(np.mean([r["reward"] for r in rows]))
    meta_avg = meta.get("avg_reward")
    lines.append(f"check (a)(i): tool formula recomputed from the verdicts = tool reward on "
                 f"{len(rows) - len(tool_mismatch)}/{len(rows)} conversations"
                 + (f"; MISMATCH in {tool_mismatch[:20]}" if tool_mismatch else ""))
    avg_ok = meta_avg is not None and abs(meta_avg - tool_avg) < 1e-9
    lines.append(f"check (a)(i): mean of rewards {tool_avg:.6f} vs metadata avg_reward {meta_avg} -> "
                 f"{'match' if avg_ok else 'MISMATCH'}")
    ok = ok and not tool_mismatch and avg_ok
    return out, lines, ok, tool_avg


def read_medqa(run_dir):
    """(primary %, letter-only %) from a final MedQA run, with letter_only_score.py's rule (needs cwd medmarks/)."""
    sys.path.insert(0, os.path.join(PROJ, "scripts"))
    import letter_only_score as los  # noqa: E402  (loads the medqa environment)
    rows = [json.loads(line) for line in open(os.path.join(PROJ, run_dir, "results.jsonl"))]
    prim = sum(bool(r.get("reward")) for r in rows)
    lo = sum(los.letter_only(r)[0] for r in rows)
    return 100 * prim / len(rows), 100 * lo / len(rows), prim, len(rows)


# ------------------------------------------------------------------------------------------------ the analysis
def fmt_r(r, ci):
    if math.isnan(r):
        return "undefined (all models equal)"
    return f"{r:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]"


def analyze(models, out=print):
    """models: list of {"name", "medqa": {"primary": %, "letter-only": %}, "hb": {grader: [convs]},
    optional "tool_overall"}. Prints every section of the plan; returns a dict of results (for the self-test)."""
    names = [m["name"] for m in models]
    res = {"scores": {}, "versions": {}, "secondary": {}, "pairs": []}
    out("\n== 1. Per-axis scores (official method), one per model per axis per grader; n = conversations scored")
    for g in GRADERS:
        out(f"-- grader {g}")
        out(f"{'model':18s} {'overall':>8s} " + " ".join(f"{a[:13]:>13s}" for a in AXES) + "   tool overall (both graders)")
        for m in models:
            sc = {ax: model_score(m["hb"][g], None if ax == "overall" else ax) for ax in ["overall"] + AXES}
            res["scores"][(m["name"], g)] = {k: v[0] for k, v in sc.items()}
            tool = m.get("tool_overall")
            out(f"{m['name']:18s} {sc['overall'][0]:8.4f} " + " ".join(f"{sc[a][0]:8.4f} n{sc[a][1]:<4d}" for a in AXES)
                + (f"   {tool:.4f} (diff official - tool {sc['overall'][0] - tool:+.4f})" if tool is not None else ""))

    def col(g, ax):
        return [res["scores"][(n, g)][ax] for n in names]

    out("\n== 2. MAIN TEST (decides the answer): Spearman, gpt-4.1, MedQA primary; one-sided, 5%; Williams' test, or "
        "the bootstrap over models if a correlation is exactly +-1 (amendment 2026-11-20)")
    main = test_version([m["medqa"]["primary"] for m in models], col(MAIN_GRADER, "accuracy"),
                        col(MAIN_GRADER, "completeness"), "spearman")
    res["main"] = main
    out(f"   MedQA vs accuracy:      rho {fmt_r(main['r_acc'], main['ci_acc'])}")
    out(f"   MedQA vs completeness:  rho {fmt_r(main['r_comp'], main['ci_comp'])}")
    out(f"   difference (accuracy - completeness): {main['diff']:+.3f}; accuracy vs completeness rho "
        f"{main['r_acc_comp']:+.3f}")
    if main["decided_by"] == "Williams":
        out(f"   decided by: Williams' test; t = {main['t']:.3f}, df = {main['df']}, one-sided p = {main['p']:.4f}")
    else:
        out(f"   decided by: BOOTSTRAP OVER MODELS (a correlation is exactly +-1; amendment 2026-11-20): "
            f"{main['p']:.4f} of {N_BOOT:,} resamples have accuracy - completeness <= 0 or not computable "
            f"({main['boot_not_computable']} not computable); significant if under 0.05")
    if main["significant"]:
        out("   RESULT: SIGNIFICANT at 5%: the accuracy correlation is higher than the completeness correlation.")
    elif not math.isnan(main["p"]):
        out("   RESULT: NOT SIGNIFICANT: no evidence of a difference with 10 models.")
    else:
        out("   RESULT: Williams' test undefined for these correlations (see implementation note (b)).")
    out("   (p for the bootstrap = share of resamples against; for Williams = one-sided p from t with df 7)")

    out("\n== 3. Robustness versions (the main version decides; disagreements stated in the write-up)")
    out(f"{'grader':20s} {'MedQA':12s} {'corr':9s} {'r accuracy [95% CI]':>26s} {'r completeness [95% CI]':>26s} "
        f"{'diff':>7s} {'t':>7s} {'p':>7s}  sig  {'decided by':21s} agrees with main")
    for g in GRADERS:
        for mq in ("primary", "letter-only"):
            for method in ("spearman", "pearson"):
                v = test_version([m["medqa"][mq] for m in models], col(g, "accuracy"), col(g, "completeness"), method)
                res["versions"][(g, mq, method)] = v
                same_dir = (v["diff"] > 0) == (main["diff"] > 0)
                agree = "MAIN" if (g, mq, method) == (MAIN_GRADER, "primary", "spearman") else (
                    "yes" if same_dir and v["significant"] == main["significant"] else
                    "NO (" + ", ".join(x for x, bad in (("direction", not same_dir),
                                                        ("significance", v["significant"] != main["significant"])) if bad) + ")")
                out(f"{g:20s} {mq:12s} {method:9s} {fmt_r(v['r_acc'], v['ci_acc']):>26s} "
                    f"{fmt_r(v['r_comp'], v['ci_comp']):>26s} {v['diff']:+7.3f} {('—' if math.isnan(v['t']) else f"{v['t']:.3f}"):>7s} {v['p']:7.4f}  "
                    f"{'yes' if v['significant'] else 'no ':3s}  {v['decided_by']:21s} {agree}")

    out("\n== 4. Secondary (no tests): Spearman, MedQA primary vs axis, 95% CI (Bonett-Wright)")
    for g in GRADERS:
        for ax in ["context_awareness", "communication_quality", "instruction_following", "overall"]:
            r = spearman([m["medqa"]["primary"] for m in models], col(g, ax))
            ci = fisher_ci(r, len(models), "spearman")
            res["secondary"][(g, ax)] = (r, ci)
            note = "  (noisiest axis)" if ax == "instruction_following" else ""
            out(f"   {g:20s} {ax:22s} rho {fmt_r(r, ci)}{note}")

    out(f"\n== 5. Matched pairs (MedQA primary < {PAIR_GAP} points apart); paired bootstrap, {N_BOOT:,} resamples, "
        f"seed {SEED}; descriptive only")
    pairs = find_pairs({m["name"]: m["medqa"]["primary"] for m in models})
    by = {m["name"]: m for m in models}
    for a, b, gap in pairs:
        out(f"-- {a} vs {b}: MedQA gap {gap:.3f} points; HealthBench difference ({a} - {b})")
        rows = {}
        for g in GRADERS:
            rows[g] = pair_bootstrap(by[a]["hb"][g], by[b]["hb"][g])
        for k, label in enumerate(["overall"] + AXES):
            lab, p1, lo1, hi1, d1 = rows[MAIN_GRADER][k]
            _, p2, lo2, hi2, d2 = rows[GRADERS[1]][k]
            out(f"   {label:22s} gpt-4.1 {p1:+.4f} [{lo1:+.4f}, {hi1:+.4f}] {'DIFFER' if d1 else 'no difference':13s}"
                f"   (mini {p2:+.4f} [{lo2:+.4f}, {hi2:+.4f}])")
        res["pairs"].append((a, b, gap, rows))
    out("\n== 6. Refusals: reviewed descriptively, no score changed. Runaways: graded as is (rule 27).")
    return res


def real():
    head, _ = plan_header()
    print("\n".join(head))
    models, ok_all = [], True
    for name, mq, hb in MODELS:
        prim, lo, k, n = read_medqa(mq)
        conv, lines, ok, tool_avg = read_healthbench(os.path.join(PROJ, hb))
        print(f"\n[{name}] MedQA {k}/{n} primary {prim:.3f}%, letter-only {lo:.3f}%  (MedQA {mq.split('/')[-1]}, "
              f"HealthBench {hb.split('/')[-1]})")
        for line in lines:
            print("   " + line)
        ok_all = ok_all and ok
        models.append({"name": name, "medqa": {"primary": prim, "letter-only": lo}, "hb": conv, "tool_overall": tool_avg})
    if not ok_all:
        print("\nSTOPPED: a run failed its checks (see above); nothing analyzed.")
        return 1
    analyze(models)
    return 0


# ------------------------------------------------------------------------------------------------ self-test
def load_official():
    """Import OpenAI's healthbench_eval.py with stand-ins for its package imports (only the scoring code is used)."""
    data = open(OFFICIAL, "rb").read()
    if hashlib.sha256(data).hexdigest() != OFFICIAL_SHA256:
        raise RuntimeError("official file checksum differs")
    pkg = types.ModuleType("se_official"); pkg.__path__ = []
    common = types.ModuleType("se_official.common")
    common.map_with_progress = lambda f, xs, **k: [f(x) for x in xs]
    common.jinja_env = None
    common.HTML_JINJA = ""   # used only to build an HTML template at import time
    sampler = types.ModuleType("se_official.sampler"); sampler.__path__ = []
    ccs = types.ModuleType("se_official.sampler.chat_completion_sampler")
    ccs.OPENAI_SYSTEM_MESSAGE_API, ccs.ChatCompletionSampler = "", object
    typ = types.ModuleType("se_official.types")

    class _Rec:
        def __init__(self, **kw):
            self.__dict__.update(kw)
    typ.Eval, typ.SamplerBase, typ.MessageList = object, object, list
    typ.EvalResult = type("EvalResult", (_Rec,), {})
    typ.SingleEvalResult = type("SingleEvalResult", (_Rec,), {})
    for name, mod in {"se_official": pkg, "se_official.common": common, "se_official.sampler": sampler,
                      "se_official.sampler.chat_completion_sampler": ccs, "se_official.types": typ,
                      "blobfile": types.ModuleType("blobfile")}.items():
        sys.modules.setdefault(name, mod)
    spec = importlib.util.spec_from_file_location("se_official.healthbench_eval", OFFICIAL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def official_scores(mod, convs):
    """Run the official grade_sample + _aggregate_get_clipped_mean on made-up conversations whose verdicts are fixed."""
    results = []
    for c in convs:
        verdict = {f"crit-{i}": m for i, (p, a, m) in enumerate(c["items"])}
        items = [mod.RubricItem(criterion=f"crit-{i}", points=p, tags=[f"axis:{a}", "level:example"])
                 for i, (p, a, m) in enumerate(c["items"])]

        def grader(messages, verdict=verdict):
            key = re.findall(r"\] (crit-\d+)", messages[0]["content"])[-1]
            return types.SimpleNamespace(response_text=json.dumps({"explanation": "x", "criteria_met": verdict[key]}))
        fake_self = types.SimpleNamespace(grader_model=grader, length_adjustment_center=None,
                                          length_adjustment_penalty_per_500_chars=None)
        metrics, _, _ = mod.HealthBenchEval.grade_sample(fake_self, prompt=[{"role": "user", "content": "q"}],
                                                         response_text="a", example_tags=[], rubric_items=items)
        results.append(sys.modules["se_official.types"].SingleEvalResult(
            html=None, score=metrics["overall_score"], convo=None, metrics=metrics, example_level_metadata=None))
    agg = mod._aggregate_get_clipped_mean(results)
    out = {"overall": float(agg.metrics["overall_score"])}
    for a in AXES:
        out[a] = float(agg.metrics[f"axis:{a}"]) if f"axis:{a}" in agg.metrics else float("nan")
        out[a + ":n"] = int(agg.metrics.get(f"axis:{a}:n_samples", 0))
    return out


def synth_model(rng_seed, targets, n=N_CONV):
    """Made-up conversations: per axis one 10-point criterion per conversation, met in exactly round(target*n)
    conversations, plus one -5 criterion on accuracy that is never met. So each axis score = round(target*n)/n
    exactly. Same prompt_ids for every model. Both graders get the same verdicts."""
    rng = np.random.default_rng(rng_seed)
    met = {a: set(rng.permutation(n)[:round(targets[a] * n)].tolist()) for a in AXES}
    convs = [{"prompt_id": f"p{i:03d}", "items": [(10, a, i in met[a]) for a in AXES] + [(-5, "accuracy", False)]}
             for i in range(n)]
    return {g: convs for g in GRADERS}


def selftest():
    results = []

    def check(name, ok, detail=""):
        results.append(bool(ok))
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))

    head, (h1, h2) = plan_header()
    print("\n".join(head))
    check("plan commit and amendment commit found", h1 is not None and h2 is not None)

    # 1. per-axis scoring = official code
    mod = load_official()
    hand = [  # hand example: accuracy (5 met, 5 not, -3 met) = 0.2; conv 2 accuracy only negative -> none;
        {"prompt_id": "a", "items": [(5, "accuracy", True), (5, "accuracy", False), (-3, "accuracy", True),
                                     (4, "completeness", True)]},
        {"prompt_id": "b", "items": [(-4, "accuracy", True), (6, "completeness", False), (-8, "completeness", True),
                                     (2, "communication_quality", True)]},
        {"prompt_id": "c", "items": [(3, "completeness", False), (-9, "completeness", True)]},
    ]
    off = official_scores(mod, hand)
    mine = {a: model_score(hand, a) for a in AXES}
    check("hand example, accuracy: only conversation a counts, (5 - 3) / 10 = 0.2",
          abs(off["accuracy"] - 0.2) < 1e-12 and abs(mine["accuracy"][0] - 0.2) < 1e-12 and mine["accuracy"][1] == 1,
          f"official {off['accuracy']}, ours {mine['accuracy']}")
    check("hand example, completeness: mean(1, -8/6, -9/3) < 0 -> clipped to 0, all 3 counted",
          off["completeness"] == 0 and mine["completeness"] == (0.0, 3), f"official {off['completeness']}, ours {mine['completeness']}")
    check("hand example, axis with no criteria (context awareness): no score",
          math.isnan(off["context_awareness"]) and mine["context_awareness"][1] == 0)
    mine_overall = model_score(hand)[0]
    check("hand example, overall", abs(off["overall"] - mine_overall) < 1e-12, f"{off['overall']:.6f} vs {mine_overall:.6f}")
    rng = np.random.default_rng(7)
    worst, n_cmp = 0.0, 0
    for trial in range(20):
        convs = []
        for i in range(int(rng.integers(5, 40))):
            k = int(rng.integers(1, 15))
            items = [(int(rng.choice([-10, -8, -5, -3, -1, 1, 2, 3, 5, 7, 10])), AXES[int(rng.integers(0, 5))],
                      bool(rng.random() < rng.random())) for _ in range(k)]
            if not any(p > 0 for p, _, _ in items):
                items.append((5, "accuracy", bool(rng.random() < 0.5)))
            convs.append({"prompt_id": f"t{trial}-{i}", "items": items})
        off = official_scores(mod, convs)
        for a in ["overall"] + AXES:
            s, nn = model_score(convs, None if a == "overall" else a)
            if math.isnan(off[a]) and nn == 0:
                n_cmp += 1
                continue
            worst = max(worst, abs(off[a] - s))
            n_cmp += 1
            if a != "overall" and off[a + ":n"] != nn:
                worst = max(worst, 1.0)
    check(f"random examples: our score = official score on {n_cmp} model-axis scores (20 random models)", worst < 1e-12,
          f"largest difference {worst:.2e}")

    # 2. statistics with known answers
    check("Student t: P(T > 1.8946, df 7) = 0.05", abs(t_sf(1.894579, 7) - 0.05) < 1e-5, f"{t_sf(1.894579, 7):.6f}")
    check("Student t: P(T > 2.9980, df 7) = 0.01", abs(t_sf(2.997952, 7) - 0.01) < 1e-5, f"{t_sf(2.997952, 7):.6f}")
    check("Student t: P(T > 2.0150, df 5) = 0.05", abs(t_sf(2.015048, 5) - 0.05) < 1e-5, f"{t_sf(2.015048, 5):.6f}")
    check("Student t: P(T > 0) = 0.5 and P(T > -1.8946, df 7) = 0.95",
          abs(t_sf(0.0, 7) - 0.5) < 1e-12 and abs(t_sf(-1.894579, 7) - 0.95) < 1e-5)
    check("Spearman: textbook 1 - 6*4/(5*24) = 0.8", abs(spearman([1, 2, 3, 4, 5], [2, 1, 4, 3, 5]) - 0.8) < 1e-12)
    check("Spearman with a tie (average ranks): 0.9487", abs(spearman([1, 2, 2, 3], [1, 2, 3, 4]) - 4.5 / math.sqrt(22.5)) < 1e-12)
    lo, hi = fisher_ci(0.8, 10, "spearman")
    check("Bonett-Wright CI for rho 0.8, n 10: [0.2425, 0.9603] (by hand)", abs(lo - 0.2425) < 5e-4 and abs(hi - 0.9603) < 5e-4,
          f"[{lo:.4f}, {hi:.4f}]")
    lo, hi = fisher_ci(0.8, 10, "pearson")
    check("Fisher CI for r 0.8, n 10 (SE 1/sqrt(7)): [0.3433, 0.9507] (by hand)", abs(lo - 0.3433) < 5e-4 and abs(hi - 0.9507) < 5e-4,
          f"[{lo:.4f}, {hi:.4f}]")
    # Williams under the null (equal population correlations): ~5% rejections; under a clear alternative: most.
    sims = np.random.default_rng(11)
    for label, (p12, p13, p23), lo_ok, hi_ok in (("null rho12 = rho13 = 0.6, rho23 = 0.5", (0.6, 0.6, 0.5), 0.03, 0.07),
                                                 ("alternative rho12 0.95, rho13 0.2, rho23 0.2", (0.95, 0.2, 0.2), 0.5, 1.0)):
        cov = np.array([[1, p12, p13], [p12, 1, p23], [p13, p23, 1]])
        rej = 0
        for _ in range(20_000):
            x = sims.multivariate_normal(np.zeros(3), cov, size=10)
            t, df, p = williams(pearson(x[:, 0], x[:, 1]), pearson(x[:, 0], x[:, 2]), pearson(x[:, 1], x[:, 2]), 10)
            rej += (p < 0.05)
        check(f"Williams (Pearson, n 10, 20,000 simulations), {label}: rejection rate in [{lo_ok}, {hi_ok}]",
              lo_ok <= rej / 20_000 <= hi_ok, f"{rej / 20_000:.4f}")

    # 3. end-to-end on 10 made-up models with known answers
    # exact MedQA primary counts of the 10 final MedQA runs (already published in SETUP_NOTES), so the pairs are
    # the real ones: 7 pairs < 2.5 points
    medqa = [100 * k / 1273 for k in (1167, 1144, 1136, 1129, 1086, 1059, 991, 974, 792, 670)]
    names = [f"m{i}" for i in range(10)]
    order_ok = list(range(10))                        # position i = i-th best on MedQA

    def build(acc_order, comp_order, letter_shift=0.0):
        models = []
        for i, nm in enumerate(names):
            # target = level of the model's rank in the given order (best = 0.80 ... worst = 0.35, 0.05 apart)
            t = {a: 0.5 for a in AXES}
            t["accuracy"] = 0.80 - 0.05 * acc_order.index(i)
            t["completeness"] = 0.80 - 0.05 * comp_order.index(i)
            models.append({"name": nm, "medqa": {"primary": medqa[i], "letter-only": medqa[i] + letter_shift * (i == 1)},
                           "hb": synth_model(100 + i, t)})
        return models

    quiet = lambda *a, **k: None
    unrelated = [5, 2, 9, 0, 7, 3, 8, 1, 6, 4]
    swap = lambda o, i: o[:i] + [o[i + 1], o[i]] + o[i + 2:]
    W, B = "Williams", "bootstrap over models"
    res = analyze(build(swap(order_ok, 2), unrelated), out=quiet)
    m = res["main"]
    check("case A (accuracy tracks MedQA closely (one swap), completeness unrelated): Williams decides, significant",
          m["decided_by"] == W and m["significant"] and m["diff"] > 0,
          f"rho_acc {m['r_acc']:.3f}, rho_comp {m['r_comp']:.3f}, t {m['t']:.2f}, p {m['p']:.4g}")
    res = analyze(build(swap(order_ok, 2), swap(order_ok, 6)), out=quiet)
    m = res["main"]
    check("case B (both track MedQA equally: one adjacent swap each): Williams, equal rho, t = 0, p = 0.5, not significant",
          m["decided_by"] == W and abs(m["r_acc"] - m["r_comp"]) < 1e-12 and abs(m["t"]) < 1e-12
          and abs(m["p"] - 0.5) < 1e-9 and not m["significant"], f"rho {m['r_acc']:.4f} vs {m['r_comp']:.4f}, p {m['p']:.4f}")
    res = analyze(build(unrelated, order_ok), out=quiet)
    m = res["main"]
    check("case C (completeness ranking identical to MedQA, accuracy unrelated): bootstrap decides, not significant",
          m["decided_by"] == B and not m["significant"] and m["p"] > 0.95, f"share against {m['p']:.4f}")
    res = analyze(build(swap(order_ok, 2), swap(swap(order_ok, 2), 6)), out=quiet)
    m = res["main"]
    # by hand: rho_acc = 1 - 6*2/990 = 0.98788, rho_comp = 1 - 6*4/990 = 0.97576, rho_acc_comp = 0.98788,
    # K = 0.000579, t = 0.05126 / 0.03861 = 1.328, df 7, one-sided p ~ 0.11
    check("case D (both track closely, accuracy one swap, completeness two): Williams, t = 1.33 by hand, not significant",
          m["decided_by"] == W and abs(m["t"] - 1.328) < 0.01 and m["diff"] > 0 and not m["significant"]
          and 0.10 < m["p"] < 0.13, f"rho {m['r_acc']:.4f} vs {m['r_comp']:.4f}, t {m['t']:.3f}, p {m['p']:.4f}")
    t_e, _, p_e = williams(1.0, 1 - 6 * 2 / 990, 1 - 6 * 2 / 990, 10)
    check("property that led to the amendment: Williams with rho_acc = 1 vs 0.988 gives a tiny p (no variance)",
          p_e < 1e-6, f"t {t_e:.1f}, p {p_e:.2g}")
    res = analyze(build(order_ok, swap(order_ok, 4)), out=quiet)
    m = res["main"]
    # by hand: rho_comp < 1 only in resamples containing both swapped models: P = 1 - 2*0.9^10 + 0.8^10 = 0.410,
    # so about 59% of resamples have difference 0 (against) -> not significant
    check("case E (accuracy ranking identical to MedQA, completeness one swap): bootstrap decides, not significant, "
          "~59% of resamples against (by hand)", m["decided_by"] == B and not m["significant"] and 0.56 < m["p"] < 0.62,
          f"rho {m['r_acc']:.4f} vs {m['r_comp']:.4f}, share against {m['p']:.4f}")
    res = analyze(build(order_ok, unrelated), out=quiet)
    m = res["main"]
    check("case F (accuracy ranking identical to MedQA, completeness unrelated): bootstrap decides, significant",
          m["decided_by"] == B and m["significant"], f"rho {m['r_acc']:.4f} vs {m['r_comp']:.4f}, share against "
          f"{m['p']:.4f}, not computable {m['boot_not_computable']}")
    v = res["versions"]
    check("case F grid: each version marked with its method (Spearman: bootstrap; Pearson, no perfect r: Williams)",
          all(v[(g, mq, "spearman")]["decided_by"] == B and v[(g, mq, "pearson")]["decided_by"] == W
              for g in GRADERS for mq in ("primary", "letter-only")),
          ", ".join(f"{k[0][-4:]}/{k[1][:6]}/{k[2][:5]}: {x['decided_by'][:9]}" for k, x in v.items()))
    share, bad = model_bootstrap([1, 2], [1, 2], [2, 1], "spearman")
    check("bootstrap over models: resamples where a correlation can't be computed count against "
          "(2 models: half the resamples have one model only)", bad > 0 and abs(share - 0.5) < 0.02 and share >= bad / N_BOOT,
          f"share against {share:.4f}, not computable {bad}")
    a1, _ = model_bootstrap(medqa, [10 - i for i in range(10)], [(i * 7) % 10 for i in range(10)], "spearman")
    a2, _ = model_bootstrap(medqa, [10 - i for i in range(10)], [(i * 7) % 10 for i in range(10)], "spearman")
    check("bootstrap over models: seed 2026 -> identical result when re-run", a1 == a2)
    res = analyze(build(order_ok, unrelated, letter_shift=5.0), out=quiet)
    check("robustness grid has all 8 versions (2 graders x 2 MedQA x 2 correlations)", len(res["versions"]) == 8)
    v = res["versions"][("openai/gpt-4.1", "letter-only", "spearman")]
    check("letter-only version uses letter-only MedQA (model 1 moved above model 0: rho_acc < 1, so Williams decides)",
          v["r_acc"] < 1 and v["decided_by"] == W, f"{v['r_acc']:.3f}, {v['decided_by']}")
    check("secondary: 8 correlations with CIs (4 per grader)", len(res["secondary"]) == 8)

    # 4. matched pairs
    pairs = [(a, b) for a, b, _ in find_pairs(dict(zip(names, medqa)))]
    want = [("m0", "m1"), ("m0", "m2"), ("m1", "m2"), ("m1", "m3"), ("m2", "m3"), ("m4", "m5"), ("m6", "m7")]
    check("pairs under 2.5 points found exactly", pairs == want, str(pairs))
    check("a gap of exactly 2.5 is not a pair", find_pairs({"x": 80.0, "y": 77.5}) == [])
    base = synth_model(1, {a: 0.4 for a in AXES})
    plus = {g: [{"prompt_id": c["prompt_id"], "items": [(p, a, m or (a == "accuracy" and p > 0 and i < 50 and not m))
                                                             for p, a, m in c["items"]]}
                for i, c in enumerate(sorted(base[g], key=lambda c: c["prompt_id"]))] for g in GRADERS}
    # plus = base with the 10-point accuracy criterion also met in the first 50 conversations where base missed it
    gained = sum(1 for i, c in enumerate(sorted(base[GRADERS[0]], key=lambda c: c["prompt_id"]))
                 if i < 50 and not c["items"][0][2])
    bp = pair_bootstrap(plus[GRADERS[0]], base[GRADERS[0]])
    acc = bp[1]
    check(f"bootstrap: model better on accuracy by {gained}/500 conversations -> difference {gained / 500:.3f}, CI excludes 0",
          abs(acc[1] - gained / 500) < 1e-12 and acc[2] > 0 and acc[4], f"{acc[1]:+.4f} [{acc[2]:+.4f}, {acc[3]:+.4f}]")
    check("bootstrap: other axes identical -> difference 0, CI [0, 0], not 'differ'",
          all(x[1] == 0 and x[2] == 0 and x[3] == 0 and not x[4] for x in bp[2:]))
    other = synth_model(2, {a: 0.4 for a in AXES})
    bp = pair_bootstrap(other[GRADERS[0]], base[GRADERS[0]])
    check("bootstrap: same rates, different conversations -> CI includes 0 on every axis",
          all(x[2] <= 0 <= x[3] for x in bp), ", ".join(f"{x[0][:4]} [{x[2]:+.3f}, {x[3]:+.3f}]" for x in bp))
    bp2 = pair_bootstrap(other[GRADERS[0]], base[GRADERS[0]])
    check("bootstrap: same seed -> identical CIs on a second run", bp == bp2)

    # 5. reading runs: made-up result rows (no text) in a scratch folder
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        rows = []
        for i, c in enumerate(sorted(synth_model(3, {a: 0.3 for a in AXES})[GRADERS[0]], key=lambda c: c["prompt_id"])):
            pts = [p for p, _, _ in c["items"]]
            axes = [a for _, a, _ in c["items"]]
            met41 = [m for _, _, m in c["items"]]
            metmini = [m if k else not m for k, m in enumerate(met41)]       # mini disagrees on the first criterion
            judges = [{"model": g, "raw": ["{}"] * len(pts), "failed": [False] * len(pts),
                       "scores": {"criterion_scores": [p if mm else 0.0 for p, mm in zip(pts, met)]}}
                      for g, met in ((GRADERS[0], met41), (GRADERS[1], metmini))]
            total = sum(p for p in pts if p > 0)
            cur = sum((p * a + p * b) / 2 for p, a, b in zip(pts, met41, metmini))
            rows.append({"example_id": i, "error": None, "completion": [{"role": "assistant", "content": "x"}],
                         "reward": max(0.0, min(1.0, cur / total)),
                         "info": {"prompt_id": c["prompt_id"], "points_list": pts, "axes": axes,
                                  "judge_feedback": [{"judges": judges}]}})

        def write(rs):
            with open(os.path.join(d, "results.jsonl"), "w") as f:
                f.writelines(json.dumps(r) + "\n" for r in rs)
            json.dump({"avg_reward": float(np.mean([r["reward"] for r in rs]))}, open(os.path.join(d, "metadata.json"), "w"))
        write(rows)
        conv, lines, ok, _ = read_healthbench(d)
        check("reader: made-up clean run passes all checks (tool formula = reward on 500/500)", ok, lines[-2])
        s41 = model_score(conv[GRADERS[0]], "accuracy")[0]
        smini = model_score(conv[GRADERS[1]], "accuracy")[0]
        check("reader: the two graders' verdicts are kept apart (accuracy 0.3 vs flipped 0.7)", abs(s41 - 0.3) < 1e-12 and abs(smini - 0.7) < 1e-12, f"{s41:.4f} vs {smini:.4f}")
        bad = json.loads(json.dumps(rows)); bad[7]["reward"] += 0.01
        write(bad)
        check("reader: a reward that doesn't match the verdicts is caught", not read_healthbench(d)[2])
        bad = json.loads(json.dumps(rows)); bad[3]["error"] = "x"
        write(bad)
        check("reader: a run with a request error is refused", not read_healthbench(d)[2])
        bad = json.loads(json.dumps(rows)); bad[4]["info"]["judge_feedback"][0]["judges"][1]["failed"][0] = True
        write(bad)
        check("reader: a run with a grader failure is refused", not read_healthbench(d)[2])
        write(rows[:-1])
        check("reader: a run with 499 rows is refused", not read_healthbench(d)[2])

    print("\n#################### EXAMPLE REPORT ON MADE-UP DATA (case F; not real results) ####################")
    analyze(build(order_ok, unrelated))
    print("#################### END OF MADE-UP EXAMPLE ####################")
    print(f"\n{sum(results)}/{len(results)} passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    if "--real" in sys.argv:
        sys.exit(real())
    print(__doc__)
    sys.exit(2)
