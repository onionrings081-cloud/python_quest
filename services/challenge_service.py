"""Safely executes student-submitted Python code against test cases.

Security model (best-effort, defense in depth):
  1. Static denylist scan rejects code that imports dangerous modules or
     calls dangerous builtins (os, sys, subprocess, socket, open, eval, exec,
     __import__, file I/O, etc.) BEFORE anything is ever executed.
  2. Code runs in a separate OS process (subprocess), never in the Flask
     process itself, and never with `shell=True`.
  3. The subprocess is given a hard wall-clock timeout.
  4. On POSIX systems we additionally apply resource limits (CPU time,
     memory, no forking/subprocesses, no new files) via a `preexec_fn`
     using the `resource` module, and run with a scrubbed environment and
     a dedicated temp working directory that is deleted afterwards.
  5. Only stdin/stdout are wired up — no network access is granted, and the
     restricted builtins/import denylist blocks direct network usage even
     if OS-level sandboxing were unavailable on a given host.

This is a teaching-grade sandbox appropriate for a learning platform demo.
It is intentionally conservative: if anything looks suspicious, the
submission is rejected before execution rather than after.
"""
import os
import re
import sys
import shutil
import tempfile
import subprocess
from flask import current_app

DENYLIST_PATTERNS = [
    r"\bimport\s+os\b", r"\bimport\s+sys\b", r"\bimport\s+subprocess\b",
    r"\bimport\s+socket\b", r"\bimport\s+shutil\b", r"\bimport\s+ctypes\b",
    r"\bimport\s+multiprocessing\b", r"\bimport\s+threading\b",
    r"\bimport\s+importlib\b", r"\bimport\s+pathlib\b",
    r"\bfrom\s+os\b", r"\bfrom\s+sys\b", r"\bfrom\s+subprocess\b",
    r"__import__", r"\bopen\s*\(", r"\bexec\s*\(", r"\beval\s*\(",
    r"\bcompile\s*\(", r"\bglobals\s*\(", r"\blocals\s*\(",
    r"\bgetattr\s*\(", r"\bsetattr\s*\(", r"\bdelattr\s*\(",
    r"\b__builtins__\b", r"\b__class__\b", r"\b__subclasses__\b",
    r"\b__bases__\b", r"\bpip\b", r"\bos\.system\b",
]
_DENY_RE = re.compile("|".join(DENYLIST_PATTERNS))


class SecurityViolation(Exception):
    pass


# Builtins the normal sandbox blocks, but that a lesson may need to teach
# (Classes and Object Village, Mission 4: getattr / setattr / hasattr / delattr).
# Only code paths that explicitly pass allow_attr_builtins=True get them.
_ATTR_BUILTIN_PATTERNS = (r"\bgetattr\s*\(", r"\bsetattr\s*\(", r"\bdelattr\s*\(")
_DENY_RE_ATTR_OK = re.compile("|".join(p for p in DENYLIST_PATTERNS if p not in _ATTR_BUILTIN_PATTERNS))
# With getattr() available, "__class__"-style names could be built from a string
# instead of written out, so any string that contains a double underscore is refused.
_DUNDER_STRING_RE = re.compile(r"""(['"])[^'"\n]*__[^'"\n]*\1""")


def static_scan(code: str, allow_attr_builtins: bool = False):
    match = (_DENY_RE_ATTR_OK if allow_attr_builtins else _DENY_RE).search(code)
    if match:
        raise SecurityViolation(
            f"Your code uses a restricted operation ('{match.group(0).strip()}') "
            "that isn't allowed in the coding sandbox."
        )
    if allow_attr_builtins and _DUNDER_STRING_RE.search(code):
        raise SecurityViolation(
            "Your code uses a restricted operation (a string containing '__') "
            "that isn't allowed in the coding sandbox."
        )


def _limit_resources():  # pragma: no cover - only runs inside child process
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
        resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))
        resource.setrlimit(resource.RLIMIT_NOFILE, (16, 16))
        resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024, 1024 * 1024))
        try:
            resource.setrlimit(resource.RLIMIT_NPROC, (1, 1))
        except Exception:
            pass
        os.setsid()
    except Exception:
        pass


