from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any, Callable, Optional

STATE_DIR = ".marioflet"
STATE_FILE = "session.json"
RESTART_FILE = "restart.request"
DEFAULT_PORT = 8550

_VM_SERVICE_PATTERNS = (
    re.compile(r"A Dart VM Service on .* is available at: (http://\S+)"),
    re.compile(r"The Dart VM Service is listening on (http://\S+)"),
)


class MariofletError(Exception):
    pass


def main() -> None:
    parser = _build_parser()
    options = parser.parse_args()
    try:
        options.func(options)
    except MariofletError as exc:
        print(f"marioflet: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    except KeyboardInterrupt:
        print()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="marioflet",
        description="Run a Flet app with hot reload and a Marionette-enabled Flet client.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    dev = subparsers.add_parser(
        "dev",
        help="Start the Flet app and the debug Flet client, then print the Marionette URI.",
    )
    dev.add_argument(
        "script",
        nargs="?",
        default=".",
        help="Flet app script or directory (default: .; directories use main.py).",
    )
    dev.add_argument(
        "-p",
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Flet web server port (default: {DEFAULT_PORT}).",
    )
    dev.add_argument(
        "-d",
        "--device",
        default=None,
        help="Flutter device id (default: macos, windows, or linux).",
    )
    dev.add_argument(
        "--client-dir",
        default=None,
        help="Path to the Flet client Flutter project.",
    )
    dev.add_argument(
        "--flutter",
        default=None,
        help="Flutter executable (default: flutter on PATH).",
    )
    dev.add_argument(
        "--flet",
        default=None,
        help="Flet executable (default: flet next to the current Python).",
    )
    dev.add_argument(
        "--watch",
        choices=("script", "dir", "recursive"),
        default="dir",
        help="What flet run watches for Python changes (default: dir).",
    )
    dev.add_argument(
        "--no-client",
        action="store_true",
        help="Start only the Flet server; do not launch the Flutter client.",
    )
    dev.add_argument(
        "--pub",
        action="store_true",
        help="Let flutter run resolve packages instead of passing --no-pub.",
    )
    dev.add_argument(
        "--startup-timeout",
        type=int,
        default=180,
        help="Seconds to wait for the Flet server (default: 180).",
    )
    dev.set_defaults(func=_cmd_dev)

    connect = subparsers.add_parser(
        "connect",
        help="Print the Marionette VM service URI of the running dev session.",
    )
    connect.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="Seconds to wait for the client URI (default: 30).",
    )
    connect.add_argument("--json", action="store_true", help="Print JSON.")
    connect.set_defaults(func=_cmd_connect)

    reload_parser = subparsers.add_parser(
        "reload",
        help="Ask the running Flet app to reload (restarts the Python process).",
    )
    reload_parser.set_defaults(func=_cmd_reload)

    restart = subparsers.add_parser(
        "restart",
        help="Restart the Flutter client of the running dev session.",
    )
    restart.set_defaults(func=_cmd_restart)

    focus = subparsers.add_parser(
        "focus",
        help="Bring the Flet client window to the front.",
    )
    focus.set_defaults(func=_cmd_focus)

    stop = subparsers.add_parser("stop", help="Stop the running dev session.")
    stop.set_defaults(func=_cmd_stop)

    return parser


# ---------------------------------------------------------------------------
# commands


def _cmd_dev(options: argparse.Namespace) -> None:
    session = DevSession(options)
    session.run()


def _cmd_connect(options: argparse.Namespace) -> None:
    state = _load_state()
    deadline = time.monotonic() + options.timeout
    while not state.get("vm_service_uri"):
        if time.monotonic() >= deadline:
            raise MariofletError(
                "No Marionette VM service URI yet. Is `marioflet dev` running?"
            )
        time.sleep(0.5)
        state = _load_state()

    uri = state["vm_service_uri"]
    ws_uri = _vm_service_ws_uri(uri)
    if options.json:
        print(json.dumps({"uri": uri, "ws_uri": ws_uri}, indent=2))
        return

    print(f"Marionette VM service: {uri}")
    print(f"WebSocket:             {ws_uri}")
    print()
    print("Use this URI with the marionette `connect` tool.")


def _cmd_reload(_options: argparse.Namespace) -> None:
    state = _load_state()
    script = Path(state["script"])
    if not script.exists():
        raise MariofletError(f"Script not found: {script}")
    # flet run watches this file/directory and restarts the Python process.
    # A plain utime is not enough on macOS: watchdog may not report it, so
    # rewrite the same bytes to produce a real modify event.
    script.write_bytes(script.read_bytes())
    print(f"Reload requested: {script}")


