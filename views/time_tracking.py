import flet as ft

import storage
from config import ACTIVITIES
from ui import card, date_bar, selected_day


def build(page, user_id, refresh):
    day = selected_day(page)

    activity = ft.Dropdown(
        label="Aktivita",
        value=ACTIVITIES[0],
        expand=True,
        options=[ft.dropdown.Option(a) for a in ACTIVITIES],
    )
    minutes = ft.TextField(label="Minuty", keyboard_type=ft.KeyboardType.NUMBER, width=120)

    def add(e):
        try:
            value = int(minutes.value)
            if value <= 0:
                raise ValueError
        except (ValueError, TypeError):
            minutes.error_text = "Celé číslo > 0"
            page.update()
            return
        storage.add("time_entries", user_id, day=day, activity=activity.value, minutes=value)
        refresh()

    def remove(row_id):
        storage.delete("time_entries", user_id, row_id)
        refresh()

    items = [
        ft.ListTile(
            leading=ft.Icon(ft.Icons.TIMER_OUTLINED),
            title=ft.Text(x["activity"]),
            subtitle=ft.Text(f"{x['minutes']} min"),
            trailing=ft.IconButton(ft.Icons.DELETE_OUTLINE,
                                   on_click=lambda e, rid=x["id"]: remove(rid)),
        )
        for x in storage.for_date("time_entries", user_id, day)
    ]

    return ft.Column(
        [
            ft.Text("Čas", size=22, weight=ft.FontWeight.BOLD),
            card(
                date_bar(page, refresh),
                ft.Row([activity, minutes], spacing=8),
                ft.FilledButton("Přidat čas", icon=ft.Icons.ADD, on_click=add),
            ),
            ft.Text("Záznamy pro vybrané datum", weight=ft.FontWeight.W_600),
            *(items or [ft.Text("Zatím nic.", italic=True)]),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=12,
    )