"""Free tests for the HealthBench grader guard (pacing, retries, failure flags). No real API calls.

Every grader request goes to a local fake server (mock_judge_server_flaky.py). The tool's own grading code
(reward_healthbench) is run on the saved replies of a pilot run, so the tested model is never called.

Run from medmarks/environments/healthbench/:
  HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 uv run --project ~/medbench-project/medmarks \
      python ~/medbench-project/scripts/test_grader_guard.py <pilot_run_dir> <work_dir>
"""
import asyncio
import copy
import importlib.util
import json
import logging
import os
import shutil
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "mock_judge_server_flaky.py")
G41, MINI = "openai/gpt-4.1", "openai/gpt-4.1-mini"
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""), flush=True)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Mock:
    def __init__(self, work, name, *opts):
        self.port = free_port()
        self.log = os.path.join(work, f"mock_{name}.jsonl")
        if os.path.exists(self.log):
            os.remove(self.log)
        self.proc = subprocess.Popen([sys.executable, MOCK, str(self.port), self.log, *opts])
        self.url = f"http://127.0.0.1:{self.port}/v1"
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", self.port), timeout=0.1).close()
                return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("mock server did not start")

    def requests(self):
        return [json.loads(line) for line in open(self.log)] if os.path.exists(self.log) else []

    def stop(self):
        self.proc.terminate()
        self.proc.wait()


class Capture(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = []

    def emit(self, record):
        self.lines.append(record.getMessage())


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_env(mod, url, **kw):
    env = mod.load_environment(judge_model=[G41, MINI], judge_base_url=[url], judge_api_key=["dummy"], **kw)
    hb = [x for x in env.rubric.rubrics if hasattr(x, "multi_judge")][0]
    reward = [f for f in hb.funcs if f.__name__ == "reward_healthbench"][0]
    cap = Capture()
    hb.logger.addHandler(cap)
    return reward, hb, cap


async def grade(reward, rows):
    """Run the tool's reward function on saved rows, all conversations at the same time."""
    infos = []
    for r in rows:
        info = copy.deepcopy(r["info"])
        info.pop("judge_feedback", None)
        infos.append(info)
    scores = await asyncio.gather(*(reward(prompt=r["prompt"], completion=r["completion"], info=i, state={})
                                    for r, i in zip(rows, infos)))
    return scores, infos


def judges_of(info):
    return {j["model"]: j for j in info["judge_feedback"][0]["judges"]}


def gaps(reqs, model, status=None):
    ts = [q["t"] for q in reqs if q["model"] == model and q["item"] and (status is None or q["status"] == status)]
    return [b - a for a, b in zip(ts, ts[1:])]


def write_run(work, name, rows, infos):
    d = os.path.join(work, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "results.jsonl"), "w") as f:
        for r, i in zip(rows, infos):
            f.write(json.dumps({**r, "info": i}) + "\n")
    return d


