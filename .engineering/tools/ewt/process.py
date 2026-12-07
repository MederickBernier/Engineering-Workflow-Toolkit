"""Windows Job Object execution, with a trusted helper gated before policy launch."""

import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time

from .errors import InvalidInput

# The isolated helper waits for parent input until it has joined the job. The
# command's stderr shares stdout; helper stderr is a separate status channel.
HELPER = """import json,subprocess,sys
try:
    request=json.loads(sys.stdin.buffer.readline())
    try:
        child=subprocess.Popen(request['argv'],executable=request['executable'],stdin=subprocess.DEVNULL,stdout=sys.stdout,stderr=sys.stdout,shell=False,close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW)
    except OSError:
        status={'kind':'unavailable','exit_code':None}
    else:
        status={'kind':'executed','exit_code':child.wait()}
    sys.stderr.write(json.dumps(status))
    sys.stderr.flush()
except BaseException:
    sys.exit(125)
"""


class ExecutionError(OSError):
    def __init__(self, started):
        super().__init__("Bounded execution failed; inspect the retained observation.")
        self.started = started


class Job:
    def __init__(self):
        if os.name != "nt":
            raise OSError("bounded execution is currently supported only on Windows")
        self.api = ctypes.WinDLL("kernel32", use_last_error=True)
        size = ctypes.c_size_t
        class Basic(ctypes.Structure):
            _fields_ = [("process_time", ctypes.c_longlong), ("job_time", ctypes.c_longlong),
                        ("flags", wintypes.DWORD), ("minimum", size), ("maximum", size),
                        ("active", wintypes.DWORD), ("affinity", size),
                        ("priority", wintypes.DWORD), ("scheduling", wintypes.DWORD)]
        class Counters(ctypes.Structure):
            _fields_ = [(name, ctypes.c_ulonglong) for name in ("read_ops", "write_ops", "other_ops", "read", "write", "other")]
        class Extended(ctypes.Structure):
            _fields_ = [("basic", Basic), ("io", Counters), ("process_memory", size),
                        ("job_memory", size), ("peak_process", size), ("peak_job", size)]
        class Accounting(ctypes.Structure):
            _fields_ = [(name, ctypes.c_longlong) for name in ("user", "kernel", "period_user", "period_kernel")] + [
                (name, wintypes.DWORD) for name in ("faults", "total", "active", "terminated")]
        self.accounting = Accounting
        for name, args, result in (
                ("CreateJobObjectW", [ctypes.c_void_p, wintypes.LPCWSTR], wintypes.HANDLE),
                ("SetInformationJobObject", [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD], wintypes.BOOL),
                ("AssignProcessToJobObject", [wintypes.HANDLE, wintypes.HANDLE], wintypes.BOOL),
                ("QueryInformationJobObject", [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p], wintypes.BOOL),
                ("TerminateJobObject", [wintypes.HANDLE, wintypes.UINT], wintypes.BOOL),
                ("CloseHandle", [wintypes.HANDLE], wintypes.BOOL)):
            function = getattr(self.api, name)
            function.argtypes, function.restype = args, result
        self.handle = self.api.CreateJobObjectW(None, None)
        if not self.handle:
            raise ctypes.WinError(ctypes.get_last_error())
        limits = Extended()
        limits.basic.flags = 0x2000  # KILL_ON_JOB_CLOSE; no breakaway flags.
        if not self.api.SetInformationJobObject(self.handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)):
            self.close()
            raise ctypes.WinError(ctypes.get_last_error())

    def assign(self, process):
        if not self.api.AssignProcessToJobObject(self.handle, int(process._handle)):
            raise ctypes.WinError(ctypes.get_last_error())

    def active(self):
        value = self.accounting()
        if not self.api.QueryInformationJobObject(self.handle, 1, ctypes.byref(value), ctypes.sizeof(value), None):
            raise ctypes.WinError(ctypes.get_last_error())
        return value.active

    def terminate(self):
        if not self.api.TerminateJobObject(self.handle, 124):
            raise ctypes.WinError(ctypes.get_last_error())

    def close(self):
        if self.handle:
            self.api.CloseHandle(self.handle)
            self.handle = None