def _cmd_restart(_options: argparse.Namespace) -> None:
    state = _load_state()
    _ensure_dev_alive(state)
    _state_dir().joinpath(RESTART_FILE).write_text("1", encoding="utf-8")
    print("Client restart requested.")


def _cmd_focus(_options: argparse.Namespace) -> None:
    _load_state()
    _focus_client_window()


def _focus_client_window() -> None:
    system = platform.system()
    if system == "Darwin":
        script = """
tell application "System Events"
  tell process "Flet"
    try
      set value of attribute "AXMinimized" of window 1 to false
    end try
    set frontmost to true
  end tell
end tell
"""
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            # The client may not be named "Flet" when an app is packaged.
            result = subprocess.run(
                ["osascript", "-e", 'tell application "Flet" to activate'],
                capture_output=True,
                text=True,
                check=False,
            )
        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip()
            raise MariofletError(
                "Could not focus the Flet window"
                + (f": {detail}" if detail else ".")
            )
        print("Focused the Flet window.")
        return

    if system == "Windows":
        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "(New-Object -ComObject WScript.Shell).AppActivate('Flet')",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise MariofletError("Could not focus the Flet window.")
        print("Focused the Flet window.")
        return

    raise MariofletError(
        f"`marioflet focus` is not implemented on {system} yet."
    )


def _cmd_stop(_options: argparse.Namespace) -> None:
    state = _load_state()
    pid = int(state.get("dev_pid", 0))
    if pid and _pid_alive(pid):
        os.kill(pid, signal.SIGTERM)
        print(f"Stopped dev session (pid {pid}).")
    else:
        print("Dev session is not running.")
    _clear_state()


# ---------------------------------------------------------------------------
# dev session


class DevSession:
    def __init__(self, options: argparse.Namespace) -> None:
        self.script = _resolve_script(options.script)
        self.port = options.port
        self.device = options.device or _default_device()
        self.client_dir = _find_client_dir(options.client_dir)
        self.flutter = _find_executable("flutter", options.flutter)
        self.flet = _find_flet(options.flet)
        self.watch = options.watch
        self.no_client = options.no_client
        self.pub = options.pub
        self.startup_timeout = options.startup_timeout

        self.flet_process: Optional[subprocess.Popen[str]] = None
        self.client_process: Optional[subprocess.Popen[str]] = None
        self.client_exited = threading.Event()
        self.vm_service_uri: Optional[str] = None
        self._stopping = False

        if not self.no_client:
            _check_client_instrumented(self.client_dir)

    def run(self) -> None:
        _ensure_port_free(self.port)
        _state_dir().mkdir(parents=True, exist_ok=True)
        _install_stop_handler()

        print(f"Script:     {self.script}")
        print(f"Client:     {self.client_dir}")
        print(f"Device:     {self.device}")
        print(f"Flet port:  {self.port}")
        print()

        try:
            self._start_flet()
            self._wait_for_flet()
            if not self.no_client:
                self._start_client()
            self._write_state()
            self._loop()
        finally:
            self._cleanup()

    # -- processes

    def _start_flet(self) -> None:
        args = ["run", "-w", "-p", str(self.port)]
        if self.watch == "dir":
            args.append("-d")
        elif self.watch == "recursive":
            args.append("-r")
        # Never treat our own session state as an app change; otherwise a
        # session.json write can trigger an endless reload loop when the
        # script lives at the project root.
        args.extend(["--ignore-dirs", str(_state_dir())])
        args.append(str(self.script))

        env = os.environ.copy()
        # Suppresses the browser on macOS/Unix; Windows needs the stub in
        # _flet_run_command instead.
        env["BROWSER"] = "true"
        env["PYTHONUNBUFFERED"] = "1"
        print("[flet] starting...")
        command = _flet_run_command(self.flet, args)
        self.flet_process = _popen(command, cwd=self.script.parent, env=env)
        _pump_output(self.flet_process, "flet")

    def _wait_for_flet(self) -> None:
        url = f"http://127.0.0.1:{self.port}/"
        print(f"[flet] waiting for {url} ...")
        deadline = time.monotonic() + self.startup_timeout
        while time.monotonic() < deadline:
            if self.flet_process is not None and self.flet_process.poll() is not None:
                raise MariofletError(
                    f"flet run exited with code {self.flet_process.returncode}"
                )
            try:
                with urllib.request.urlopen(url, timeout=1) as response:
                    if response.status < 500:
                        print("[flet] server is up")
                        return
            except OSError:
                pass
            time.sleep(0.5)
        raise MariofletError(f"Flet server did not start within {self.startup_timeout}s")

    def _start_client(self) -> None:
        command = [
            self.flutter,
            "run",
            "-d",
            self.device,
            "-a",
            f"http://127.0.0.1:{self.port}",
        ]
        if not self.pub:
            command.append("--no-pub")

        self.client_exited.clear()
        self.vm_service_uri = None
        print("[client] starting flutter run ...")
        process = _popen(command, cwd=self.client_dir)
        self.client_process = process
        _pump_output(
            process,
            "client",
            on_line=self._on_client_line,
            on_exit=lambda: self._on_client_exit(process),
        )

    def _restart_client(self) -> None:
        print("[client] restarting ...")
        self._stop_client()
        self._start_client()
        self._write_state()

    def _stop_client(self) -> None:
        process = self.client_process
        if process is None:
            return
        self.client_process = None
        _terminate(process)
        self.client_exited.clear()

    def _on_client_exit(self, process: subprocess.Popen[str]) -> None:
        # Ignore the exit of a client that a restart already replaced.
        if self.client_process is process:
            self.client_exited.set()

    def _on_client_line(self, line: str) -> None:
        for pattern in _VM_SERVICE_PATTERNS:
            match = pattern.search(line)
            if match:
                self.vm_service_uri = match.group(1)
                self._write_state()
                print()
                print(f"[marioflet] Marionette VM service: {self.vm_service_uri}")
                print("[marioflet] Run `marioflet connect` for the WebSocket form.")
                print()
                return

    # -- loop

    def _loop(self) -> None:
        restart_file = _state_dir().joinpath(RESTART_FILE)
        while True:
            if restart_file.exists():
                restart_file.unlink(missing_ok=True)
                if not self.no_client:
                    self._restart_client()
            if self.no_client:
                if self.flet_process is not None and self.flet_process.poll() is not None:
                    break
            elif self.client_exited.is_set():
                print("[client] flutter run exited; stopping dev session")
                break
            time.sleep(0.5)

    def _cleanup(self) -> None:
        if self._stopping:
            return
        self._stopping = True
        print("[marioflet] shutting down ...")
        self._stop_client()
        if self.flet_process is not None:
            _terminate(self.flet_process)
            self.flet_process = None
        _clear_state()

    # -- state

    def _write_state(self) -> None:
        state = {
            "dev_pid": os.getpid(),
            "script": str(self.script),
            "port": self.port,
            "device": self.device,
            "client_dir": str(self.client_dir),
            "vm_service_uri": self.vm_service_uri,
            "flet_pid": self.flet_process.pid if self.flet_process else None,
            "client_pid": (
                self.client_process.pid if self.client_process else None
            ),
            "started_at": time.time(),
        }
        _save_state(state)


