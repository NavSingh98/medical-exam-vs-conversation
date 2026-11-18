"""Free: run medarc-eval healthbench against a local fake server, sample memory of the whole run every 0.5 s.

Usage: python3 -I pace_mem.py <medmarks_dir> <server_script> <port> <server_log> <run_log> <mem_tsv> -- <medarc-eval args...>
Memory = sum of RSS over every process in the run's own session (uv, medarc-eval, env server workers).
"""
import os
import subprocess
import sys
import time

medmarks, server, port, slog, rlog, mtsv = sys.argv[1:7]
args = sys.argv[sys.argv.index("--") + 1:]
env = dict(os.environ, OPENROUTER_API_KEY="dummy", JUDGE_API_KEY="dummy", OPENAI_API_KEY="dummy",
           HF_DATASETS_OFFLINE="1", HF_HUB_OFFLINE="1")

srv = subprocess.Popen([sys.executable, "-I", server, port, slog])
time.sleep(1)
run = subprocess.Popen(["uv", "run", "medarc-eval", *args], cwd=medmarks, env=env, start_new_session=True,
                       stdout=open(rlog, "w"), stderr=subprocess.STDOUT)
sid = run.pid


def session_rss_kb():
    total = n = 0
    for p in os.listdir("/proc"):
        if not p.isdigit():
            continue
        try:
            stat = open(f"/proc/{p}/stat").read()
            fields = stat[stat.rfind(")") + 2:].split()
            if int(fields[3]) != sid:  # field 6 = session id
                continue
            for line in open(f"/proc/{p}/status"):
                if line.startswith("VmRSS:"):
                    total += int(line.split()[1]); n += 1
        except (FileNotFoundError, ProcessLookupError, IndexError):
            pass
    return total, n


t0 = time.time()
with open(mtsv, "w") as f:
    try:
        while run.poll() is None:
            kb, n = session_rss_kb()
            f.write(f"{time.time() - t0:.1f}\t{kb}\t{n}\n"); f.flush()
            time.sleep(0.5)
            if time.time() - t0 > 900:
                os.killpg(sid, 9); break
    finally:
        srv.terminate()
print("run exit", run.returncode, "duration %.1f s" % (time.time() - t0))
