#!/usr/bin/env python3
"""Provide private caches for arbitrary host UIDs; preserve upstream TIR arguments."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time


def run(argv):
    process = None
    interrupted = 0

    def forward(signum, _frame):
        nonlocal interrupted
        interrupted = interrupted or signum
        if process is not None:
            try:
                os.killpg(process.pid, signum)
            except ProcessLookupError:
                pass

    handlers = {s: signal.signal(s, forward) for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)}
    try:
        with tempfile.TemporaryDirectory(prefix=f'taf-edta-tir-{os.getuid()}-') as scratch:
            env = dict(os.environ)
            for variable, child in (('TORCHINDUCTOR_CACHE_DIR', 'torch'), ('KERAS_HOME', 'keras')):
                env.setdefault(variable, str(Path(scratch) / child))
            if interrupted:
                return 128 + interrupted
            process = subprocess.Popen(argv, env=env, start_new_session=True)
            try:
                if interrupted:
                    forward(interrupted, None)
                while process.poll() is None:
                    if interrupted:
                        try:
                            process.wait(timeout=10)
                        except subprocess.TimeoutExpired:
                            try:
                                os.killpg(process.pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                        break
                    time.sleep(0.05)
                code = process.wait()
                return 128 + interrupted if interrupted else (128 - code if code < 0 else code)
            finally:
                # Stop any worker left in this invocation's private process group
                # before the context manager removes its cache; never target PID 0.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
    finally:
        for signum, handler in handlers.items():
            signal.signal(signum, handler)


if __name__ == '__main__':
    raise SystemExit(run(['/opt/edta/bin/TIR-Learner', *sys.argv[1:]]))
