import 'package:flet/flet.dart';
import 'package:flutter/widgets.dart';

import 'squircle_container.dart';

class Extension extends FletExtension {
  @override
  Widget? createWidget(Key? key, Control control) {
    switch (control.type) {
      case "SquircleContainer":
        return SquircleContainerControl(key: key, control: control);
    }
    return null;
  }
}
