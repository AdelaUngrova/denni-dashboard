from datetime import date, datetime

import flet as ft


def card(*controls):
    return ft.Card(
        content=ft.Container(padding=16, content=ft.Column(list(controls), spacing=8))
    )


def stat(label, value, icon, color):
    return ft.Container(
        expand=True,
        padding=12,
        border_radius=12,
        bgcolor=ft.Colors.with_opacity(0.1, color),
        content=ft.Column(
            [
                ft.Icon(icon, color=color),
                ft.Text(value, size=20, weight=ft.FontWeight.BOLD),
                ft.Text(label, size=12),
            ],
            spacing=4,
        ),
    )


def selected_day(page) -> str:
    """Vybrané datum (ISO text), výchozí je dnešek."""
    return page.session.get("sel_date") or date.today().isoformat()


def date_bar(page, refresh):
    day = selected_day(page)
    label = date.fromisoformat(day).strftime("%d. %m. %Y")

    def on_pick(e):
        if e.control.value:
            page.session.set("sel_date", e.control.value.date().isoformat())
        refresh()

    def open_picker(e):
        page.open(
            ft.DatePicker(
                value=datetime.fromisoformat(day),
                first_date=datetime(2020, 1, 1),
                last_date=datetime(2100, 12, 31),
                on_change=on_pick,
            )
        )

    def go_today(e):
        page.session.set("sel_date", date.today().isoformat())
        refresh()

    return ft.Row(
        [
            ft.Icon(ft.Icons.CALENDAR_MONTH),
            ft.Text(label, weight=ft.FontWeight.BOLD, expand=True),
            ft.IconButton(ft.Icons.EDIT_CALENDAR, tooltip="Vybrat datum", on_click=open_picker),
            ft.TextButton("Dnes", on_click=go_today),
        ]
    )