from datetime import date

import flet as ft

import storage
from ui import card, date_bar, selected_day, stat


def day_content(user_id, day):
    """Seznam prvků se souhrnem jednoho dne (day = ISO datum). Používá i okno v Týdnu."""
    expenses = storage.for_date("expenses", user_id, day)
    times = storage.for_date("time_entries", user_id, day)
    tasks = storage.for_date("tasks", user_id, day)

    total_spent = sum(e["amount"] for e in expenses)
    by_cat = {}
    for e in expenses:
        by_cat[e["category"]] = by_cat.get(e["category"], 0) + e["amount"]

    by_act = {}
    for t in times:
        by_act[t["activity"]] = by_act.get(t["activity"], 0) + t["minutes"]
    total_min = sum(by_act.values())

    pending = [t for t in tasks if not t["done"]]
    done_count = len(tasks) - len(pending)

    top_cat = max(by_cat, key=by_cat.get) if by_cat else "—"
    top_act = max(by_act, key=by_act.get) if by_act else "—"

    spend_rows = [
        ft.Row([ft.Text(c, expand=True), ft.Text(f"{v:.0f} Kč", weight=ft.FontWeight.W_500)])
        for c, v in sorted(by_cat.items(), key=lambda kv: -kv[1])
    ] or [ft.Text("Žádné výdaje.", italic=True)]

    time_rows = []
    for a, m in sorted(by_act.items(), key=lambda kv: -kv[1]):
        time_rows.append(
            ft.Column(
                [
                    ft.Row([ft.Text(a, expand=True), ft.Text(f"{m // 60} h {m % 60} min")]),
                    ft.ProgressBar(value=m / total_min if total_min else 0, bar_height=8),
                ],
                spacing=4,
            )
        )
    if not time_rows:
        time_rows = [ft.Text("Žádný zaznamenaný čas.", italic=True)]

    pending_rows = [
        ft.Row([ft.Icon(ft.Icons.RADIO_BUTTON_UNCHECKED, size=18), ft.Text(t["text"])])
        for t in pending
    ] or [ft.Text("Nic nezbývá" if tasks else "Žádné úkoly.", italic=True)]

    return [
        ft.Row(
            [
                stat("Utraceno", f"{total_spent:.0f} Kč", ft.Icons.PAYMENTS, ft.Colors.GREEN),
                stat("Zaznamenáno", f"{total_min // 60} h {total_min % 60} min",
                     ft.Icons.TIMER, ft.Colors.BLUE),
                stat("Úkoly hotovo", f"{done_count}/{len(tasks)}",
                     ft.Icons.CHECK_CIRCLE, ft.Colors.ORANGE),
            ],
            spacing=8,
        ),
        card(
            ft.Text(" Nejvíc peněz šlo na", size=12),
            ft.Text(top_cat, size=18, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            *spend_rows,
        ),
        card(
            ft.Text(" Nejvíc času zabralo", size=12),
            ft.Text(top_act, size=18, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            *time_rows,
        ),
        card(
            ft.Text(f" Nedokončené úkoly ({len(pending)})", size=16,
                    weight=ft.FontWeight.BOLD),
            *pending_rows,
        ),
    ]


def build(page, user_id, refresh):
    day = selected_day(page)
    title = "Přehled dne – " + date.fromisoformat(day).strftime("%d. %m. %Y")

    return ft.Column(
        [
            ft.Text(title, size=22, weight=ft.FontWeight.BOLD),
            card(date_bar(page, refresh)),
            *day_content(user_id, day),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=12,
    )