def executable(argv, cwd):
    value = argv[0]
    if Path(value).suffix.lower() in (".bat", ".cmd"):
        raise InvalidInput("implicit batch/shell launchers are unsupported; configure a reviewed executable argv")
    # Resolve once and pass as executable, while retaining exactly the policy argv.
    if "/" in value or "\\" in value:
        target = Path(value)
        target = target if target.is_absolute() else cwd / target
        target = str(target.absolute()) if target.is_file() else None
    else:
        target = shutil.which(value)
    if target and Path(target).suffix.lower() != ".exe":
        raise InvalidInput("Windows verification requires an explicit executable, not a script launcher")
    return target


def run(argv, cwd, timeout, limit, *, _started=None):
    """Always drain bounded buffers; close the noninherited job on every exit."""
    if os.name != "nt":
        return {"kind": "unavailable", "exit_code": None, "output": b"", "truncated": False,
                "reason": "This platform has no verified process-tree adapter."}
    target = executable(argv, cwd)
    if target is None:
        return {"kind": "unavailable", "exit_code": None, "output": b"", "truncated": False,
                "reason": "Configured executable was not found."}
    buffers = [bytearray(), bytearray()]
    overflow = [False, False]
    errors = []
    def drain(stream, number, maximum):
        try:
            while chunk := stream.read(4096):
                available = maximum - len(buffers[number])
                buffers[number].extend(chunk[:max(available, 0)])
                overflow[number] |= len(chunk) > available
        except OSError:
            errors.append("Output capture failed.")
    job, process, readers = None, None, []
    timed_out, lingering = False, False
    launched = False
    try:
        job = Job()
        process = subprocess.Popen([sys.executable, "-I", "-S", "-u", "-c", HELPER], cwd=cwd,
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   creationflags=subprocess.CREATE_NO_WINDOW, close_fds=True)
        job.assign(process)
        for number, stream in enumerate((process.stdout, process.stderr)):
            reader = threading.Thread(target=drain, args=(stream, number, limit if number == 0 else 4096), daemon=True)
            reader.start()
            readers.append(reader)
        launched = True  # Once the request is sent, failure means an unknown execution.
        process.stdin.write(json.dumps({"argv": argv, "executable": target}).encode("utf-8") + b"\n")
        process.stdin.close()
        if _started:
            _started(process)
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            job.terminate()
            process.wait(timeout=5)
        # Accounting can lag the signaled helper handle briefly on Windows.
        settle = time.monotonic() + 0.25
        while job.active() and time.monotonic() < settle:
            time.sleep(0.01)
        lingering = job.active() > 0
        if lingering:
            job.terminate()
    except OSError as exc:
        raise ExecutionError(launched) from exc
    finally:
        if job is not None:
            job.close()  # Also cleans descendants when the parent is interrupted/killed.
        if process is not None:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=5)
            if process.stdin and not process.stdin.closed:
                process.stdin.close()
            for reader in readers:
                reader.join(timeout=5)
            for stream in (process.stdout, process.stderr):
                if stream:
                    stream.close()
    if any(reader.is_alive() for reader in readers) or errors:
        raise ExecutionError(launched)
    if timed_out:
        kind, code, reason = "timed_out", None, "Timeout; the Job Object was terminated."
    else:
        try:
            status = json.loads(bytes(buffers[1]))
            if overflow[1] or set(status) != {"kind", "exit_code"} or status["kind"] not in ("executed", "unavailable"):
                raise ValueError()
            code = status["exit_code"]
            if status["kind"] == "executed" and type(code) is not int or status["kind"] == "unavailable" and code is not None:
                raise ValueError()
            kind = status["kind"]
            reason = "Configured executable could not be started by the host." if kind == "unavailable" else "Captured command result."
        except (ValueError, TypeError, KeyError):
            kind, code, reason = "failed", None, "Trusted execution helper did not report a valid outcome."
        if lingering:
            kind, reason = "failed", "Command left live descendants; the Job Object was terminated."
    return {"kind": kind, "exit_code": code, "output": bytes(buffers[0]),
            "truncated": overflow[0], "reason": reason}
