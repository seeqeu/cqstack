#!/usr/bin/env python3
"""Explicit Mac test replay. python3 python_check.py COPY CODE test_name.py
Exit 0/1 is the script's outcome. Exit 2 means the check stays open.
Use trusted tests only. A script can print its own receipt or skip assertions.
"""
import json
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "handoff"))
import handoff

# Run the preflight inside the same isolated interpreter as the test. No site,
# user startup files or project imports until the checks below have passed.
RUN = """
import os, resource, runpy, socket, sys
root, test, port, *closed = sys.argv[1:]
for path in closed:
    try:
        os.listdir(path)
    except PermissionError:
        continue
    raise SystemExit(2)
if os.access(root, os.W_OK) or os.access(os.path.join(root, test), os.W_OK):
    raise SystemExit(2)
try:
    with socket.socket() as s:
        s.settimeout(1)
        s.connect(('127.0.0.1', int(port)))
except PermissionError:
    pass
else:
    raise SystemExit(2)
resource.setrlimit(resource.RLIMIT_FSIZE, (1048576, 1048576))
os.chdir(root)
sys.path.insert(0, root)
sys.argv = [test]
print('CHECK_STARTED', flush=True)
runpy.run_path(test, run_name='__main__')
"""


def validate(path, code, test):
    copy = Path(handoff.the_copy(path))
    meta = json.loads((copy.parent / "before.json").read_text())
    files = meta["files"]
    source = Path(meta["root"]).resolve()
    if test not in files or not (copy / test).is_file() or "notes" in meta:
        raise ValueError
    for p in copy.rglob("*"):
        if p.is_dir():
            continue
        if not p.is_file() or p.stat().st_nlink != 1 or str(p.relative_to(copy)) not in files:
            raise ValueError
    if handoff.copy_code(str(copy)) != code or handoff.stale(str(copy)):
        raise ValueError
    return copy, source


def replay(copy, source, test, box):
    home, tmp = box / "codex", box / "tmp"
    home.mkdir()
    tmp.mkdir()
    env = dict(PATH="/usr/bin:/bin", HOME=str(box), CODEX_HOME=str(home), TMPDIR=str(tmp))
    fs = {":minimal": "read", handoff.TOOLS: "read", str(copy): "read",
          str(tmp): "write", os.path.realpath("/tmp"): "deny"}
    policy = "{" + ",".join(json.dumps(k) + "=" + json.dumps(v) for k, v in fs.items()) + "}"
    closed = [handoff.HQ, str(source), str(copy.parent), str(Path.home()), os.path.realpath("/tmp")]
    # Reserve a loopback port without listening. A connection must be refused
    # by the sandbox itself, not just fail because no service is there.
    with socket.socket() as probe, tempfile.TemporaryFile() as log:
        probe.bind(("127.0.0.1", 0))
        cmd = [handoff.CODEX, "sandbox", "-P", "replay", "-c", 'default_permissions="replay"',
               "-c", "permissions.replay.filesystem=" + policy, "--", "/usr/bin/python3",
               "-I", "-S", "-B", "-c", RUN, str(copy), test, str(probe.getsockname()[1]), *closed]
        p = subprocess.Popen(cmd, cwd=box, env=env, stdin=subprocess.DEVNULL,
                             stdout=log, stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            status = p.wait(timeout=30)
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
        log.seek(0)
        data = log.read(65536)
    if status not in (0, 1) or not data.startswith(b"CHECK_STARTED\n"):
        raise ValueError
    receipt = re.search(rb"(?m)^RECEIPT ([0-9a-f]{10})$", data)
    return status, receipt[1].decode() if receipt else None


def main(path, code, test):
    if (sys.platform != "darwin" or not re.fullmatch("[0-9a-f]{10}", code)
            or not re.fullmatch(r"test_[A-Za-z0-9_]+\.py", test)):
        raise ValueError
    copy, source = validate(path, code, test)
    with tempfile.TemporaryDirectory(prefix="python-review-") as box:
        status, receipt = replay(copy, source, test, Path(box).resolve())
    if validate(path, code, test) != (copy, source):
        raise ValueError
    print("Python replay", code, test, "exit", status)
    if receipt:
        print("RECEIPT", receipt)
    return status


if __name__ == "__main__":
    try:
        result = main(*sys.argv[1:])
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, subprocess.SubprocessError, SystemExit):
        print("Check open. Verify the Mac sandbox, frozen copy, version and test name.")
        result = 2
    sys.exit(result)
