#!/usr/bin/env python3
"""Check Lean files and write one result for each file.

Usage: run_lean.py OUT_DIR JOBS FILE...
JOBS files run at the same time, each with one Lean thread. The same file can be given more than once.
With JOBS = 1,2,4 the full list runs three times: with 1, then 2, then 4 files at the same time.
Writes OUT_DIR/results.json and one log for each file. The exit code is 0 only if every file passes.
"""
import glob, hashlib, json, os, platform, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

out, levels, files = sys.argv[1], [int(n) for n in sys.argv[2].split(",")], sys.argv[3:]
os.makedirs(out, exist_ok=True)
env = dict(os.environ)
packages = glob.glob("/opt/lean-base/.lake/packages/*/.lake/build/lib/lean")
if packages:
    env["LEAN_PATH"] = ":".join(packages)  # makes Mathlib available
version = subprocess.run(["lean", "--version"], capture_output=True, text=True, check=True).stdout.strip()
cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.machine())


def check(item):
    number, jobs, path = item
    log = os.path.join(out, f"{number:04d}_{os.path.basename(path)}.log")
    result = {"file": path, "sha256": None, "lean": version, "cpu": cpu, "jobs": jobs, "log": os.path.basename(log)}
    try:
        result["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
        start = time.time()
        with open(log, "w") as stream:
            process = subprocess.Popen(["lean", "-j1", path], stdout=stream, stderr=subprocess.STDOUT, env=env)
            _, status, usage = os.wait4(process.pid, 0)
        process.returncode = os.waitstatus_to_exitcode(status)
        text = open(log, errors="replace").read()
        result.update(seconds=round(time.time() - start, 2), cpu_seconds=round(usage.ru_utime + usage.ru_stime, 2),
                      peak_mb=usage.ru_maxrss // 1024, exit=process.returncode)
        result["pass"] = process.returncode == 0 and "declaration uses `sorry`" not in text
        result["message"] = "" if result["pass"] else text[:300]
    except OSError as error:
        result.update({"pass": False, "message": str(error)})
    print("PASS" if result["pass"] else "FAIL", path, result.get("seconds"), "s", result.get("peak_mb"), "MB", flush=True)
    return result


results = []
for jobs in levels:
    with ThreadPoolExecutor(jobs) as pool:
        results += pool.map(check, [(len(results) + i, jobs, f) for i, f in enumerate(files)])
with open(os.path.join(out, "results.json"), "w") as stream:
    json.dump(results, stream, indent=1)
sys.exit(0 if results and all(r["pass"] for r in results) else 1)
