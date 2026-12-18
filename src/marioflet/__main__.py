import importlib.metadata
import json as _json
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import typing as tp
import urllib.request
from pathlib import Path

from argsense import cli

DEFAULT_PORT = 8550
DEBUG_BINARY_ENV = 'MARIOFLET_DEBUG_BINARY'

_WATCH_MODES = ('script', 'dir', 'recursive')

_ENGINE_SWITCHES = (
    'enable-dart-profiling=true',
    'enable-checked-mode=true',
    'verify-entry-points=true',
)

_VM_SERVICE_PATTERNS = (
    re.compile(r'A Dart VM Service on .* is available at: (http://\S+)'),
    re.compile(r'The Dart VM [Ss]ervice is listening on (http://\S+)'),
)


class MariofletError(Exception):
    pass


# ---------------------------------------------------------------------------
# commands


def dev(
    script: str = '.',
    port: int = DEFAULT_PORT,
    device: str = '',
    watch: tp.Literal['script', 'dir', 'recursive'] = 'dir',
    ignore_dirs: str = '',
    client: bool = True,
    client_binary_path: str = '',
    verbose: bool = False,
    startup_timeout: int = 5,
) -> None:
    """
    Start the flet app and the prebuilt debug flet client, then print the -
    marionette uri.

    params:
        script: flet app script, directory (default: .; directories use -
            main.py), or importable module path such as `my_app.main` or -
            `my_app` (packages use `__main__.py`). A module path is launched -
            with `flet run -m` so relative imports work.
        port (-p): flet web server port.
        device (-d): flutter device id (default: macos, windows, or linux).
        watch (-w): what `flet run` watches for python changes.
        ignore_dirs:
            extra directories to leave out of the watch, comma-separated. -
            relative paths resolve against the app script directory, e.g. -
            "--ignore-dirs data,logs".
        client (-c):
            launch the debug client (use `--no-client` to start only the -
            flet server).
        client_binary_path (-b):
            path to the debug client exe, or the directory containing it. -
            defaults to MARIOFLET_DEBUG_BINARY, then -
            ~/.marioflet/<version>/marioflet_debug.exe.
        verbose (-v): print all output from the debug client (the Flet Dart
            client is very chatty in debug builds; only errors are shown by
            default).
        startup_timeout: seconds to wait for the flet server.
    """
    if watch not in _WATCH_MODES:
        raise MariofletError(
            f'invalid watch mode: {watch}. choose from: '
            + ', '.join(_WATCH_MODES)
        )
    debug_binary = (
        _resolve_debug_binary(client_binary_path) if client else None
    )
    session = DevSession(
        script=script,
        port=port,
        device=device,
        debug_binary=debug_binary,
        flet='',
        watch=watch,
        ignore_dirs=ignore_dirs,
        no_client=not client,
        verbose=verbose,
        startup_timeout=startup_timeout,
    )
    session.run()


def build(
    output: str = '',
    client_dir: str = '',
    flutter: str = '',
    pub: bool = False,
    force: bool = False,
) -> None:
    """
    build the instrumented debug flet client and install it as a reusable
    binary in a directory.

    params:
        output (-o): target directory for marioflet_debug.exe and its runtime
            files (default: ~/.marioflet/<version>).
        client_dir: path to the flet client flutter project.
        flutter: flutter executable (default: flutter on path).
        pub: let `flutter build` resolve packages instead of passing --no-pub.
        force (-f): overwrite the output directory if it is not empty.
    """
    if os.name != 'nt':
        raise MariofletError('`build` is currently supported on Windows only.')
    client_path = _find_client_dir(client_dir)
    _check_client_instrumented(client_path)
    flutter_exe = _find_executable('flutter', flutter)
    target_dir = _resolve_build_output(output)
    _prepare_output_dir(target_dir, force)
    _apply_client_icon(client_path)

    command = [flutter_exe, 'build', 'windows', '--debug']
    if not pub:
        command.append('--no-pub')
    print(f'[build] running in {client_path} ...')
    result = subprocess.run(command, check=False, cwd=client_path)
    if result.returncode != 0:
        raise MariofletError(
            f'`flutter build` exited with code {result.returncode}'
        )

    source_dir = client_path.joinpath(
        'build', 'windows', 'x64', 'runner', 'Debug'
    )
    if not source_dir.joinpath('flet.exe').is_file():
        raise MariofletError(
            f'Built debug client not found in {source_dir}'
        )
    target_exe = target_dir.joinpath(_debug_binary_filename())
    _install_debug_binary(source_dir, target_exe)
    print(f'Debug binary ready: {target_exe}')


