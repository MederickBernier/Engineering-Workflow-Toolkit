"""Bounded output interpretation and sanitization; raw output is never persisted."""

import os
import re

from .errors import InvalidInput

ADAPTERS = {"exit-code", "unittest"}


def secrets(extra=()):
    values = list(extra)
    values.extend(value for key, value in os.environ.items()
                  if re.search(r"TOKEN|SECRET|PASSWORD|PASSWD|API_?KEY|PRIVATE_?KEY|CREDENTIAL|COOKIE|AUTH", key, re.I)
                  and len(value) >= 4)
    return sorted(set(values), key=len, reverse=True)


def sanitize(raw, redact=(), *, incomplete=False):
    text = raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else raw
    if incomplete:
        # A capture boundary can split a known secret. Remove a matching suffix
        # before ordinary exact replacements so its retained prefix cannot leak.
        for value in redact:
            for length in range(min(len(value) - 1, len(text)), 0, -1):
                if text.endswith(value[:length]):
                    text = text[:-length] + "[REDACTED]"
                    break
    # Remove complete OSC/CSI sequences and terminal control characters.
    text = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", text)
    text = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text)
    text = "".join(char for char in text if char in "\n\t" or ord(char) >= 32 and not 127 <= ord(char) <= 159)
    for value in redact:
        text = text.replace(value, "[REDACTED]")
    text = re.sub(r"(?i)(authorization\s*:\s*(?:bearer|basic)\s+)[^\s]+", r"\1[REDACTED]", text)
    text = re.sub(r"(?i)((?:password|passwd|token|secret|api[_-]?key)\s*[=:]\s*)[^\s,;]+", r"\1[REDACTED]", text)
    return text


def evaluate(raw, exit_code, adapter, requires_tests, *, truncated=False):
    if adapter not in ADAPTERS or requires_tests and adapter != "unittest":
        raise InvalidInput("required tests need the explicit supported unittest adapter")
    text = raw.decode("utf-8", errors="replace")
    counts = None
    reason = "Command exited successfully."
    passed = exit_code == 0 and not truncated
    # Even a misconfigured exit-code check must not credit a known failure summary.
    failure = re.search(r"(?m)^FAILED(?:\s|$)|\b[1-9][0-9]* (?:failed|failures|errors)\b", text, re.I)
    if failure:
        passed, reason = False, "Output reports failures."
    if adapter == "unittest":
        runs = re.findall(r"(?m)^Ran ([0-9]+) tests? in [0-9.]+s\s*$", text)
        ends = re.findall(r"(?m)^(OK|FAILED)(?: \(([^\n]*)\))?\s*$", text)
        if len(runs) != 1 or len(ends) != 1:
            passed, reason = False, "Missing or ambiguous unittest summary; no sufficient executed count."
        else:
            total = int(runs[0])
            status, details = ends[0]
            fields = {}
            for item in details.split(",") if details else []:
                match = re.fullmatch(r"\s*(failures|errors|skipped|expected failures|unexpected successes)=([0-9]+)\s*", item)
                if not match or match[1] in fields:
                    passed, reason = False, "Unsupported unittest summary."
                    break
                fields[match[1]] = int(match[2])
            else:
                failed = sum(fields.get(key, 0) for key in ("failures", "errors", "unexpected successes"))
                skipped = sum(fields.get(key, 0) for key in ("skipped", "expected failures"))
                if total < failed + skipped:
                    passed, reason = False, "Inconsistent unittest counts."
                elif status == "FAILED" and failed == 0:
                    passed, reason = False, "Failure summary does not provide sufficient failure counts."
                else:
                    counts = {"passed": total - failed - skipped, "failed": failed, "skipped": skipped}
                    passed = passed and status == "OK" and failed == 0 and (not requires_tests or counts["passed"] > 0)
                    reason = "Evaluated unittest summary." if passed else "Unittest exit, verdict or positive executed count did not pass."
    if truncated:
        reason = "Output limit exceeded; incomplete output cannot establish a pass."
    if exit_code != 0:
        reason = "Command exited unsuccessfully."
    return "passed" if passed else "failed", counts, reason
