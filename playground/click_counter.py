import flet as ft


def main(page: ft.Page):
    page.title = "Click Counter"
    count = 0
    value = ft.Text("Count: 0", size=28)

    def increment(e):
        nonlocal count
        count += 1
        value.value = f"Count: {count}"
        page.update()

    page.add(
        ft.Text("Flet x Marionette", size=20),
        value,
        ft.FilledButton("Increment", key="counter_button", on_click=increment),
    )


ft.run(main)
