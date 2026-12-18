"""Minimal shadcn-ui demo for marioflet research.

The marioflet debug client already contains the Dart side of
flet_shadcn_ui (registered in upstream/flet/client/lib/main.dart), so only
the Python package is needed:

    uv run --with flet-shadcn-ui python -m marioflet dev test/shadcn_demo.py -p 2003
"""

import flet as ft
import flet_shadcn_ui as shad


def main(page: ft.Page):
    page.title = "flet-shadcn-ui demo"
    page.padding = 24

    def toggle_theme(e):
        page.theme_mode = (
            ft.ThemeMode.DARK
            if page.theme_mode == ft.ThemeMode.LIGHT
            else ft.ThemeMode.LIGHT
        )
        page.update()

    page.add(
        shad.Theme(
            color_scheme=shad.ColorScheme.VIOLET,
            content=ft.Column(
                spacing=16,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            shad.Button("Primary"),
                            shad.Button(
                                "Secondary",
                                variant=shad.ButtonVariant.SECONDARY,
                            ),
                            shad.Button(
                                "Outline",
                                variant=shad.ButtonVariant.OUTLINE,
                            ),
                            shad.Button(
                                "Destructive",
                                variant=shad.ButtonVariant.DESTRUCTIVE,
                            ),
                            shad.Button(
                                "With icon",
                                leading=shad.LucideIcons.ARROW_RIGHT,
                            ),
                        ],
                    ),
                    ft.Row(
                        spacing=12,
                        controls=[
                            shad.Input(label="Email", placeholder="you@example.com"),
                            shad.Checkbox(label="Remember me"),
                            shad.Switch(label="Notifications"),
                        ],
                    ),
                    shad.Card(
                        title="Notifications",
                        description="You have 3 unread messages.",
                        content=ft.Column(
                            tight=True,
                            controls=[
                                shad.Badge("New", variant=shad.BadgeVariant.DEFAULT),
                                ft.Text("Compare with core ft.* controls below."),
                            ],
                        ),
                        footer=ft.Row(
                            spacing=8,
                            controls=[
                                shad.Button("Mark as read"),
                                ft.FilledButton("Core FilledButton"),
                                ft.OutlinedButton("Core OutlinedButton"),
                            ],
                        ),
                    ),
                    shad.Button("Toggle light/dark", on_click=toggle_theme),
                ],
            ),
        )
    )


if __name__ == "__main__":
    ft.run(main)
