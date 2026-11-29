"""Turn-by-turn execution for the Practice compiler's terminal.

challenge_service.run_code runs a script start-to-finish in one shot, which
means every input() answer has to be typed in ahead of time before the
program runs at all. This module instead keeps a live subprocess open
between HTTP requests, so a student can type an answer straight into the
on-screen terminal every time their program calls input() -- the way a
real terminal works.

Because HTTP requests are stateless, the running process is kept in memory
here, keyed by user id, between one request and the next:

  * start(user_id, code)         -- launches the program, reads whatever it
                                     prints before it either finishes or
                                     blocks waiting for input.
  * send_input(user_id, text)    -- writes one line to the program's stdin
                                     and reads the next burst of output.
  * stop(user_id)                -- kills an abandoned/replaced run.

Security model matches challenge_service: a static denylist scan before
anything runs, a dedicated subprocess (never the Flask process itself,
never shell=True), and POSIX resource limits (CPU, memory, file count, no
forking) via preexec_fn. Only one run is kept per student at a time, and an
idle run is swept up automatically so an abandoned tab can't leak processes.

Reading a subprocess's stdout/stderr without blocking forever is done with
one background reader thread per stream, each pushing whatever it reads
into a shared, thread-safe queue. This (rather than select.select on the
pipe file objects) is what makes this work on Windows as well as
POSIX -- select() on Windows only supports real sockets, not pipes, so
using it here would raise an OSError on every single run for anyone
developing on Windows (e.g. via XAMPP).
"""
import os
import sys
import time
import queue
import shutil
import tempfile
import threading
import subprocess

from services.challenge_service import static_scan, SecurityViolation  # noqa: F401 (re-exported)

IDLE_TIMEOUT_SECONDS = 300     # an abandoned run gets killed after 5 minutes of silence
MAX_OUTPUT_CHARS = 4000
MAX_INPUT_CHARS = 500

_SESSIONS = {}  # user_id -> {"proc", "tmpdir", "last_active", "queue", "eof"}
_LOCK = threading.Lock()


def _limit_resources():  # pragma: no cover - only runs inside the child process
    try:
        import resource
        # A multi-turn session can rack up more real CPU time than a
        # single batch run, since it stays open across several inputs.
        resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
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


def _cleanup_stale_locked():
    now = time.time()
    stale = [uid for uid, s in _SESSIONS.items() if now - s["last_active"] > IDLE_TIMEOUT_SECONDS]
    for uid in stale:
        _kill_locked(uid)


def _kill_locked(user_id):
    s = _SESSIONS.pop(user_id, None)
    if not s:
        return
    try:
        s["proc"].kill()
        s["proc"].wait(timeout=2)
    except Exception:
        pass
    shutil.rmtree(s["tmpdir"], ignore_errors=True)


def stop(user_id):
    with _LOCK:
        _kill_locked(user_id)


def _reader_thread(stream, q, tag):
    """Runs in its own thread for the life of one stream (stdout or
    stderr). Blocking reads here are fine -- they never touch the Flask
    request thread. Each chunk read is pushed onto the shared queue; a
    final `None` marks that this stream has hit EOF (process exited or
    closed the stream)."""
    try:
        while True:
            chunk = os.read(stream.fileno(), 4096)
            if not chunk:
                break
            q.put((tag, chunk.decode("utf-8", errors="replace")))
    except (OSError, ValueError):
        pass
    finally:
        q.put((tag, None))


def _start_readers(proc):
    q = queue.Queue()
    for tag, stream in (("out", proc.stdout), ("err", proc.stderr)):
        if stream:
            threading.Thread(target=_reader_thread, args=(stream, q, tag), daemon=True).start()
        else:
            q.put((tag, None))
    return q