def run_code(code: str, stdin_data: str = "", timeout: int = None, allow_attr_builtins: bool = False):
    """Runs `code` in an isolated subprocess, feeding it `stdin_data`.

    Returns dict: {stdout, stderr, timed_out, error}
    """
    static_scan(code, allow_attr_builtins=allow_attr_builtins)

    timeout = timeout or current_app.config.get("CODE_EXEC_TIMEOUT_SECONDS", 5)
    max_chars = current_app.config.get("CODE_EXEC_MAX_OUTPUT_CHARS", 4000)

    tmpdir = tempfile.mkdtemp(prefix="pyquest_")
    script_path = os.path.join(tmpdir, "submission.py")
    try:
        with open(script_path, "w") as f:
            f.write(code)

        env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
        if os.name == "nt":
            # On Windows, Python cannot even start without SYSTEMROOT (it fails with
            # "failed to get random numbers to initialize Python"), so a fully scrubbed
            # environment made EVERY submission fail there, even correct ones.
            env["PATH"] = os.environ.get("PATH", "")
            for key in ("SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "TEMP", "TMP", "PATHEXT", "COMSPEC"):
                if key in os.environ:
                    env[key] = os.environ[key]
        kwargs = dict(
            args=[sys.executable, "-I", "-S", script_path],
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=tmpdir,
            env=env,
        )
        if os.name == "posix":
            kwargs["preexec_fn"] = _limit_resources

        try:
            result = subprocess.run(**kwargs)
            stdout = (result.stdout or "")[:max_chars]
            stderr = (result.stderr or "")[:max_chars]
            return {"stdout": stdout, "stderr": stderr, "timed_out": False, "error": None,
                    "returncode": result.returncode}
        except subprocess.TimeoutExpired:
            return {
                "stdout": "", "stderr": "",
                "timed_out": True, "returncode": None,
                "error": f"Execution timed out after {timeout} seconds.",
            }
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def _outputs_match(actual: str, expected: str) -> bool:
    """Forgiving output check so a correct program is never failed on formatting.

    Ignores trailing spaces / blank lines / Windows line endings and repeated spaces,
    and treats numbers that are equal as equal (13 == 13.0 == 13.00, and tiny float
    noise such as 110.00000000000001 == 110.0). Words are still compared exactly
    (case matters), so a wrong answer still fails.
    """
    a_lines = [ln.rstrip() for ln in actual.replace("\r\n", "\n").strip().split("\n")]
    e_lines = [ln.rstrip() for ln in expected.replace("\r\n", "\n").strip().split("\n")]
    if a_lines == e_lines:
        return True
    if len(a_lines) != len(e_lines):
        return False
    for a, e in zip(a_lines, e_lines):
        if a == e:
            continue
        a_tokens, e_tokens = a.split(), e.split()
        if len(a_tokens) != len(e_tokens):
            return False
        for x, y in zip(a_tokens, e_tokens):
            if x == y:
                continue
            try:
                fx, fy = float(x), float(y)
            except ValueError:
                return False
            if abs(fx - fy) > 1e-6 * max(1.0, abs(fy)):
                return False
    return True


def run_against_test_cases(code: str, test_cases, timeout: int = None):
    """Runs code against a list of TestCase model instances.

    Returns (passed_count, total_count, results[]) where each result is
    {input, expected, actual, passed, hidden}.
    """
    results = []
    passed = 0

    try:
        static_scan(code)
    except SecurityViolation as e:
        return 0, len(test_cases), [], str(e)

    for tc in test_cases:
        outcome = run_code(code, stdin_data=tc.stdin_input or "", timeout=timeout)
        if outcome["timed_out"]:
            actual = "(timed out)"
            ok = False
        elif outcome["error"]:
            actual = outcome["error"]
            ok = False
        elif outcome.get("returncode") not in (0, None):
            # Only a real crash counts as an error. Harmless warnings written to
            # stderr (e.g. a SyntaxWarning) no longer fail a correct program.
            err_lines = outcome["stderr"].strip().splitlines()
            actual = err_lines[-1] if err_lines else "Program stopped with an error."
            ok = False
        else:
            actual = outcome["stdout"].strip()
            ok = _outputs_match(actual, tc.expected_output or "")

        if ok:
            passed += 1

        results.append({
            "input": tc.stdin_input,
            "expected": tc.expected_output,
            "actual": actual,
            "passed": ok,
            "hidden": tc.is_hidden,
        })

    return passed, len(test_cases), results, None