def main(pilot_dir, work):
    os.makedirs(work, exist_ok=True)
    rows = sorted((json.loads(line) for line in open(os.path.join(pilot_dir, "results.jsonl"))),
                  key=lambda r: r["example_id"])
    small = sorted(rows, key=lambda r: len(r["info"]["criteria"]))  # fewest criteria first, for speed
    import healthbench as new  # the patched module (cwd = environments/healthbench)

    # ---- 1. settings off -> identical to the original code -------------------------------------------
    print("Test 1: new settings off = original behaviour")
    orig_dir = os.path.join(work, "orig_module")
    os.makedirs(orig_dir, exist_ok=True)
    src = subprocess.run(["git", "-C", os.path.dirname(os.path.dirname(os.getcwd())), "show",
                          "local/healthbench-sample-seed:environments/healthbench/healthbench.py"],
                         capture_output=True, text=True, check=True).stdout
    open(os.path.join(orig_dir, "healthbench_orig.py"), "w").write(src)
    shutil.copy("hb_consensus_criteria.json", orig_dir)
    orig = load_module("healthbench_orig", os.path.join(orig_dir, "healthbench_orig.py"))
    sample = rows[:3]
    out = {}
    for label, mod in (("orig", orig), ("new", new)):
        m = Mock(work, f"t1_{label}")
        reward, _, _ = make_env(mod, m.url, max_parallel_judges=1)
        scores, infos = asyncio.run(grade(reward, sample))
        out[label] = (scores, infos, sorted((q["model"], q["item"]) for q in m.requests()))
        m.stop()
    check("same scores", out["orig"][0] == out["new"][0], f"{out['new'][0]}")
    check("same judge_feedback (no new fields)", [i["judge_feedback"] for i in out["orig"][1]] ==
          [i["judge_feedback"] for i in out["new"][1]])
    check("same grader requests sent", out["orig"][2] == out["new"][2], f"{len(out['new'][2])} requests")
    check("no grader_failures field", all("grader_failures" not in i for i in out["new"][1]))

    # ---- 2. pacing, two graders at different limits, conversations in parallel ------------------------
    print("Test 2: pacing (gpt-4.1 60/min = 1 s apart, mini 240/min = 0.25 s apart), 8 conversations at once")
    m = Mock(work, "t2")
    reward, _, _ = make_env(new, m.url, max_parallel_judges=3, judge_max_calls_per_minute=[60, 240])
    t0 = time.time()
    scores, infos = asyncio.run(grade(reward, small[:8]))
    reqs = m.requests()
    m.stop()
    g41, gmini = gaps(reqs, G41), gaps(reqs, MINI)
    n_crit = sum(len(r["info"]["criteria"]) for r in small[:8])
    # Gaps are measured on arrival at the fake server, so allow 50 ms of network/thread jitter per gap; the
    # window check below does not depend on single-gap jitter.
    check("gpt-4.1 calls >= 1.0 s apart (50 ms jitter allowed)", min(g41) >= 0.95,
          f"min gap {min(g41):.3f} s over {len(g41) + 1} calls")
    t41 = [q["t"] for q in reqs if q["model"] == G41]
    most10 = max(sum(1 for t in t41 if s <= t < s + 10) for s in t41)
    check("gpt-4.1: at most 11 calls in any 10 s window (limit 60/min)", most10 <= 11, f"most in 10 s: {most10}")
    check("mini calls >= 0.25 s apart (50 ms jitter allowed)", min(gmini) >= 0.20, f"min gap {min(gmini):.3f} s over {len(gmini) + 1} calls")
    # Each criterion keeps its slot until BOTH graders answer, so overall mini can only go as fast as gpt-4.1
    # frees slots. What must hold: mini is not held to gpt-4.1's limit while slots are free (first 5 s).
    first = min(q["t"] for q in reqs)
    in5 = {mdl: sum(q["model"] == mdl and q["t"] - first < 5 for q in reqs) for mdl in (G41, MINI)}
    check("mini runs at its own pace (calls in first 5 s)", in5[MINI] >= 15 and in5[G41] <= 6,
          f"gpt-4.1 {in5[G41]}, mini {in5[MINI]}")
    check("every criterion graded once per grader", len(reqs) == 2 * n_crit, f"{len(reqs)} requests, {n_crit} criteria")
    print(f"     ({time.time() - t0:.1f} s)")

    # ---- 3 + 4. some calls rejected (429, Retry-After 2) -> all retried and graded ----------------------
    print("Test 3+4: every 3rd grader request rejected with 429 + Retry-After: 2")
    m = Mock(work, "t3", "--reject-every", "3", "--retry-after", "2")
    reward, _, _ = make_env(new, m.url, max_parallel_judges=3, judge_max_attempts=6)
    sample = small[3:6]
    scores, infos = asyncio.run(grade(reward, sample))
    reqs = m.requests()
    m.stop()
    n_crit = sum(len(r["info"]["criteria"]) for r in sample)
    rejected = sum(q["status"] == 429 for q in reqs)
    all_ok = all(not any(j["failed"]) for i in infos for j in i["judge_feedback"][0]["judges"])
    check("some requests were rejected", rejected > 0, f"{rejected} rejections")
    check("0 failures reported", all_ok and all(sum(i["grader_failures"].values()) == 0 for i in infos))
    check("requests = criteria x graders + rejections", len(reqs) == 2 * n_crit + rejected,
          f"{len(reqs)} = {2 * n_crit} + {rejected}")
    # 4: each rejected item is re-sent >= 2 s later, and that grader sends nothing new in the 2 s after a 429
    #    (requests arriving < 0.05 s after the 429 were already on their way when it came back)
    retry_waits, early = [], 0
    for model in (G41, MINI):
        mr = [q for q in reqs if q["model"] == model]
        for k, q in enumerate(mr):
            if q["status"] == 429:
                retry_waits += [x["t"] - q["t"] for x in mr[k + 1:] if x["item"] == q["item"]][:1]
                early += sum(0.05 < x["t"] - q["t"] < 1.95 for x in mr[k + 1:])
    check("Retry-After honoured: rejected item re-sent >= 2 s later", min(retry_waits) >= 1.95,
          f"{len(retry_waits)} retries, shortest wait {min(retry_waits):.2f} s")
    check("hold applies to the whole grader: no new calls within 2 s of a 429", early == 0, f"{early} early calls")

    # ---- 5. one criterion always rejected -> flagged after 6 attempts, found by the scripts ------------
    print("Test 5: one criterion always rejected (429, Retry-After 0.2)")
    target_row = small[6]
    target = target_row["info"]["criteria"][0]
    m = Mock(work, "t5", "--fail-marker", target, "--retry-after", "0.2", "--only-model", G41)
    reward, _, cap = make_env(new, m.url, max_parallel_judges=3, judge_max_attempts=6)
    scores, infos = asyncio.run(grade(reward, [target_row]))
    reqs = m.requests()
    m.stop()
    j = judges_of(infos[0])[G41]
    hits = [q for q in reqs if q["item"] and target in q["item"] and q["model"] == G41]
    check("target criterion flagged failed", j["failed"][0] is True and sum(j["failed"]) == 1)
    check("tried exactly 6 times", len(hits) == 6, f"{len(hits)} requests for it")
    check("still 0 points (score formula unchanged)", j["scores"]["criterion_scores"][0] == 0.0)
    check("grader_failures = {gpt-4.1: 1, mini: 0}", infos[0]["grader_failures"] == {G41: 1, MINI: 0})
    check("warning logged for the conversation", any("score NOT final" in line for line in cap.lines))
    run5 = write_run(work, "run_t5", [target_row], infos)
    rep = subprocess.run([sys.executable, os.path.join(HERE, "grader_failures.py"), run5], capture_output=True,
                         text=True)
    check("grader_failures.py reports it (exit 1)", rep.returncode == 1 and "1 failed" in rep.stdout,
          rep.stdout.strip().splitlines()[1])
    sys.path.insert(0, HERE)
    import regrade_failed
    items = regrade_failed.failed_items(regrade_failed.load_rows(run5))
    check("regrade_failed.py finds exactly that criterion", [(r["example_id"], i) for r, i in items] ==
          [(target_row["example_id"], 0)])

    # ---- 5b. unreadable replies: retried (cache bypassed), flagged if never readable --------------------
    print("Test 5b: unreadable replies")
    m = Mock(work, "t5b", "--unreadable-every", "4")
    reward, _, _ = make_env(new, m.url, max_parallel_judges=3, judge_max_attempts=6)
    sample = small[7:9]
    scores, infos = asyncio.run(grade(reward, sample))
    reqs = m.requests()
    m.stop()
    n_crit = sum(len(r["info"]["criteria"]) for r in sample)
    unread = sum(q["content"].startswith("I think") for q in reqs)
    check("occasional unreadable replies re-asked and fixed", unread > 0 and len(reqs) == 2 * n_crit + unread and
          all(sum(i["grader_failures"].values()) == 0 for i in infos), f"{unread} unreadable, all re-graded")
    m = Mock(work, "t5c", "--unreadable-every", "1", "--only-model", MINI)
    reward, _, _ = make_env(new, m.url, max_parallel_judges=3, judge_max_attempts=3)
    row = small[0]
    scores, infos = asyncio.run(grade(reward, [row]))
    reqs = m.requests()
    m.stop()
    jm = judges_of(infos[0])[MINI]
    nc = len(row["info"]["criteria"])
    check("always-unreadable: each criterion re-asked 3 times (cache bypassed)",
          sum(q["model"] == MINI for q in reqs) == 3 * nc, f"{sum(q['model'] == MINI for q in reqs)} for {nc} criteria")
    check("always-unreadable: all flagged failed, reply text kept",
          all(jm["failed"]) and all(r and r.startswith("I think") for r in jm["raw"]))
    run5c = write_run(work, "run_t5c", [row], infos)
    rep = subprocess.run([sys.executable, os.path.join(HERE, "grader_failures.py"), run5c], capture_output=True,
                         text=True)
    check("grader_failures.py counts them as unreadable", f"{nc} unreadable" in rep.stdout)

    # ---- 6. non-retryable error (401) -> 1 try only ---------------------------------------------------
    print("Test 6: 401 Unauthorized is not retried")
    target = small[1]["info"]["criteria"][0]
    m = Mock(work, "t6", "--fail-marker", target, "--fail-status", "401", "--only-model", G41)
    reward, _, _ = make_env(new, m.url, max_parallel_judges=3, judge_max_attempts=6)
    scores, infos = asyncio.run(grade(reward, [small[1]]))
    reqs = m.requests()
    m.stop()
    hits = [q for q in reqs if q["item"] and target in q["item"] and q["model"] == G41]
    j = judges_of(infos[0])[G41]
    check("sent once, flagged failed (not_retryable)", len(hits) == 1 and j["failed"][0] and "401" in j["error"][0],
          f"{len(hits)} request(s)")

    # ---- 7. everything rejected -> safety threshold alert after 10 in a row, run keeps going -----------
    print("Test 7: every gpt-4.1 request rejected (safety threshold alert; run continues)")
    m = Mock(work, "t7", "--reject-all", "--retry-after", "0.05", "--only-model", G41)
    reward, _, cap = make_env(new, m.url, max_parallel_judges=1, judge_max_attempts=2)
    scores, infos = asyncio.run(grade(reward, small[:6]))
    m.stop()
    stops = [line for line in cap.lines if "SAFETY THRESHOLD" in line]
    check("threshold logged exactly once, at 10 in a row", len(stops) == 1 and "10 in a row" in stops[0],
          stops[0] if stops else "none")
    n41 = sum(len(r["info"]["criteria"]) for r in small[:6])
    check("run continued: every conversation graded, every gpt-4.1 criterion flagged",
          len(scores) == 6 and sum(i["grader_failures"][G41] for i in infos) == n41 and "Run continues" in stops[0],
          f"{n41} criteria flagged")
    # 5%-after-100 rule, checked directly on the counter
    g = new._GraderGuard(new.MultiJudge.from_env_args(judge_model=[G41], judge_base_url="http://127.0.0.1:9/v1",
                                                     judge_api_key="x"), None, None, logging.getLogger("t7"))
    cap7 = Capture()
    g.logger.addHandler(cap7)
    for k in range(99):
        g._record(G41, failed=(k % 15 == 0), reason="no_reply")  # 7 failures in 99, never 2 in a row
    before = any("SAFETY THRESHOLD" in line for line in cap7.lines)
    g._record(G41, failed=False)
    check("5% rule waits for 100 calls, then triggers (7/100 = 7%)",
          not before and any("SAFETY THRESHOLD" in line for line in cap7.lines))

    # ---- header parsing --------------------------------------------------------------------------------
    print("Wait-time headers")
    now = time.time()
    check("Retry-After: 7", abs(new._server_wait_seconds({"retry-after": "7"}) - 7) < 0.01)
    check("retry-after-ms: 1500", abs(new._server_wait_seconds({"retry-after-ms": "1500"}) - 1.5) < 0.01)
    check("X-RateLimit-Reset (epoch ms, OpenRouter)",
          abs(new._server_wait_seconds({"x-ratelimit-reset": str(int((now + 30) * 1000))}) - 30) < 1.5)
    check("no header -> None", new._server_wait_seconds({}) is None)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed" + (f"; FAILED: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
