# Marioflet

Flet + Marionette for AI-assisted desktop tool development.

## Background

[Flet](https://flet.dev) lets Python developers build Flutter-rendered apps without writing Dart. [Marionette](https://marionette.leancode.co) lets an AI agent inspect and drive a running Flutter app through the Dart VM service, via MCP.

Marioflet combines the two:

- Python stays the application language.
- The UI is rendered by Flutter and can target desktop platforms.
- An AI agent can list interactive elements, tap, type, scroll, take screenshots, and verify the result while the app is running.

The target user is a Python full-stack developer building small desktop tools for personal use. The current scope is deliberately narrow:

- Desktop only. macOS and Windows are both tested.
- No end-user packaging, installers, signing, or asset-path lookup.
- Debug/dev builds only. Marionette is not shipped in release builds.

Current status: a working proof of concept on macOS and Windows, with a click-counter app and an end-to-end reload/restart/connect loop.

## How it works

```text
python -m marioflet dev
├─ flet run ...            Python app + hot reload, served on port 8550
└─ marioflet_debug.exe     Prebuilt instrumented debug Flet client (bin/<version>/)
      └─ VM service URI ──> marionette_mcp ──> AI agent
```

The stock Flet desktop client is a release build, so it has no VM service and cannot be driven by Marionette. Marioflet therefore runs a debug build of Flet's own Flutter client (`upstream/flet/client`) with `marionette_flutter` compiled in. The debug client is built once with `python -m marioflet build` and then launched directly on each `dev`/`restart`.

Flet 1.x renders its controls with the standalone `material_ui` / `cupertino_ui` packages. Marionette needs the companion packages `marionette_material` and `marionette_cupertino` to recognize those widgets. The Python app itself does not need any Marionette-specific code.

## Requirements

- macOS or Windows (both tested)
- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- Flutter SDK (the PoC used 3.50.1; the local Flet checkout's `.fvmrc` was bumped to 3.50.1 to match)
- Xcode and CocoaPods for the macOS client build
- Windows: Visual Studio 2022 with Desktop development with C++ and a Windows 10/11 SDK
- `marionette_mcp` 1.0.0, registered as an MCP server in your AI client
- A local clone of the Flet repository under `upstream/flet`; see the [client instrumentation guide](upstream/patches_to_flet/README.md)

## Setup

### 1. Install the Python package

```bash
git clone <this-repo> marioflet
cd marioflet
uv sync
```

`flet-cli` and `flet-web` are declared dependencies, so `uv sync` already provides everything `flet run` needs; nothing is provisioned on first launch.

### 2. Prepare the Flet client

Clone Flet into `upstream/flet`, then instrument its Flutter client with Marionette.

Follow the manual guide:

**[Instrumenting the Flet Client for Marionette](upstream/patches_to_flet/README.md)**

It covers the `pubspec.yaml` dependencies, the `MarionetteBinding` initialization in `main.dart`, removing `flet_video`, resolving packages, and the Windows prerequisites.

The result is a debug Flet client with `marionette_flutter`, `marionette_material`, and `marionette_cupertino`.

### 3. Build the debug binary

Build the debug client into a reusable binary:

```bash
uv run python -m marioflet build -o bin/0.1.0a5
```

This writes `marioflet_debug.exe`, the runtime DLLs, and `data/` directly into the given directory (`bin/0.1.0a5/`). Without `-o`, the output directory defaults to `~/.marioflet/<version>/`. The target directory is created if missing; if it exists it must be empty, otherwise the command exits with an error unless `-f/--force` is passed. `dev` requires this binary and exits with an error if it is missing. To point `dev` at it, pass `-b <exe or dir>` or set `MARIOFLET_DEBUG_BINARY` (accepts the exe or the directory containing it).

### 4. Register the Marionette MCP server

Install the bridge once:

```bash
dart pub global activate marionette_mcp
```

Then add `marionette_mcp` as a stdio MCP server in your AI client. `marionette_mcp` and `marionette_flutter` must be the same version (currently 1.0.0); `connect` fails on a version mismatch.

## Usage

Build the debug binary once (see Setup), then start a dev session:

```bash
uv run python -m marioflet build -o bin/0.1.0a5
uv run python -m marioflet dev -b bin/0.1.0a5 playground/click_counter.py
```

If the binary was built to the default `~/.marioflet/<version>/marioflet_debug.exe`, `-b` can be omitted.

What `dev` does:

1. Resolves the prebuilt debug binary from `-b` (exe or directory), then `MARIOFLET_DEBUG_BINARY` (exe or directory), then `~/.marioflet/<version>/marioflet_debug.exe`, and exits with an error if it is missing.
2. Starts `flet run -w -p 8550 -d`, with browser opening suppressed: `BROWSER=true` on macOS, and a stubbed `webbrowser` inside flet-cli on Windows, where `BROWSER=true` only falls back to the real browser (Python 3.14 runs the value without a shell).
3. Waits until `http://127.0.0.1:8550` is reachable.
4. Launches the debug binary directly with `FLUTTER_ENGINE_SWITCH_*` enabling the VM service, passing `http://127.0.0.1:8550` as its argument.
5. Parses the VM service URI from the client output and stores the session
   state in `~/.marioflet/sessions/<port>.json` (or `$MARIOFLET_STATE_DIR`).
6. Prints the URI when it becomes available.

In another terminal, print the connection details:

```bash
uv run python -m marioflet connect
```

Output:

```text
Marionette VM service: http://127.0.0.1:51196/NbUrL5FB97E=/
WebSocket:             ws://127.0.0.1:51196/NbUrL5FB97E=/ws
```

Give the URI to the AI agent's Marionette `connect` tool. A typical prompt:

```text
Connect to http://127.0.0.1:51196/NbUrL5FB97E=/, list the interactive
elements, tap the button with key "counter_button", and verify that the
counter changed.
```

The example app uses a stable key:

```python
ft.FilledButton("Increment", key="counter_button", on_click=increment)
```

### Commands

| Command | Description |
| --- | --- |
| `python -m marioflet build [-o DIR]` | Build the debug Flet client into a reusable binary. |
| `python -m marioflet dev [script]` | Start the Flet server and the prebuilt debug Flet client. |
| `python -m marioflet connect` | Print the current Marionette VM service URI. |
| `python -m marioflet reload` | Restart the Python app through Flet's watcher. |
| `python -m marioflet restart` | Relaunch the debug Flet client and update the VM service URI. |
| `python -m marioflet focus` | Unminimize and bring the Flet client window to the front. |
| `python -m marioflet stop` | Stop the dev session and clean up. |

Useful `build` options:

- `-o, --output` — target directory for `marioflet_debug.exe` and its runtime files (default: `~/.marioflet/<version>`).
- `-f, --force` — overwrite the output directory if it is not empty.
- `--client-dir` — path to the Flet client Flutter project.
- `--flutter` — explicit Flutter executable path.
- `--pub` — let `flutter build` resolve packages instead of passing `--no-pub`.

Useful `dev` options:

- `-p, --port` — Flet server port (default `8550`).
- `-d, --device` — Flutter device (default `macos`, `windows`, or `linux`).
- `-b, --client-binary-path` — debug client exe or its directory.
- `-v, --verbose` — print all debug-client output (the Flet Dart client logs every rebuild in debug builds; by default only client errors are shown).
- `--watch {script,dir,recursive}` — what Flet watches (default `dir`).
- `--ignore-dirs` — extra directories to exclude from the watch, comma-separated.
- `--no-client` — start only the Flet server.
- `--startup-timeout` — seconds to wait for the Flet server.

`dev` resolves its debug binary in this order: `-b/--client-binary-path`, then `MARIOFLET_DEBUG_BINARY` (each accepts the exe or the directory containing `marioflet_debug.exe`), then `~/.marioflet/<version>/marioflet_debug.exe`.

## Development workflow

- **Python changes**: `flet run` detects changes in the watched directory, kills the Python process, and starts it again. The Flutter window stays open and reconnects. `python -m marioflet reload` triggers the same path. Python state is lost on every reload.
- **Flet client Dart changes**: rebuild the debug binary with `python -m marioflet build -o <dir> -f`, then run `python -m marioflet stop` and start a new dev session (or restart after rebuilding). `flutter run` hot reload/restart is not used; the client is launched directly from the prebuilt binary.
- **Reconnect after a client restart**: the VM service URI changes. Run `python -m marioflet connect` again and reconnect the agent.
- **Stop everything**: `python -m marioflet stop`.

Runtime state is written to `~/.marioflet/sessions/<port>.json` with a
matching `<port>.restart` request file, so several dev sessions can run at
once. Each session gets its own file and is addressed with
`--session <port|session-id|pid>`; `python -m marioflet sessions` lists the
active ones. Legacy `.marioflet/session.json` files are no longer used.

## UI components

Import marioflet as `mf` instead of mixing `flet` and `flet-shadcn-ui`:

```python
import marioflet as mf

def main(page: mf.Page):
    page.theme = mf.PageTheme(
        color_scheme_seed='#2F6FED', font_family='Segoe UI', use_material3=True
    )
    page.add(
        mf.ShadcnTheme(
            color_scheme=mf.ColorScheme.ZINC,
            expand=True,
            content=mf.Column(
                [
                    mf.Input(label='Name', placeholder='My service'),
                    mf.Switch(label='Auto start'),
                    mf.Button('Save', leading=mf.LucideIcons.CHECK),
                ],
                spacing=12,
            ),
        )
    )
```

- Shadcn controls and enums: `Button`, `IconButton`, `Input`, `Textarea`,
  `Switch`, `Checkbox`, `Select`, `Card`, `Badge`, `Alert`, `Dialog`, `Tabs`,
  `Table`, `Separator`, `Tooltip`, `ButtonVariant`, `BadgeVariant`,
  `AlertVariant`, `DialogVariant`, `ColorScheme`, `LucideIcons`, and the
  other `flet-shadcn-ui` exports.
- Marioflet extensions: `ShadcnTheme` (also exported as `Theme`) keeps the
  shadcn palette while taking primary/ring/border from the Flet page theme;
  `SquircleContainer` draws continuous (superellipse) corners.
- Flet primitives re-exported for layouts and text: `Column`, `Row`, `Stack`,
  `Container`, `GridView`, `ListView`, `Text`, `Icon`, `Page`, `run`, plus
  their common enums/types (`Colors`, `Alignment`, `Padding`, `Border`,
  `FontWeight`, `TextOverflow`, `ScrollMode`, ...). Use
  `mf.PageTheme` when configuring `page.theme`.

### Design tokens

The default theme follows Forui preset `fcbbbd`: Mist base colors, Blue
primary (light `#0969da`, dark `#193cb8`), Lucide icons and the button radius
from the Large scale. Tokens live in `marioflet/tokens.py` and are exported on
`mf`:

- Lengths are plain numbers in pt, meaning Flutter/Flet logical pixels (dp).
- `mf.RADIUS` (14) is the single radius token shared by widgets and panels
  (cards, sheets, surfaces); there are no separate widget-radius and
  panel-radius tokens.
- `mf.SPACE_*` is a 4pt spacing grid (4, 8, 12, 16, 20, 24, 32).
- `mf.FIELD_HEIGHT_*`, `mf.ICON_BUTTON_SIZE`, `mf.ITEM_HEIGHT`,
  `mf.TILE_HEIGHT` mirror Forui `FSizes` desktop values.
- `mf.FONT_SIZE_*` mirror Forui `FTypeface` desktop values.
- `mf.LIGHT_COLORS` / `mf.DARK_COLORS` expose the Mist + Blue semantic
  palette.

`ShadcnTheme` defaults to `color_scheme='mist'`, applies the forui colors,
typography and field heights, and uses the single radius token. Passing any
other `flet-shadcn-ui` scheme name keeps the older fallback that takes
primary/border colors from the Flet Material page theme.

### Fonts

Fonts are configured in code through `mf`:

```python
mf.set_fonts(
    ui='HarmonyOS Sans SC Medium',
    mono='Paper Mono Medium',
    ui_fallbacks=['HarmonyOS Sans SC'],
    mono_fallbacks=['Paper Mono'],
)
```

- Default UI font: `Microsoft YaHei UI` on Windows; other platforms leave it
  empty so Flutter uses the system default.
- Default monospace font: `Consolas` (Windows), `Menlo` (macOS) or
  `DejaVu Sans Mono` (Linux). When a custom mono font is missing, the chain
  falls back to a guaranteed platform mono font first, then the UI font for
  CJK glyphs, then the UI fallbacks, and only then the generic `monospace`
  family (never before the UI font).
- `mf.Text` applies the configured UI font/fallbacks; `mf.MonoText` applies
  the monospace font/fallbacks; `mf.Textarea(mono=True)` uses the mono chain
  for textarea content. `mf.ShadcnTheme` forwards both chains to shadcn
  controls, and `mf.PageTheme(font_family=mf.ui_font() or None)` keeps
  Material controls in sync.

### Tooltip policy

Avoid tooltips unless the information cannot be conveyed by the control's
form, label or state. Buttons, icon buttons and status controls should make
their purpose visible on their own; this keeps the UI concise and avoids
extra accessibility nodes (AXTree warnings). Only add a tooltip when it
carries genuinely unavailable information.

Forui reference sources are linked under `upstream/forui`, `upstream/forui_cli`
and `upstream/forui_lucide` (junctions to the pub cache).

## Development notes

- **Start order matters.** The CLI starts the Flet server first and only then launches the client. If you start them manually, do the same; starting the client during server restarts can leave Flet's boot screen stuck on "Working...".
- **Background interaction works, but visual readback can lag.** Pointer events dispatched by Marionette (`tap`, `enter_text`, `swipe`) still reach Flutter callbacks when the window is unfocused, occluded, or minimized; the handler runs and the app state changes. The render/readback side depends on Flutter's lifecycle: `inactive` (unfocused, or covered by another window on the same Space) keeps frames flowing, while `hidden` (minimized or otherwise not visible) defers frames. In the `hidden` state, `get_interactive_elements` and screenshots can show stale UI until the window is restored. Run `marioflet focus` before visual verification; it also unminimizes the window on macOS.
- **Prefer `key` over `control_<id>` for AI targeting.** Flet maps a Python control's `key` to a Flutter `ValueKey`; Marionette exposes it as the `key` selector. The `control_<id>` keys are runtime-generated and change across restarts.
- **`ft.Semantics` is not a `ValueKey`.** `Semantics(identifier=...)` is an accessibility layer, not widget identity. Use it for custom-painted or unkeyed content; use `key` for buttons, fields, and other interactive controls. Avoid wrapping frequently updated text in `Semantics`.
- **Marionette is debug-only.** Never enable it in a release build.
- **No video/media.** `flet_video` is removed to avoid `media_kit` / `libmpv` downloads. `flet_audio` is still present; remove it too if you only build small tools.
- **Flet's hot reload is a process restart.** It is fast, but it does not preserve Python state. Flutter's state-preserving hot reload is only available for Dart code run through `flutter run`.
- **Version coupling.** `marionette_mcp` and `marionette_flutter` must match. Flet's `material_ui` version can change when a different Flutter SDK resolves packages; pin versions if reproducibility matters.
- **Windows is tested.** It needs Visual Studio 2022+ with the **Desktop development with C++** workload and a Windows 10/11 SDK; the CLI defaults to the `windows` device there.
- **`upstream/flet` is a local clone with direct edits.** Apply the changes described in the [client instrumentation guide](upstream/patches_to_flet/README.md). This project does not maintain a patch series or submit changes upstream.

## Flutter behavior probe

`test/click_counter_in_unfocused_window.dart` is a plain Flutter app (not a Flet app) used to compare Marionette behavior against Flutter's desktop lifecycle. It also logs `increment` and `AppLifecycleState` transitions.

Run it with:

```bash
flutter run -d macos -t test/click_counter_in_unfocused_window.dart
```

The probe was generated for macOS; its `macos/` runner is git-ignored. It is not required to run the Flet click counter.

Observed on macOS:

- Unfocused but visible, or covered by another window on the same Space: lifecycle is `inactive`; taps fire callbacks and the element tree updates normally.
- Minimized (or otherwise hidden): lifecycle becomes `hidden`; taps still fire callbacks, but the widget tree/screenshot can stay stale until the window is restored.
- `python -m marioflet focus` restores and focuses the Flet window; for this plain Flutter probe, use the macOS app's own process name with System Events.

This confirms that the earlier stale readback is a lifecycle/frame-scheduling effect, not a Marionette interaction failure.

## Project layout

```text
src/marioflet/__main__.py                   Command-line orchestration (argsense)
playground/click_counter.py                 Minimal Flet app used by the PoC
test/click_counter_in_unfocused_window.dart Plain Flutter behavior probe
pubspec.yaml / macos/                       Flutter project for the probe
upstream/flet/                              Local Flet checkout (git-ignored)
upstream/patches_to_flet/README.md          Flet client instrumentation guide
```

## Status and next steps

Working today:

- Click-counter Flet app driven by Marionette end to end, on macOS and Windows.
- `dev` / `connect` / `reload` / `restart` / `focus` / `stop` orchestration.
- Stable `key`-based targeting.

Next:

- Trim the client to a light build by removing unused extensions.
- Optional: automatic MCP configuration from `python -m marioflet connect`.