def connect(
    timeout: int = 30, json: bool = False, session: str = ''
) -> None:
    """
    print the marionette vm service uri of an active dev session.

    params:
        timeout: seconds to wait for the client uri.
        json: print json.
        session: select a session by port, id or pid. When omitted, the
            single active session (preferring one in the current directory)
            is used.
    """
    path, state = _select_session(session)
    deadline = time.monotonic() + timeout
    while not state.get('vm_service_uri'):
        if time.monotonic() >= deadline:
            raise MariofletError(
                'No Marionette VM service URI yet. '
                'Is `python -m marioflet dev` running?'
            )
        time.sleep(0.5)
        fresh = _read_session_state(path)
        if fresh is None:
            raise MariofletError(
                'The dev session ended before its VM service URI was ready.'
            )
        state = fresh

    uri = state['vm_service_uri']
    ws_uri = _vm_service_ws_uri(uri)
    if json:
        print(_json.dumps({'uri': uri, 'ws_uri': ws_uri}, indent=2))
        return

    print(f'Marionette VM service: {uri}')
    print(f'WebSocket:             {ws_uri}')
    print()
    print('Use this URI with the marionette `connect` tool.')


def reload(session: str = '') -> None:
    """ask an active flet app to reload (restarts the python process).

    params:
        session: select a session by port, id or pid. When omitted, the
            single active session (preferring one in the current directory)
            is used.
    """
    _, state = _select_session(session)
    script = Path(state['script'])
    if not script.exists():
        raise MariofletError(f'Script not found: {script}')
    # flet run watches this file/directory and restarts the Python process.
    # A plain utime is not enough on macOS: watchdog may not report it, so
    # rewrite the same bytes to produce a real modify event.
    script.write_bytes(script.read_bytes())
    print(f'Reload requested: {script}')


def restart(session: str = '') -> None:
    """restart the flutter client of an active dev session.

    params:
        session: select a session by port, id or pid. When omitted, the
            single active session (preferring one in the current directory)
            is used.
    """
    path, state = _select_session(session)
    _ensure_dev_alive(state)
    _restart_file(path).write_text('1', encoding='utf-8')
    print('Client restart requested.')


def focus(session: str = '') -> None:
    """bring an active flet client window to the front.

    params:
        session: select a session by port, id or pid. When omitted, the
            single active session (preferring one in the current directory)
            is used.
    """
    _, state = _select_session(session)
    _focus_client_window(state.get('client_pid'))


def stop(session: str = '') -> None:
    """stop an active dev session.

    params:
        session: select a session by port, id or pid. When omitted, the
            single active session (preferring one in the current directory)
            is used.
    """
    if not session and not _list_sessions():
        print('Dev session is not running.')
        return
    path, state = _select_session(session)
    pid = int(state.get('dev_pid', 0))
    if pid and _pid_alive(pid):
        os.kill(pid, signal.SIGTERM)
        print(
            f'Stopped dev session {state.get("session_id", path.stem)} '
            f'(pid {pid}).'
        )
    else:
        print('Dev session is not running.')
    _clear_state(path, owner_pid=pid or None)


