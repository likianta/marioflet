# Marioflet

Flet + Marionette for AI-assisted desktop tool development.

## Background

[Flet](https://flet.dev) lets Python developers build Flutter-rendered apps without writing Dart. [Marionette](https://marionette.leancode.co) lets an AI agent inspect and drive a running Flutter app through the Dart VM service, via MCP.

Marioflet combines the two:

- Python stays the application language.
- The UI is rendered by Flutter and can target desktop platforms.
- An AI agent can list interactive elements, tap, type, scroll, take screenshots, and verify the result while the app is running.

The target user is a Python full-stack developer building small desktop tools for personal use. The current scope is deliberately narrow:

- Desktop only. macOS is tested first; Windows is planned.
- No end-user packaging, installers, signing, or asset-path lookup.
- Debug/dev builds only. Marionette is not shipped in release builds.

Current status: a working proof of concept on macOS with a click-counter app and an end-to-end reload/restart/connect loop.

## How it works

```text
marioflet dev
├─ flet run ...            Python app + hot reload, served on port 8550
└─ flutter run ...         Instrumented debug Flet client
      └─ VM service URI ──> marionette_mcp ──> AI agent
```

The stock Flet desktop client is a release build, so it has no VM service and cannot be driven by Marionette. Marioflet therefore runs a debug build of Flet's own Flutter client (`upstream/flet/client`) with `marionette_flutter` compiled in.

Flet 1.x renders its controls with the standalone `material_ui` / `cupertino_ui` packages. Marionette needs the companion packages `marionette_material` and `marionette_cupertino` to recognize those widgets. The Python app itself does not need any Marionette-specific code.

## Requirements

- macOS (tested) or Windows (planned)
- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- Flutter SDK (the PoC used 3.50.1; Flet's checkout pins 3.47.9 in `.fvmrc`)
- Xcode and CocoaPods for the macOS client build
- `marionette_mcp` 1.0.0, registered as an MCP server in your AI client
- A local clone of the Flet repository under `upstream/flet`

## Setup

### 1. Install the Python package

```bash
git clone <this-repo> marioflet
cd marioflet
uv sync
```

The first `marioflet dev` may let `flet run` provision `flet-cli` / `flet-web`; this can take a little while.

### 2. Prepare the Flet client

```bash
git clone https://github.com/flet-dev/flet upstream/flet
```

The client lives in `upstream/flet/client`. For this repository's working copy it is already instrumented. If you recreate the clone, apply these changes:

Add the Marionette packages to the existing `dependencies:` section of `client/pubspec.yaml`:

```yaml
dependencies:
  # ...existing Flet dependencies...
  marionette_flutter: ^1.0.0
  marionette_material: ^1.0.0
  marionette_cupertino: ^1.0.0
```

Initialize the binding at the very start of `client/lib/main.dart`, before `setupDesktop()` and before anything else touches `WidgetsFlutterBinding`:

```dart
import 'package:marionette_cupertino/marionette_cupertino.dart';
import 'package:marionette_flutter/marionette_flutter.dart';
import 'package:marionette_material/marionette_material.dart';

void main([List<String>? args]) async {
  if (kDebugMode) {
    MarionetteBinding.ensureInitialized(
      const MarionetteConfiguration().withMaterialUi().withCupertinoUi(),
    );
  }

  await setupDesktop();
  // ...
}
```

The PoC also removes `flet_video` from the client. Its `media_kit` dependency downloads `libmpv` and mpv headers from GitHub during `pod install`, which can hang on slow networks. Remove the dependency, its import, and `flet_video.Extension()` if you do not need video playback.

Resolve client dependencies:

```bash
cd upstream/flet/client
flutter pub get
```

### 3. Register the Marionette MCP server

Install the bridge once:

```bash
dart pub global activate marionette_mcp
```

Then add `marionette_mcp` as a stdio MCP server in your AI client. `marionette_mcp` and `marionette_flutter` must be the same version (currently 1.0.0); `connect` fails on a version mismatch.

## Usage

Start a dev session:

```bash
uv run marioflet dev playground/click_counter.py
```

What `dev` does:

1. Starts `flet run -w -p 8550 -d` with `BROWSER=true`, so no browser opens.
2. Waits until `http://127.0.0.1:8550` is reachable.
3. Starts the debug Flet client with `flutter run -d macos -a http://127.0.0.1:8550`.
4. Parses the VM service URI from the client output and stores it in `.marioflet/session.json`.
5. Prints the URI when it becomes available.

In another terminal, print the connection details:

```bash
uv run marioflet connect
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
| `marioflet dev [script]` | Start the Flet server and the debug Flet client. |
| `marioflet connect` | Print the current Marionette VM service URI. |
| `marioflet reload` | Restart the Python app through Flet's watcher. |
| `marioflet restart` | Restart the Flutter client and update the VM service URI. |
| `marioflet focus` | Unminimize and bring the Flet client window to the front. |
| `marioflet stop` | Stop the dev session and clean up. |

Useful `dev` options:

- `-p, --port` — Flet server port (default `8550`).
- `-d, --device` — Flutter device (default `macos`, `windows`, or `linux`).
- `--client-dir` — path to the Flet client Flutter project.
- `--flutter` / `--flet` — explicit executable paths.
- `--watch {script,dir,recursive}` — what Flet watches (default `dir`).
- `--no-client` — start only the Flet server.
- `--pub` — let `flutter run` resolve packages instead of passing `--no-pub`.
- `--startup-timeout` — seconds to wait for the Flet server.

## Development workflow

- **Python changes**: `flet run` detects changes in the watched directory, kills the Python process, and starts it again. The Flutter window stays open and reconnects. `marioflet reload` triggers the same path. Python state is lost on every reload.
- **Flet client Dart changes**: run `marioflet restart` to rebuild and relaunch the client, or run `flutter run` manually in `upstream/flet/client` if you need Flutter's hot reload. Marionette's `hot_reload` / `hot_restart` tools act on the Dart VM, not on Python, so they do not reload the Flet app.
- **Reconnect after a client restart**: the VM service URI changes. Run `marioflet connect` again and reconnect the agent.
- **Stop everything**: `marioflet stop`.

Runtime state is written to `.marioflet/session.json` and `.marioflet/restart.request`; both are git-ignored.

## Development notes

- **Start order matters.** The CLI starts the Flet server first and only then launches the client. If you start them manually, do the same; starting the client during server restarts can leave Flet's boot screen stuck on "Working...".
- **Background interaction works, but visual readback can lag.** Pointer events dispatched by Marionette (`tap`, `enter_text`, `swipe`) still reach Flutter callbacks when the window is unfocused, occluded, or minimized; the handler runs and the app state changes. The render/readback side depends on Flutter's lifecycle: `inactive` (unfocused, or covered by another window on the same Space) keeps frames flowing, while `hidden` (minimized or otherwise not visible) defers frames. In the `hidden` state, `get_interactive_elements` and screenshots can show stale UI until the window is restored. Run `marioflet focus` before visual verification; it also unminimizes the window on macOS.
- **Prefer `key` over `control_<id>` for AI targeting.** Flet maps a Python control's `key` to a Flutter `ValueKey`; Marionette exposes it as the `key` selector. The `control_<id>` keys are runtime-generated and change across restarts.
- **`ft.Semantics` is not a `ValueKey`.** `Semantics(identifier=...)` is an accessibility layer, not widget identity. Use it for custom-painted or unkeyed content; use `key` for buttons, fields, and other interactive controls. Avoid wrapping frequently updated text in `Semantics`.
- **Marionette is debug-only.** Never enable it in a release build.
- **No video/media.** `flet_video` is removed to avoid `media_kit` / `libmpv` downloads. `flet_audio` is still present; remove it too if you only build small tools.
- **Flet's hot reload is a process restart.** It is fast, but it does not preserve Python state. Flutter's state-preserving hot reload is only available for Dart code run through `flutter run`.
- **Version coupling.** `marionette_mcp` and `marionette_flutter` must match. Flet's `material_ui` version can change when a different Flutter SDK resolves packages; pin versions if reproducibility matters.
- **Windows is not tested yet.** The CLI defaults to the `windows` device on Windows, but the client build and toolchain path are currently macOS-first.
- **`upstream/flet` is a local clone with direct edits.** This project does not maintain a patch series or submit changes upstream.

## Flutter behavior probe

`test/click_counter_in_unfocused_window.dart` is a plain Flutter app (not a Flet app) used to compare Marionette behavior against Flutter's desktop lifecycle. It also logs `increment` and `AppLifecycleState` transitions.

Run it with:

```bash
flutter run -d macos -t test/click_counter_in_unfocused_window.dart
```

Observed on macOS:

- Unfocused but visible, or covered by another window on the same Space: lifecycle is `inactive`; taps fire callbacks and the element tree updates normally.
- Minimized (or otherwise hidden): lifecycle becomes `hidden`; taps still fire callbacks, but the widget tree/screenshot can stay stale until the window is restored.
- `marioflet focus` restores and focuses the Flet window; for this plain Flutter probe, use the macOS app's own process name with System Events.

This confirms that the earlier stale readback is a lifecycle/frame-scheduling effect, not a Marionette interaction failure.

## Project layout

```text
src/marioflet/cli.py                        Command-line orchestration
playground/click_counter.py                 Minimal Flet app used by the PoC
test/click_counter_in_unfocused_window.dart Plain Flutter behavior probe
pubspec.yaml / macos/                       Flutter project for the probe
upstream/flet/                              Local Flet checkout (git-ignored)
```

## Status and next steps

Working today:

- Click-counter Flet app driven by Marionette end to end.
- `dev` / `connect` / `reload` / `restart` / `focus` / `stop` orchestration.
- Stable `key`-based targeting.

Next:

- Trim the client to a light build by removing unused extensions.
- Test and document the Windows path.
- Optional: automatic MCP configuration from `marioflet connect`.
