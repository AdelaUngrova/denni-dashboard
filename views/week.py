from datetime import date, datetime, timedelta

import flet as ft

import storage
from ui import card, stat
from views.summary import day_content

DAY_NAMES = ["Po", "Út", "St", "Čt", "Pá", "So", "Ne"]


def fmt_min(m):
    return f"{m // 60} h {m % 60} min"


def monday(d):
    return d - timedelta(days=d.weekday())


def build(page, user_id, refresh):
    start_iso = page.session.get("sel_week")
    start = date.fromisoformat(start_iso) if start_iso else monday(date.today())
    days = [start + timedelta(days=i) for i in range(7)]
    first, last = days[0].isoformat(), days[-1].isoformat()
    is_current = start == monday(date.today())

    expenses = storage.between("expenses", user_id, first, last)
    times = storage.between("time_entries", user_id, first, last)
    tasks = storage.between("tasks", user_id, first, last)

    spent_by_day = {d.isoformat(): 0 for d in days}
    minutes_by_day = {d.isoformat(): 0 for d in days}
    by_cat = {}
    by_act = {}

    for e in expenses:
        spent_by_day[e["date"]] = spent_by_day.get(e["date"], 0) + e["amount"]
        by_cat[e["category"]] = by_cat.get(e["category"], 0) + e["amount"]
    for t in times:
        minutes_by_day[t["date"]] = minutes_by_day.get(t["date"], 0) + t["minutes"]
        by_act[t["activity"]] = by_act.get(t["activity"], 0) + t["minutes"]

    total_spent = sum(spent_by_day.values())
    total_min = sum(minutes_by_day.values())
    pending = [t for t in tasks if not t["done"]]
    done_count = len(tasks) - len(pending)

    top_cat = max(by_cat, key=by_cat.get) if by_cat else "—"
    top_act = max(by_act, key=by_act.get) if by_act else "—"
    priciest = max(spent_by_day, key=spent_by_day.get) if total_spent else None
    priciest_txt = (
        date.fromisoformat(priciest).strftime("%d. %m.") + f" ({spent_by_day[priciest]:.0f} Kč)"
        if priciest
        else "—"
    )

    # ---------- výběr týdne ----------
    def set_week(d):
        page.session.set("sel_week", monday(d).isoformat())
        refresh()

    def shift(n):
        set_week(start + timedelta(weeks=n))

    def open_picker(e):
        def on_pick(ev):
            if ev.control.value:
                set_week(ev.control.value.date())

        page.open(
            ft.DatePicker(
                value=datetime.combine(start, datetime.min.time()),
                first_date=datetime(2020, 1, 1),
                last_date=datetime(2100, 12, 31),
                on_change=on_pick,
            )
        )

    label = f"{days[0].strftime('%d. %m.')} – {days[-1].strftime('%d. %m. %Y')}"
    week_bar = card(
        ft.Row(
            [
                ft.IconButton(ft.Icons.CHEVRON_LEFT, tooltip="Předchozí týden",
                              on_click=lambda e: shift(-1)),
                ft.Column(
                    [
                        ft.Text(label, weight=ft.FontWeight.BOLD),
                        ft.Text("tento týden" if is_current else "", size=12),
                    ],
                    expand=True,
                    spacing=0,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.IconButton(ft.Icons.CHEVRON_RIGHT, tooltip="Další týden",
                              on_click=lambda e: shift(1)),
            ]
        ),
        ft.Row(
            [
                ft.OutlinedButton("Vybrat datum", icon=ft.Icons.EDIT_CALENDAR,
                                  on_click=open_picker),
                ft.TextButton("Tento týden", on_click=lambda e: set_week(date.today())),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
        ),
    )

    # ---------- detail dne ----------
    def open_day(iso):
        d = date.fromisoformat(iso)
        dlg = ft.AlertDialog(
            title=ft.Text(f"{DAY_NAMES[d.weekday()]} {d.strftime('%d. %m. %Y')}"),
            content=ft.Column(
                day_content(user_id, iso),
                scroll=ft.ScrollMode.AUTO,
                width=400,
                height=420,
                spacing=12,
            ),
            actions=[ft.TextButton("Zavřít", on_click=lambda e: page.close(dlg))],
        )
        page.open(dlg)

    def day_rows(values, fmt):
        peak = max(values.values()) if values else 0
        rows = []
        for d in days:
            iso = d.isoformat()
            v = values.get(iso, 0)
            rows.append(
                ft.Container(
                    ink=True,
                    border_radius=8,
                    padding=ft.padding.symmetric(vertical=4),
                    on_click=lambda e, i=iso: open_day(i),
                    content=ft.Row(
                        [
                            ft.Text(f"{DAY_NAMES[d.weekday()]} {d.day}.{d.month}.", width=64),
                            ft.ProgressBar(value=v / peak if peak else 0, bar_height=8,
                                           expand=True),
                            ft.Text(fmt(v), width=84, text_align=ft.TextAlign.RIGHT),
                        ]
                    ),
                )
            )
        return rows

    cat_rows = [
        ft.Row([ft.Text(c, expand=True), ft.Text(f"{v:.0f} Kč", weight=ft.FontWeight.W_500)])
        for c, v in sorted(by_cat.items(), key=lambda kv: -kv[1])
    ] or [ft.Text("Žádné výdaje v tomto týdnu.", italic=True)]

    act_rows = []
    for a, m in sorted(by_act.items(), key=lambda kv: -kv[1]):
        act_rows.append(
            ft.Column(
                [
                    ft.Row([ft.Text(a, expand=True), ft.Text(fmt_min(m))]),
                    ft.ProgressBar(value=m / total_min if total_min else 0, bar_height=8),
                ],
                spacing=4,
            )
        )
    if not act_rows:
        act_rows = [ft.Text("Žádný zaznamenaný čas v tomto týdnu.", italic=True)]

    pending_rows = [
        ft.Row(
            [
                ft.Icon(ft.Icons.RADIO_BUTTON_UNCHECKED, size=18),
                ft.Text(t["text"], expand=True),
                ft.Text(date.fromisoformat(t["date"]).strftime("%d. %m."), size=12),
            ]
        )
        for t in pending
    ] or [ft.Text("Žádné nedokončené úkoly" if tasks else "Žádné úkoly.", italic=True)]

    return ft.Column(
        [
            ft.Text("Týdenní přehled", size=22, weight=ft.FontWeight.BOLD),
            week_bar,
            ft.Text("Klikni na den pro jeho souhrn.", size=12),
            ft.Row(
                [
                    stat("Utraceno", f"{total_spent:.0f} Kč", ft.Icons.PAYMENTS, ft.Colors.GREEN),
                    stat("Zaznamenáno", fmt_min(total_min), ft.Icons.TIMER, ft.Colors.BLUE),
                    stat("Úkoly hotovo", f"{done_count}/{len(tasks)}",
                         ft.Icons.CHECK_CIRCLE, ft.Colors.ORANGE),
                ],
                spacing=8,
            ),
            card(
                ft.Text(" Nejvíc peněz šlo na", size=12),
                ft.Text(top_cat, size=18, weight=ft.FontWeight.BOLD),
                ft.Text(f"Nejdražší den: {priciest_txt}", size=12),
                ft.Divider(),
                *cat_rows,
            ),
            card(ft.Text("Výdaje po dnech", weight=ft.FontWeight.BOLD),
                 *day_rows(spent_by_day, lambda v: f"{v:.0f} Kč")),
            card(
                ft.Text(" Nejvíc času zabralo", size=12),
                ft.Text(top_act, size=18, weight=ft.FontWeight.BOLD),
                ft.Divider(),
                *act_rows,
            ),
            card(ft.Text("Čas po dnech", weight=ft.FontWeight.BOLD),
                 *day_rows(minutes_by_day, fmt_min)),
            card(
                ft.Text(f" Nedokončené úkoly ({len(pending)})", size=16,
                        weight=ft.FontWeight.BOLD),
                *pending_rows,
            ),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=12,
    )