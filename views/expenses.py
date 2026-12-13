import flet as ft

import storage
from config import CATEGORIES
from ui import card, date_bar, selected_day


def build(page, user_id, refresh):
    day = selected_day(page)

    amount = ft.TextField(label="Částka (Kč)", keyboard_type=ft.KeyboardType.NUMBER, expand=True)
    category = ft.Dropdown(
        label="Kategorie",
        value=CATEGORIES[0],
        expand=True,
        options=[ft.dropdown.Option(c) for c in CATEGORIES],
    )
    note = ft.TextField(label="Na co (poznámka)")

    def add(e):
        try:
            value = float((amount.value or "").replace(",", "."))
            if value <= 0:
                raise ValueError
        except ValueError:
            amount.error_text = "Zadej kladné číslo"
            page.update()
            return
        storage.add("expenses", user_id, day=day, amount=value, category=category.value,
                    note=note.value or "")
        refresh()

    def remove(row_id):
        storage.delete("expenses", user_id, row_id)
        refresh()

    items = [
        ft.ListTile(
            leading=ft.Icon(ft.Icons.PAYMENTS_OUTLINED),
            title=ft.Text(f"{x['amount']:.0f} Kč – {x['category']}"),
            subtitle=ft.Text(x["note"]) if x["note"] else None,
            trailing=ft.IconButton(ft.Icons.DELETE_OUTLINE,
                                   on_click=lambda e, rid=x["id"]: remove(rid)),
        )
        for x in storage.for_date("expenses", user_id, day)
    ]

    return ft.Column(
        [
            ft.Text("Výdaje", size=22, weight=ft.FontWeight.BOLD),
            card(
                date_bar(page, refresh),
                ft.Row([amount, category], spacing=8),
                note,
                ft.FilledButton("Přidat výdaj", icon=ft.Icons.ADD, on_click=add),
            ),
            ft.Text("Záznamy pro vybrané datum", weight=ft.FontWeight.W_600),
            *(items or [ft.Text("Zatím nic.", italic=True)]),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=12,
    )