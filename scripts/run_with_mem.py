"""Run a command in its own session and record its total memory every 2 s (free; no network of its own).

Usage: python3 -I run_with_mem.py <mem_tsv> <log_file> <workdir> -- <command...>
Memory = sum of resident memory (VmRSS) over every process in the command's session (uv, medarc-eval, env server
and workers). Writes "seconds<TAB>KB<TAB>processes" lines to <mem_tsv>, the command's output to <log_file>, and exits
with the command's exit code. Ctrl-C / SIGTERM stops the whole session.
"""
import os
import signal
import subprocess
import sys
import time

mem_tsv, log_file, workdir = sys.argv[1:4]
cmd = sys.argv[sys.argv.index("--") + 1:]
proc = subprocess.Popen(cmd, cwd=workdir, start_new_session=True,
                        stdout=open(log_file, "w"), stderr=subprocess.STDOUT)
sid = proc.pid


def stop(*_):
    try:
        os.killpg(sid, signal.SIGTERM)
    except ProcessLookupError:
        pass


signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)


def session_rss_kb():
    total = n = 0
    for p in os.listdir("/proc"):
        if not p.isdigit():
            continue
        try:
            stat = open(f"/proc/{p}/stat").read()
            if int(stat[stat.rfind(")") + 2:].split()[3]) != sid:  # session id
                continue
            for line in open(f"/proc/{p}/status"):
                if line.startswith("VmRSS:"):
                    total += int(line.split()[1])
                    n += 1
        except (FileNotFoundError, ProcessLookupError, IndexError, ValueError):
            pass
    return total, n


t0 = time.time()
with open(mem_tsv, "w") as f:
    while proc.poll() is None:
        kb, n = session_rss_kb()
        f.write(f"{time.time() - t0:.1f}\t{kb}\t{n}\n")
        f.flush()
        time.sleep(2)
sys.exit(proc.returncode)