def sessions(json: bool = False) -> None:
    """list active marioflet dev sessions.

    params:
        json: print as json.
    """
    active = _list_sessions()
    if json:
        print(
            _json.dumps(
                [
                    {
                        'session_id': state.get(
                            'session_id', path.stem
                        ),
                        'port': state.get('port'),
                        'dev_pid': state.get('dev_pid'),
                        'cwd': state.get('cwd'),
                        'script': state.get('script'),
                        'vm_service_uri': state.get('vm_service_uri'),
                    }
                    for path, state in active
                ],
                indent=2,
            )
        )
        return
    if not active:
        print('No active dev sessions.')
        return
    for path, state in active:
        print(
            f"{state.get('session_id', path.stem)}  "
            f"port={state.get('port')}  "
            f"pid={state.get('dev_pid')}  "
            f"cwd={state.get('cwd', '')}  "
            f"script={state.get('script', '')}"
        )


# ---------------------------------------------------------------------------
# dev session


class DevSession:
    def __init__(
        self,
        *,
        script: str,
        port: int,
        device: str,
        debug_binary: Path | None,
        flet: str,
        watch: str,
        ignore_dirs: str,
        no_client: bool,
        verbose: bool = False,
        startup_timeout: int,
    ) -> None:
        self.script, self.module, self.cwd = _resolve_target(script)
        self.port = port
        self.device = device or _default_device()
        self.debug_binary = debug_binary
        self.flet = _find_flet(flet)
        self.watch = watch
        ignore_base = self.script.parent if self.module is None else self.cwd
        self.ignore_dirs = _resolve_ignore_dirs(ignore_dirs, ignore_base)
        self.no_client = no_client
        self.verbose = verbose
        self.startup_timeout = startup_timeout
        self.session_file = _session_file(self.port)

        self.flet_process: subprocess.Popen[str] | None = None
        self.client_process: subprocess.Popen[str] | None = None
        self.client_exited = threading.Event()
        self.vm_service_uri: str | None = None
        self._stopping = False

    def run(self) -> None:
        _ensure_port_free(self.port)
        _registry_dir().mkdir(parents=True, exist_ok=True)
        _install_stop_handler()

        print(f'Script:     {self.script}')
        if self.module is not None:
            print(f'Module:     {self.module}')
        print(f'Session:    {self.port}')
        if not self.no_client:
            print(f'Client:     {self.debug_binary}')
        print(f'Device:     {self.device}')
        print(f'Flet port:  {self.port}')
        if self.ignore_dirs:
            print(
                'Ignoring:   '
                + ', '.join(str(path) for path in self.ignore_dirs)
            )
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
        args = ['run', '-w', '-p', str(self.port)]
        if self.watch == 'dir':
            args.append('-d')
        elif self.watch == 'recursive':
            args.append('-r')
        # Never treat our own session state or the app's runtime files as an
        # app change; otherwise a session.json / log write can trigger an
        # endless reload loop when those live inside the watched directory.
        ignore_dirs = [
            str(_registry_dir()),
            *(str(path) for path in self.ignore_dirs),
        ]
        args.extend(['--ignore-dirs', ','.join(ignore_dirs)])
        if self.module is not None:
            args.extend(['-m', self.module])
        else:
            args.append(str(self.script))

        env = os.environ.copy()
        # Suppresses the browser on macOS/Unix; Windows needs the stub in
        # _flet_run_command instead.
        env['BROWSER'] = 'true'
        env['PYTHONUNBUFFERED'] = '1'
        print('[flet] starting...')
        command = _flet_run_command(self.flet, args)
        self.flet_process = _popen(command, cwd=self.cwd, env=env)
        _pump_output(self.flet_process, 'flet')

    def _wait_for_flet(self) -> None:
        url = f'http://127.0.0.1:{self.port}/'
        print(f'[flet] waiting for {url} ...')
        deadline = time.monotonic() + self.startup_timeout
        while time.monotonic() < deadline:
            if (
                self.flet_process is not None
                and self.flet_process.poll() is not None
            ):
                raise MariofletError(
                    f'flet run exited with code {self.flet_process.returncode}'
                )
            try:
                with urllib.request.urlopen(url, timeout=1) as response:
                    if response.status < 500:
                        print('[flet] server is up')
                        return
            except OSError:
                pass
            time.sleep(0.5)
        raise MariofletError(
            f'Flet server did not start within {self.startup_timeout}s'
        )

    def _start_client(self) -> None:
        assert self.debug_binary is not None
        env = os.environ.copy()
        env['FLUTTER_ENGINE_SWITCHES'] = str(len(_ENGINE_SWITCHES))
        for index, switch in enumerate(_ENGINE_SWITCHES, 1):
            env[f'FLUTTER_ENGINE_SWITCH_{index}'] = switch
        # Start with a hidden native window so the app's startup geometry
        # (mf.configure_window -> before_main) is applied before the window
        # is ever shown. This avoids a visible default-size flash/resize.
        env['FLET_HIDE_WINDOW_ON_START'] = 'true'
        env['MARIOFLET_STARTUP_HIDDEN'] = 'true'
        command = [
            str(self.debug_binary),
            f'http://127.0.0.1:{self.port}',
        ]

        self.client_exited.clear()
        self.vm_service_uri = None
        print(f'[client] starting {self.debug_binary.name} ...')
        process = _popen(
            command,
            cwd=self.debug_binary.parent,
            env=env,
        )
        self.client_process = process
        _pump_output(
            process,
            'client',
            on_line=self._on_client_line,
            on_exit=lambda: self._on_client_exit(process),
            line_filter=None if self.verbose else _should_print_client_line,
        )

    def _restart_client(self) -> None:
        print('[client] restarting ...')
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
                print(
                    f'[marioflet] Marionette VM service: {self.vm_service_uri}'
                )
                print(
                    '[marioflet] Run `python -m marioflet connect` for the '
                    'WebSocket form.'
                )
                print()
                return

    # -- loop

    def _loop(self) -> None:
        restart_file = _restart_file(self.session_file)
        while True:
            if restart_file.exists():
                restart_file.unlink(missing_ok=True)
                if not self.no_client:
                    self._restart_client()
            if self.no_client:
                if (
                    self.flet_process is not None
                    and self.flet_process.poll() is not None
                ):
                    break
            elif self.client_exited.is_set():
                print('[client] debug client exited; stopping dev session')
                break
            time.sleep(0.5)

    def _cleanup(self) -> None:
        if self._stopping:
            return
        self._stopping = True
        print('[marioflet] shutting down ...')
        self._stop_client()
        if self.flet_process is not None:
            _terminate(self.flet_process)
            self.flet_process = None
        _clear_state(self.session_file, owner_pid=os.getpid())

    # -- state

    def _write_state(self) -> None:
        state = {
            'session_id': str(self.port),
            'dev_pid': os.getpid(),
            'script': str(self.script),
            'module': self.module,
            'cwd': str(self.cwd),
            'port': self.port,
            'device': self.device,
            'debug_binary': (
                str(self.debug_binary) if self.debug_binary else None
            ),
            'vm_service_uri': self.vm_service_uri,
            'flet_pid': self.flet_process.pid if self.flet_process else None,
            'client_pid': (
                self.client_process.pid if self.client_process else None
            ),
            'started_at': time.time(),
        }
        _save_state(self.session_file, state)


