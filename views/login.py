import flet as ft

import storage


def build(page, on_success):
    username = ft.TextField(label="Uživatelské jméno", autofocus=True)
    password = ft.TextField(
        label="Heslo",
        password=True,
        can_reveal_password=True,
        on_submit=lambda e: do_login(e),
    )
    error = ft.Text(color=ft.Colors.RED)

    def read_inputs():
        u = (username.value or "").strip()
        p = password.value or ""
        if len(u) < 3 or len(p) < 6:
            error.value = "Jméno min. 3 znaky, heslo min. 6 znaků."
            page.update()
            return None
        return u, p

    def do_login(e):
        creds = read_inputs()
        if not creds:
            return
        uid = storage.login(*creds)
        if uid is None:
            error.value = "Špatné jméno nebo heslo."
            page.update()
            return
        on_success(uid, creds[0])

    def do_register(e):
        creds = read_inputs()
        if not creds:
            return
        uid = storage.register(*creds)
        if uid is None:
            error.value = "Toto jméno už existuje."
            page.update()
            return
        on_success(uid, creds[0])

    return ft.Container(
        expand=True,
        alignment=ft.alignment.center,
        content=ft.Column(
            [
                ft.Icon(ft.Icons.DASHBOARD, size=64, color=ft.Colors.INDIGO),
                ft.Text("Denní přehled", size=26, weight=ft.FontWeight.BOLD),
                username,
                password,
                error,
                ft.FilledButton("Přihlásit se", on_click=do_login, width=360),
                ft.OutlinedButton("Vytvořit účet", on_click=do_register, width=360),
            ],
            width=360,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12,
        ),
    )