def _drain(proc, q, eof, timeout, max_chars):
    """Reads whatever the process has printed for up to `timeout`
    seconds, pulling already-read chunks off the queue the reader
    threads are filling.

    Returns early (before the timeout) once both streams hit EOF. If the
    process is still alive but has gone quiet, we return anyway once the
    timeout elapses -- that quiet is either an input() call blocking, or
    the student's program just being slow, and either way the terminal
    should hand control back to the browser rather than hang the request.
    """
    out, err = "", ""
    end = time.time() + timeout
    while len(eof) < 2 and len(out) + len(err) < max_chars:
        remaining = end - time.time()
        if remaining <= 0:
            break
        try:
            tag, data = q.get(timeout=min(0.1, remaining))
        except queue.Empty:
            continue
        if data is None:
            eof.add(tag)
            continue
        if tag == "out":
            out += data
        else:
            err += data
    return out[:max_chars], err[:max_chars]


def _finish_if_done(user_id, proc, q, eof, stdout, stderr):
    """If the process has already exited, drains any last bit of output
    and tears the session down, so nothing is left running or holding
    open file descriptors."""
    if len(eof) >= 2:
        # Both streams have hit EOF, which only happens when the process
        # has exited (or is exiting right now). The OS doesn't always
        # deliver the exit status to poll() in the same instant the
        # pipes close, so give it a brief, bounded wait rather than
        # risk reporting done=False for a program that already finished.
        try:
            proc.wait(timeout=1.0)
        except subprocess.TimeoutExpired:
            pass
    done = proc.poll() is not None
    if done:
        extra_out, extra_err = _drain(proc, q, eof, 0.25, MAX_OUTPUT_CHARS)
        stdout = (stdout + extra_out)[:MAX_OUTPUT_CHARS]
        stderr = (stderr + extra_err)[:MAX_OUTPUT_CHARS]
        _kill_locked(user_id)
    return stdout, stderr, done


def start(user_id, code):
    """Launches `code` for this student, killing any run already in
    progress for them first. Raises SecurityViolation if the code trips
    the denylist -- nothing is executed in that case."""
    with _LOCK:
        _cleanup_stale_locked()
        _kill_locked(user_id)

        static_scan(code)

        tmpdir = tempfile.mkdtemp(prefix="pyquest_live_")
        script_path = os.path.join(tmpdir, "submission.py")
        with open(script_path, "w") as f:
            f.write(code)

        if os.name == "posix":
            env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1"}
        else:
            # Windows needs its usual environment (PATH, SystemRoot, etc.)
            # so the child interpreter can actually start and resolve DLLs.
            env = dict(os.environ)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTHONUNBUFFERED"] = "1"
        kwargs = dict(
            args=[sys.executable, "-I", "-S", "-u", script_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            cwd=tmpdir,
            env=env,
        )
        if os.name == "posix":
            kwargs["preexec_fn"] = _limit_resources

        try:
            proc = subprocess.Popen(**kwargs)
        except Exception:
            shutil.rmtree(tmpdir, ignore_errors=True)
            raise

        q = _start_readers(proc)
        eof = set()
        _SESSIONS[user_id] = {
            "proc": proc, "tmpdir": tmpdir, "last_active": time.time(),
            "queue": q, "eof": eof,
        }

        stdout, stderr = _drain(proc, q, eof, 1.5, MAX_OUTPUT_CHARS)
        stdout, stderr, done = _finish_if_done(user_id, proc, q, eof, stdout, stderr)
        return {"stdout": stdout, "stderr": stderr, "done": done}


def send_input(user_id, text):
    """Sends one line of input to the student's running program and reads
    whatever it prints in response."""
    text = (text or "")[:MAX_INPUT_CHARS]
    with _LOCK:
        s = _SESSIONS.get(user_id)
        if not s:
            return {"stdout": "", "stderr": "", "done": True,
                     "error": "Nothing is running right now — press RUN CODE to start."}

        s["last_active"] = time.time()
        proc = s["proc"]
        try:
            proc.stdin.write(text + "\n")
            proc.stdin.flush()
        except (BrokenPipeError, OSError):
            _kill_locked(user_id)
            return {"stdout": "", "stderr": "", "done": True,
                     "error": "The program already finished."}

        q, eof = s["queue"], s["eof"]
        stdout, stderr = _drain(proc, q, eof, 1.5, MAX_OUTPUT_CHARS)
        stdout, stderr, done = _finish_if_done(user_id, proc, q, eof, stdout, stderr)
        return {"stdout": stdout, "stderr": stderr, "done": done}
