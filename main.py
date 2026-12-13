import flet as ft

import storage
from views import expenses, login, summary, tasks, time_tracking, week


def main(page: ft.Page):
    storage.init_db()

    page.title = "Denní přehled"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO)
    page.padding = 0

    body = ft.Container(expand=True, padding=16)
    views = [summary, week, expenses, time_tracking, tasks]
    state = {"index": 0}

    # ---------- aplikace po přihlášení ----------
    def refresh():
        user_id = page.session.get("user_id")
        body.content = views[state["index"]].build(page, user_id, refresh)
        page.update()

    def on_nav(e):
        state["index"] = e.control.selected_index
        refresh()

    def logout(e):
        page.session.clear()
        show_login()

    def show_app():
        state["index"] = 0
        page.appbar = ft.AppBar(
            title=ft.Text(f"Ahoj, {page.session.get('username')}"),
            actions=[ft.IconButton(ft.Icons.LOGOUT, tooltip="Odhlásit", on_click=logout)],
        )
        page.navigation_bar = ft.NavigationBar(
            selected_index=0,
            on_change=on_nav,
                        destinations=[
                ft.NavigationBarDestination(icon=ft.Icons.DASHBOARD_OUTLINED,
                                            selected_icon=ft.Icons.DASHBOARD, label="Přehled"),
                ft.NavigationBarDestination(icon=ft.Icons.DATE_RANGE_OUTLINED,
                                            selected_icon=ft.Icons.DATE_RANGE, label="Týden"),
                ft.NavigationBarDestination(icon=ft.Icons.PAYMENTS_OUTLINED,
                                            selected_icon=ft.Icons.PAYMENTS, label="Výdaje"),
                ft.NavigationBarDestination(icon=ft.Icons.TIMER_OUTLINED,
                                            selected_icon=ft.Icons.TIMER, label="Čas"),
                ft.NavigationBarDestination(icon=ft.Icons.CHECKLIST,
                                            selected_icon=ft.Icons.CHECKLIST_RTL, label="Úkoly"),
            ],
        )
        refresh()

    # ---------- přihlášení ----------
    def on_login_success(user_id, username):
        page.session.set("user_id", user_id)
        page.session.set("username", username)
        show_app()

    def show_login():
        page.appbar = None
        page.navigation_bar = None
        body.content = login.build(page, on_login_success)
        page.update()

    page.add(ft.SafeArea(body, expand=True))
    show_login()


ft.app(target=main)
# Jako web: ft.app(target=main, view=ft.AppView.WEB_BROWSER)