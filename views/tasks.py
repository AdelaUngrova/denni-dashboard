import flet as ft

import storage
from ui import card, date_bar, selected_day


def build(page, user_id, refresh):
    day = selected_day(page)

    text = ft.TextField(label="Nový úkol", expand=True, on_submit=lambda e: add(e))

    def add(e):
        if not (text.value or "").strip():
            return
        storage.add("tasks", user_id, day=day, text=text.value.strip(), done=0)
        refresh()

    def toggle(row_id, value):
        storage.set_done(user_id, row_id, value)
        refresh()

    def remove(row_id):
        storage.delete("tasks", user_id, row_id)
        refresh()

    items = [
        ft.Row(
            [
                ft.Checkbox(
                    value=bool(x["done"]),
                    on_change=lambda e, rid=x["id"]: toggle(rid, e.control.value),
                ),
                ft.Text(
                    x["text"],
                    expand=True,
                    style=ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH)
                    if x["done"]
                    else None,
                ),
                ft.IconButton(ft.Icons.DELETE_OUTLINE,
                              on_click=lambda e, rid=x["id"]: remove(rid)),
            ]
        )
        for x in storage.for_date("tasks", user_id, day)
    ]

    return ft.Column(
        [
            ft.Text("Úkoly", size=22, weight=ft.FontWeight.BOLD),
            card(
                date_bar(page, refresh),
                ft.Row([text, ft.IconButton(ft.Icons.ADD_CIRCLE, icon_size=36, on_click=add)]),
            ),
            ft.Text("Úkoly pro vybrané datum", weight=ft.FontWeight.W_600),
            *(items or [ft.Text("Zatím nic.", italic=True)]),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=8,
    )