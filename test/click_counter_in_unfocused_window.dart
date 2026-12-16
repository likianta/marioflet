// This is a Flutter app entrypoint, not a unit test. Run it with:
//   flutter run -d macos -t test/click_counter_in_unfocused_window.dart
//
// It exists to compare how a plain Flutter app behaves under Marionette when
// its window is unfocused, occluded, or minimized.

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:marionette_flutter/marionette_flutter.dart';

void main() {
  if (kDebugMode) {
    MarionetteBinding.ensureInitialized();
  }
  runApp(const ClickCounterApp());
}

class ClickCounterApp extends StatelessWidget {
  const ClickCounterApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Flutter Click Counter',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.blue),
        useMaterial3: true,
      ),
      home: const ClickCounterPage(),
    );
  }
}

class ClickCounterPage extends StatefulWidget {
  const ClickCounterPage({super.key});

  @override
  State<ClickCounterPage> createState() => _ClickCounterPageState();
}

class _ClickCounterPageState extends State<ClickCounterPage>
    with WidgetsBindingObserver {
  int _count = 0;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    debugPrint('lifecycle -> $state');
  }

  void _increment() {
    setState(() {
      _count += 1;
    });
    debugPrint('increment -> $_count');
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text('Flutter x Marionette', style: TextStyle(fontSize: 20)),
            const SizedBox(height: 12),
            Text(
              'Count: $_count',
              key: const ValueKey('counter_value'),
              style: const TextStyle(fontSize: 28),
            ),
            const SizedBox(height: 16),
            FilledButton(
              key: const ValueKey('counter_button'),
              onPressed: _increment,
              child: const Text('Increment'),
            ),
          ],
        ),
      ),
    );
  }
}