# ---------------------------------------------------------------------------
# helpers


def _focus_client_window(pid: int | None = None) -> None:
    system = platform.system()
    if system == 'Darwin':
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
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            # The client may not be named "Flet" when an app is packaged.
            result = subprocess.run(
                ['osascript', '-e', 'tell application "Flet" to activate'],
                capture_output=True,
                text=True,
                check=False,
            )
        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip()
            raise MariofletError(
                'Could not focus the Flet window'
                + (f': {detail}' if detail else '.')
            )
        print('Focused the Flet window.')
        return

    if system == 'Windows':
        target = str(pid) if pid and _pid_alive(pid) else "'Flet'"
        result = subprocess.run(
            [
                'powershell',
                '-NoProfile',
                '-Command',
                f'$ws = New-Object -ComObject WScript.Shell; '
                f'if (-not $ws.AppActivate({target})) {{ exit 1 }}',
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise MariofletError('Could not focus the Flet window.')
        print('Focused the Flet window.')
        return

    raise MariofletError(
        f'`python -m marioflet focus` is not implemented on {system} yet.'
    )


def _version() -> str:
    try:
        return importlib.metadata.version('marioflet')
    except importlib.metadata.PackageNotFoundError:
        return '0.0.0'


def _debug_binary_filename() -> str:
    suffix = '.exe' if os.name == 'nt' else ''
    return f'marioflet_debug{suffix}'


def _default_binary_dir() -> Path:
    return Path.home().joinpath('.marioflet', _version())


def _default_binary_path() -> Path:
    return _default_binary_dir().joinpath(_debug_binary_filename())


def _resolve_build_output(output: str) -> Path:
    if not output:
        return _default_binary_dir()
    path = Path(output).expanduser()
    if not path.is_absolute():
        path = Path.cwd().joinpath(path)
    return path.resolve()


def _prepare_output_dir(target_dir: Path, force: bool) -> None:
    if target_dir.exists():
        if not target_dir.is_dir():
            raise MariofletError(
                f'Output path exists and is not a directory: {target_dir}'
            )
        if any(target_dir.iterdir()):
            if not force:
                raise MariofletError(
                    f'Output directory is not empty: {target_dir}. '
                    'Pass -f/--force to overwrite it.'
                )
            try:
                shutil.rmtree(target_dir)
            except OSError as exc:
                raise MariofletError(
                    f'Could not clear output directory {target_dir} '
                    f'(is an existing instance still running?): {exc}'
                ) from exc
    target_dir.mkdir(parents=True, exist_ok=True)


def _resolve_debug_binary(client_binary_path: str = '') -> Path:
    filename = _debug_binary_filename()
    raw = (client_binary_path or '').strip()
    source = '-b/--client-binary-path'
    if not raw:
        raw = os.environ.get(DEBUG_BINARY_ENV, '').strip()
        source = DEBUG_BINARY_ENV
    if raw:
        path = Path(raw).expanduser()
        if not path.is_absolute():
            path = Path.cwd().joinpath(path)
        path = path.resolve()
        if path.is_dir():
            candidate = path.joinpath(filename)
            if candidate.is_file():
                return candidate
            raise MariofletError(
                f'Debug binary not found in {path}: expected {filename} '
                f'(from {source}).'
            )
        if path.is_file():
            return path
        raise MariofletError(
            f'Debug binary not found: {path} (from {source}).'
        )
    candidate = _default_binary_path()
    if candidate.is_file():
        return candidate
    raise MariofletError(
        f'Debug binary not found: {candidate}. '
        'Build it first with `python -m marioflet build`, or pass '
        f'-b <exe or dir> / set {DEBUG_BINARY_ENV}.'
    )


def _apply_client_icon(client_path: Path) -> None:
    """Embed marioflet's icon into the Flutter Windows runner resources."""
    icon_source = Path(__file__).resolve().with_name('flet_squircle_icon.ico')
    if not icon_source.is_file():
        return
    resources_dir = client_path.joinpath('windows', 'runner', 'resources')
    target_icon = resources_dir.joinpath('app_icon.ico')
    try:
        needs_update = (
            not target_icon.is_file()
            or target_icon.read_bytes() != icon_source.read_bytes()
        )
    except OSError:
        needs_update = True
    if not needs_update:
        return
    resources_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(icon_source, target_icon)
    rc_file = client_path.joinpath('windows', 'runner', 'Runner.rc')
    if rc_file.is_file():
        os.utime(rc_file, None)
    print(f'[build] applied marioflet icon: {icon_source}')


def _install_debug_binary(source_dir: Path, target_exe: Path) -> None:
    target_dir = target_exe.parent
    target_dir.mkdir(parents=True, exist_ok=True)
    try:
        shutil.copy2(source_dir.joinpath('flet.exe'), target_exe)
        for item in source_dir.iterdir():
            if item.name in ('flet.exe', 'flet.pdb'):
                continue
            dest = target_dir.joinpath(item.name)
            if item.is_dir():
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(item, dest)
            else:
                shutil.copy2(item, dest)
    except OSError as exc:
        raise MariofletError(
            f'Could not install debug binary to {target_exe} '
            f'(is an existing instance still running?): {exc}'
        ) from exc


_MODULE_RE = re.compile(r'^[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*$')


def _resolve_target(script: str) -> tuple[Path, str | None, Path]:
    """Resolves a script file/directory or an importable module path.

    Returns `(script_path, module_name, flet_cwd)`. A module is launched with
    `flet run -m <module>` from the current working directory, which keeps
    relative imports working; a file path keeps the script's directory as cwd.
    """
    raw = Path(script).expanduser()
    path = raw if raw.is_absolute() else Path.cwd().joinpath(raw)
    path = path.resolve()
    if path.is_dir():
        candidate = path.joinpath('main.py')
    else:
        candidate = path
    if candidate.exists():
        return candidate, None, candidate.parent

    if _MODULE_RE.match(script):
        module_path = Path.cwd().joinpath(*script.split('.'))
        if module_path.is_dir():
            module_path = module_path.joinpath('__main__.py')
        else:
            module_path = module_path.with_suffix('.py')
        module_path = module_path.resolve()
        if module_path.is_file():
            return module_path, script, Path.cwd()

    raise MariofletError(f'Script or module not found: {script}')


def _resolve_ignore_dirs(raw: str, base_dir: Path) -> list[Path]:
    """Resolves `--ignore-dirs` entries, relative to `base_dir`."""
    dirs: list[Path] = []
    for chunk in raw.split(','):
        name = chunk.strip()
        if not name:
            continue
        path = Path(name).expanduser()
        if not path.is_absolute():
            path = base_dir.joinpath(path)
        dirs.append(path.resolve())
    return dirs


def _default_device() -> str:
    system = platform.system()
    if system == 'Darwin':
        return 'macos'
    if system == 'Windows':
        return 'windows'
    return 'linux'


def _find_client_dir(explicit: str) -> Path:
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    if os.environ.get('MARIOFLET_CLIENT_DIR'):
        candidates.append(Path(os.environ['MARIOFLET_CLIENT_DIR']))
    candidates.append(Path.cwd().joinpath('upstream', 'flet', 'client'))
    # Started from another project: cwd has no `upstream`, but the checkout
    # this module was imported from does. `resolve()` matters here - the
    # package is often linked into another project (e.g. `lib/marioflet`), and
    # only the real path leads back to `upstream/flet/client`. A wheel install
    # has no `upstream` next to it, so this only ever adds one candidate.
    candidates.append(
        Path(__file__).resolve().parents[2].joinpath(
            'upstream', 'flet', 'client'
        )
    )

    tried = []
    for candidate in candidates:
        path = candidate.expanduser().resolve()
        tried.append(str(path))
        if path.joinpath('pubspec.yaml').is_file():
            return path
    raise MariofletError(
        'Flet client project not found. Pass --client-dir, set '
        'MARIOFLET_CLIENT_DIR, or run this command inside the marioflet '
        'repository. Tried:\n'
        + '\n'.join(f'  - {path}' for path in tried)
    )


def _check_client_instrumented(client_dir: Path) -> None:
    pubspec = client_dir.joinpath('pubspec.yaml')
    text = pubspec.read_text(encoding='utf-8')
    if 'marionette_flutter' not in text:
        raise MariofletError(
            f'The Flet client at {client_dir} is not instrumented with '
            'marionette_flutter.'
        )


def _find_executable(name: str, explicit: str) -> str:
    candidate = explicit or shutil.which(name)
    if not candidate:
        raise MariofletError(f'`{name}` not found on PATH.')
    return candidate


def _find_flet(explicit: str) -> str:
    if explicit:
        return explicit
    candidate = Path(sys.executable).with_name('flet')
    if candidate.is_file():
        return str(candidate)
    found = shutil.which('flet')
    if not found:
        raise MariofletError(
            '`flet` not found. Install flet-cli in the current environment.'
        )
    return found


# `flet run --web` opens the app in the default browser through
# `webbrowser.open()`. `BROWSER=true` only suppresses that where a Unix `true`
# binary exists: Python 3.14's GenericBrowser starts the value without a shell,
# so on Windows `true` is a missing executable and `webbrowser` falls back to
# the real default browser. Stub the module inside the flet-cli process when it
# runs in this environment.
_FLET_RUN_BOOTSTRAP = (
    'import webbrowser;'
    'webbrowser.open = webbrowser.open_new = webbrowser.open_new_tab = '
    'lambda *args, **kwargs: True;'
    'from flet.cli import main;'
    'main()'
)


def _flet_run_command(flet: str, args: list[str]) -> list[str]:
    # Run flet-cli in the interpreter that owns the `flet` launcher, so the
    # webbrowser stub lands in the process that would open the browser.
    python = Path(flet).with_name('python.exe' if os.name == 'nt' else 'python')
    if os.name == 'nt' and python.is_file():
        return [str(python), '-c', _FLET_RUN_BOOTSTRAP, *args]
    return [flet, *args]


def _ensure_port_free(port: int) -> None:
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(('127.0.0.1', port))
        except OSError as exc:
            raise MariofletError(
                f'Port {port} is already in use. Stop the existing app or '
                'choose another port.'
            ) from exc


def _popen(
    command: list[str], *, cwd: Path, env: dict[str, str] | None = None
) -> subprocess.Popen[str]:
    kwargs: dict[str, tp.Any] = {
        'cwd': str(cwd),
        'env': env,
        'stdout': subprocess.PIPE,
        'stderr': subprocess.STDOUT,
        'text': True,
        'bufsize': 1,
    }
    if os.name == 'nt':
        kwargs['creationflags'] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs['start_new_session'] = True
    return subprocess.Popen(command, **kwargs)


def _should_print_client_line(line: str) -> bool:
    """The debug Flet client logs every widget rebuild; keep only failures."""
    return any(
        marker in line
        for marker in (
            'Lost connection',
            'EXCEPTION CAUGHT',
            'Unhandled Exception',
            'Error:',
            'Failed to',
            '[ERROR',
        )
    )


def _pump_output(
    process: subprocess.Popen[str],
    label: str,
    *,
    on_line: tp.Callable[[str], None] | None = None,
    on_exit: tp.Callable[[], None] | None = None,
    line_filter: tp.Callable[[str], bool] | None = None,
) -> None:
    def worker() -> None:
        assert process.stdout is not None
        for line in process.stdout:
            text = line.rstrip('\n')
            if line_filter is None or line_filter(text):
                print(f'[{label}] {text}', flush=True)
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
        if os.name == 'nt':
            subprocess.run(
                ['taskkill', '/PID', str(process.pid), '/T', '/F'],
                capture_output=True,
                check=False,
            )
        else:
            os.killpg(os.getpgid(process.pid), signal.SIGTERM)
    except ProcessLookupError, PermissionError:
        pass
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()


def _install_stop_handler() -> None:
    def handler(_signum: int, _frame: tp.Any) -> None:
        raise KeyboardInterrupt

    try:
        signal.signal(signal.SIGTERM, handler)
    except ValueError, AttributeError:
        pass


def _registry_dir() -> Path:
    """Directory holding one json file per active dev session."""
    override = os.environ.get('MARIOFLET_STATE_DIR')
    if override:
        return Path(override).expanduser().resolve()
    return Path.home().joinpath('.marioflet', 'sessions')


def _session_file(port: int) -> Path:
    return _registry_dir().joinpath(f'{port}.json')


def _restart_file(session_file: Path) -> Path:
    return session_file.with_suffix('.restart')


def _save_state(path: Path, state: dict[str, tp.Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(_json.dumps(state, indent=2), encoding='utf-8')
    os.replace(tmp, path)


def _read_session_state(path: Path) -> dict[str, tp.Any] | None:
    try:
        data = _json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _list_sessions() -> list[tuple[Path, dict[str, tp.Any]]]:
    directory = _registry_dir()
    if not directory.is_dir():
        return []
    active: list[tuple[Path, dict[str, tp.Any]]] = []
    for path in sorted(directory.glob('*.json')):
        state = _read_session_state(path)
        if state is None:
            continue
        dev_pid = int(state.get('dev_pid') or 0)
        if dev_pid and _pid_alive(dev_pid):
            active.append((path, state))
        else:
            # Clean up state left behind by a crashed or killed session.
            path.unlink(missing_ok=True)
            _restart_file(path).unlink(missing_ok=True)
    return active


def _format_session_line(path: Path, state: dict[str, tp.Any]) -> str:
    return (
        f"{state.get('session_id', path.stem)} "
        f"(port={state.get('port')}, pid={state.get('dev_pid')}, "
        f"script={state.get('script', '')})"
    )


def _select_session(selector: str = '') -> tuple[Path, dict[str, tp.Any]]:
    active = _list_sessions()
    if selector:
        matches = []
        for path, state in active:
            keys = {
                str(state.get('session_id', '')),
                str(state.get('port', '')),
                str(state.get('dev_pid', '')),
                path.stem,
            }
            if selector.strip() in keys:
                matches.append((path, state))
        if not matches:
            raise MariofletError(
                f'No active dev session matches {selector!r}. '
                'Run `python -m marioflet sessions` to list sessions.'
            )
        if len(matches) > 1:
            raise MariofletError(
                f'Multiple active dev sessions match {selector!r}.'
            )
        return matches[0]

    if not active:
        raise MariofletError(
            'No active dev session. Start one with `python -m marioflet dev`.'
        )

    cwd = Path.cwd().resolve()
    local = []
    for path, state in active:
        state_cwd = state.get('cwd')
        if state_cwd and _paths_related(cwd, Path(str(state_cwd)).resolve()):
            local.append((path, state))
    pool = local or active
    if len(pool) == 1:
        return pool[0]

    lines = '\n'.join(
        f'  {_format_session_line(path, state)}' for path, state in pool
    )
    raise MariofletError(
        'Multiple active dev sessions found; select one with '
        '`--session <port|id>`:\n' + lines
    )


def _paths_related(a: Path, b: Path) -> bool:
    # True when a and b are the same directory or one is nested in the other.
    if os.path.normcase(str(a)) == os.path.normcase(str(b)):
        return True
    try:
        a.relative_to(b)
        return True
    except ValueError:
        pass
    try:
        b.relative_to(a)
        return True
    except ValueError:
        return False


def _clear_state(path: Path, owner_pid: int | None = None) -> None:
    if owner_pid is not None and path.is_file():
        state = _read_session_state(path)
        if state is not None and int(state.get('dev_pid') or 0) != owner_pid:
            # Never delete another session's state file.
            return
    path.unlink(missing_ok=True)
    _restart_file(path).unlink(missing_ok=True)


def _pid_alive(pid: int) -> bool:
    if os.name == 'nt':
        # os.kill(pid, 0) is not a liveness probe on Windows: it fails with
        # WinError 87 for live processes, which made `stop` and `restart`
        # report "not running". Query the process handle instead.
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(
            0x1000, False, pid
        )  # QUERY_LIMITED_INFORMATION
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


def _ensure_dev_alive(state: dict[str, tp.Any]) -> None:
    pid = int(state.get('dev_pid', 0))
    if not pid or not _pid_alive(pid):
        raise MariofletError('Dev session is not running.')


def _vm_service_ws_uri(uri: str) -> str:
    from urllib.parse import urlparse

    parsed = urlparse(uri)
    path = parsed.path.rstrip('/')
    return f'ws://{parsed.netloc}{path}/ws'


# ---------------------------------------------------------------------------
# entrance


def main() -> None:
    try:
        cli.run((dev, build, connect, reload, restart, focus, stop, sessions))
    except MariofletError as exc:
        print(f'marioflet: {exc}', file=sys.stderr)
        raise SystemExit(1) from exc
    except KeyboardInterrupt:
        print()


if __name__ == '__main__':
    # python -m marioflet -h
    # python -m marioflet dev -h
    main()
