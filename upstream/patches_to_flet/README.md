# Instrumenting the Flet Client for Marionette

This guide describes the manual changes to a local Flet checkout that Marioflet needs. There is no patch series and no upstream pull request; edit the Flet source directly.

The Flet checkout itself is not tracked by this repository. Only this guide lives under `upstream/patches_to_flet/`.

## 1. Clone Flet

From the root of this repository:

```bash
git clone https://github.com/flet-dev/flet upstream/flet
```

The Flutter client project is at `upstream/flet/client`.

## 2. Add the Marionette packages

Add these entries to the existing `dependencies:` section of `client/pubspec.yaml`:

```yaml
dependencies:
  # ... existing Flet dependencies ...
  marionette_flutter: ^1.0.0
  marionette_material: ^1.0.0
  marionette_cupertino: ^1.0.0
```

Why all three:

- `marionette_flutter` provides the binding and VM service extensions.
- `marionette_material` teaches Marionette about the `material_ui` widgets that Flet 1.x uses.
- `marionette_cupertino` does the same for `cupertino_ui`.

All three must match the `marionette_mcp` version used by your AI client (currently 1.0.0).

## 3. Initialize the Marionette binding

In `client/lib/main.dart`, add the imports:

```dart
import 'package:marionette_cupertino/marionette_cupertino.dart';
import 'package:marionette_flutter/marionette_flutter.dart';
import 'package:marionette_material/marionette_material.dart';
```

Then add this at the very start of `main()`, before `setupDesktop()` and before anything else calls `WidgetsFlutterBinding.ensureInitialized()`:

```dart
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

`kDebugMode` comes from `package:flutter/foundation.dart`; Flet's `main.dart` already imports it. If your Flet revision does not, add the import.

Keep this behind `kDebugMode`. Release builds have no VM service and cannot be driven by Marionette.

## 4. Remove `flet_video` (recommended for small tools)

The PoC removes video support from the client:

1. Remove the `flet_video` dependency from `client/pubspec.yaml`.
2. Remove `import 'package:flet_video/flet_video.dart' as flet_video;` from `client/lib/main.dart`.
3. Remove `flet_video.Extension()` from the extensions list.

Why: `flet_video` pulls in `media_kit`, which downloads `libmpv` and mpv headers from GitHub during the native build. That can be slow or hang, especially on Windows. The click counter does not need it.

Audio (`flet_audio`) is separate and does not use `media_kit`; it is still present after these changes.

## 5. Resolve client dependencies

```bash
cd upstream/flet/client
flutter pub get
```

On Windows PowerShell the command is the same.

## 6. Verify the instrumentation

From the repository root, start the dev session:

```bash
uv run marioflet dev playground/click_counter.py
```

On Windows, run the same command from PowerShell. `marioflet dev` uses the `windows` device by default on Windows, starts the Flet server on port 8550 without opening a browser, waits for it, and then runs the instrumented client with `flutter run`.

Print the Marionette URI in another terminal:

```bash
uv run marioflet connect
```

If the client starts and the URI is printed, the instrumentation is working.

## Windows prerequisites

- Install the Flutter SDK and enable Windows desktop support:

  ```powershell
  flutter config --enable-windows-desktop
  flutter doctor
  ```

- Install Visual Studio 2022 with the **Desktop development with C++** workload and a Windows 10/11 SDK.
- The Flet client's Windows runner is `upstream/flet/client/windows`.
- `marioflet dev` defaults to `-d windows` on Windows. Override it with `--device` if needed.
- `uv sync` installs `flet-cli` and `flet-web`, so `flet run` has nothing to provision on first launch.
- Removing `flet_video` avoids the `media_kit` / `libmpv` download during the Windows build.

## Version notes

- `marionette_flutter`, `marionette_material`, `marionette_cupertino`: 1.0.0.
- `marionette_mcp`: 1.0.0.
- Flet's checkout pinned Flutter 3.47.9 in `.fvmrc`; the local checkout was bumped to 3.50.1, the SDK the PoC and the Windows setup use. A newer SDK may resolve a newer `material_ui` version. Pin versions if reproducible builds matter.
- Flet 1.x renders with `material_ui` / `cupertino_ui`, which is why `marionette_material` and `marionette_cupertino` are required.
- Marionette works only in debug/profile builds with a VM service, not in release builds.

## Updating Flet

This is a direct-edit workflow. If you pull a newer Flet revision, re-apply the steps above or keep your own diff.

Useful check:

```bash
cd upstream/flet
git diff -- client/pubspec.yaml client/lib/main.dart
```

No patch series or upstream PR is maintained by this project.

## Troubleshooting

- **`connect` fails with a version mismatch**: align `marionette_mcp` with the three client packages (1.0.0).
- **The client stays on Flet's "Working..." screen**: start the Flet server first, then the client. `marioflet dev` does this automatically; manual runs should wait for port 8550.
- **The native build hangs**: check whether `flet_video` is still present; remove it as described in step 4.
- **Buttons and fields are not recognized**: verify `marionette_material` / `marionette_cupertino` are installed and `.withMaterialUi().withCupertinoUi()` is configured.
- **Screenshots or element values look stale after an interaction**: the window may be minimized or Flutter may report it as `hidden`. Taps still reach callbacks, but frames can be deferred; restore and focus the window before visual verification.
- **`marioflet stop` leaves processes on Windows**: the stop command sends SIGTERM; Windows may terminate the dev process without running its cleanup. Close the Flet window or `flutter run` manually, or use `taskkill /PID <pid> /T /F`.