# ---------------------------------------------------------------------------
# helpers


def _resolve_script(script: str) -> Path:
    path = Path(script).expanduser()
    if not path.is_absolute():
        path = Path.cwd().joinpath(path)
    path = path.resolve()
    if path.is_dir():
        path = path.joinpath("main.py")
    if not path.exists():
        raise MariofletError(f"Script not found: {path}")
    return path


def _default_device() -> str:
    system = platform.system()
    if system == "Darwin":
        return "macos"
    if system == "Windows":
        return "windows"
    return "linux"


def _find_client_dir(explicit: Optional[str]) -> Path:
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    if os.environ.get("MARIOFLET_CLIENT_DIR"):
        candidates.append(Path(os.environ["MARIOFLET_CLIENT_DIR"]))
    candidates.append(Path.cwd().joinpath("upstream", "flet", "client"))

    for candidate in candidates:
        candidate = candidate.expanduser().resolve()
        if candidate.joinpath("pubspec.yaml").is_file():
            return candidate
    raise MariofletError(
        "Flet client project not found. Pass --client-dir or set "
        "MARIOFLET_CLIENT_DIR."
    )


def _check_client_instrumented(client_dir: Path) -> None:
    pubspec = client_dir.joinpath("pubspec.yaml")
    text = pubspec.read_text(encoding="utf-8")
    if "marionette_flutter" not in text:
        raise MariofletError(
            f"The Flet client at {client_dir} is not instrumented with "
            "marionette_flutter."
        )


def _find_executable(name: str, explicit: Optional[str]) -> str:
    candidate = explicit or shutil.which(name)
    if not candidate:
        raise MariofletError(f"`{name}` not found on PATH.")
    return candidate


def _find_flet(explicit: Optional[str]) -> str:
    if explicit:
        return explicit
    candidate = Path(sys.executable).with_name("flet")
    if candidate.is_file():
        return str(candidate)
    found = shutil.which("flet")
    if not found:
        raise MariofletError(
            "`flet` not found. Install flet-cli in the current environment."
        )
    return found


