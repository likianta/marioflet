"""Marioflet: Flet + marionette, and a shadcn-style UI facade.

Import the package as ``mf`` to build UIs from one namespace::

    import marioflet as mf

    mf.ShadcnTheme(content=mf.Button("Hello"))

The CLI entry point remains available as ``marioflet.main()`` and
``python -m marioflet``.
"""

from __future__ import annotations

from marioflet.ui import *
from marioflet.ui import __all__ as _ui_all

__all__ = [  # noqa: PLE0604
    *_ui_all,
    "main",
]


def main() -> None:
    from marioflet.__main__ import main as _main

    _main()