# `flet run --web` opens the app in the default browser through
# `webbrowser.open()`. `BROWSER=true` only suppresses that where a Unix `true`
# binary exists: Python 3.14's GenericBrowser starts the value without a shell,
# so on Windows `true` is a missing executable and `webbrowser` falls back to
# the real default browser. Stub the module inside the flet-cli process when it
# runs in this environment.
_FLET_RUN_BOOTSTRAP = (
    "import webbrowser;"
    "webbrowser.open = webbrowser.open_new = webbrowser.open_new_tab = "
    "lambda *args, **kwargs: True;"
    "from flet.cli import main;"
    "main()"
)


def _flet_run_command(flet: str, args: list[str]) -> list[str]:
    # Run flet-cli in the interpreter that owns the `flet` launcher, so the
    # webbrowser stub lands in the process that would open the browser.
    python = Path(flet).with_name("python.exe" if os.name == "nt" else "python")
    if os.name == "nt" and python.is_file():
        return [str(python), "-c", _FLET_RUN_BOOTSTRAP, *args]
    return [flet, *args]


def _ensure_port_free(port: int) -> None:
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("127.0.0.1", port))
        except OSError as exc:
            raise MariofletError(
                f"Port {port} is already in use. Stop the existing app or "
                "choose another port."
            ) from exc


def _popen(
    command: list[str],
    *,
    cwd: Path,
    env: Optional[dict[str, str]] = None,
) -> subprocess.Popen[str]:
    kwargs: dict[str, Any] = {
        "cwd": str(cwd),
        "env": env,
        "stdout": subprocess.PIPE,
        "stderr": subprocess.STDOUT,
        "text": True,
        "bufsize": 1,
    }
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    return subprocess.Popen(command, **kwargs)


def _pump_output(
    process: subprocess.Popen[str],
    label: str,
    *,
    on_line: Optional[Callable[[str], None]] = None,
    on_exit: Optional[Callable[[], None]] = None,
) -> None:
    def worker() -> None:
        assert process.stdout is not None
        for line in process.stdout:
            text = line.rstrip("\n")
            print(f"[{label}] {text}", flush=True)
            if on_line is not None:
                on_line(text)
        process.wait()
        if on_exit is not None:
            on_exit()

    threading.Thread(target=worker, daemon=True).start()


def _terminate(process: subprocess.Popen[str]) -> None:
    if process.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                capture_output=True,
                check=False,
            )
        else:
            os.killpg(os.getpgid(process.pid), signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        pass
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()


def _install_stop_handler() -> None:
    def handler(_signum: int, _frame: Any) -> None:
        raise KeyboardInterrupt

    try:
        signal.signal(signal.SIGTERM, handler)
    except (ValueError, AttributeError):
        pass


def _default_state_dir() -> Path:
    override = os.environ.get("MARIOFLET_STATE_DIR")
    if override:
        return Path(override).expanduser().resolve()
    return Path.cwd().joinpath(STATE_DIR)


def _state_dir() -> Path:
    return _default_state_dir()


def _state_file() -> Path:
    return _state_dir().joinpath(STATE_FILE)


def _save_state(state: dict[str, Any]) -> None:
    _state_dir().mkdir(parents=True, exist_ok=True)
    path = _state_file()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def _load_state() -> dict[str, Any]:
    path = _state_file()
    if not path.is_file():
        raise MariofletError("No dev session found. Start one with `marioflet dev`.")
    return json.loads(path.read_text(encoding="utf-8"))


def _clear_state() -> None:
    _state_file().unlink(missing_ok=True)
    _state_dir().joinpath(RESTART_FILE).unlink(missing_ok=True)


def _pid_alive(pid: int) -> bool:
    if os.name == "nt":
        # os.kill(pid, 0) is not a liveness probe on Windows: it fails with
        # WinError 87 for live processes, which made `stop` and `restart`
        # report "not running". Query the process handle instead.
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x1000, False, pid)  # QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        try:
            exit_code = ctypes.c_ulong()
            if not kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                return False
            return exit_code.value == 259  # STILL_ACTIVE
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def _ensure_dev_alive(state: dict[str, Any]) -> None:
    pid = int(state.get("dev_pid", 0))
    if not pid or not _pid_alive(pid):
        raise MariofletError("Dev session is not running.")


def _vm_service_ws_uri(uri: str) -> str:
    from urllib.parse import urlparse

    parsed = urlparse(uri)
    path = parsed.path.rstrip("/")
    return f"ws://{parsed.netloc}{path}/ws"
