[README.md](https://github.com/user-attachments/files/36296182/README.md)
# Denní přehled

Aplikace v Pythonu a [Fletu](https://flet.dev) pro každodenní přehled: zapisuj, kolik jsi utratil a na čem si strávil čas a co ještě musíš udělat. Z těchto dat se automaticky vytvoří souhrn dne i týdne.

## Funkce

- **Uživatelské účty**: registrace a přihlášení, každý uživatel vidí jen svoje data
- **Výdaje**: částka, kategorie a poznámka
- **Čas**: kolik minut zabrala která aktivita
- **Úkoly**: seznam úkolů s odškrtáváním
- **Výběr data**: záznamy lze zadávat i zpětně k libovolnému dni
- **Přehled dne**: kolik se utratilo, na co šlo nejvíc peněz i času a které úkoly zbývají, pro libovolný den
- **Týdenní přehled**: souhrn od pondělí do neděle s listováním mezi týdny

## Požadavky

- Python 3.10 nebo novější
- Flet 0.28.3 (je v `requirements.txt`)

## Instalace a spuštění

```bash
git clone https://github.com/AdelaUngrova/denni-dashboard.git
cd denni-dashboard
pip install -r requirements.txt
python main.py
```

Při prvním spuštění se vytvoří databáze `app.db`. Na úvodní obrazovce si vytvoř účet (jméno aspoň 3 znaky, heslo aspoň 6 znaků).

### Spuštění v prohlížeči

Na posledním řádku `main.py` nahraď volání `ft.app(target=main)` za:

```python
ft.app(target=main, view=ft.AppView.WEB_BROWSER)
```

## Struktura projektu

```
.
├── main.py            # vstupní bod, navigace a přihlášení
├── config.py          # seznam kategorií výdajů a aktivit
├── storage.py         # databáze (SQLite) a práce s účty
├── ui.py              # společné prvky rozhraní (karty, výběr data)
├── requirements.txt
└── views/
    ├── login.py           # přihlášení a registrace
    ├── summary.py         # přehled dne
    ├── week.py            # přehled týdne
    ├── expenses.py        # výdaje
    ├── time_tracking.py   # čas
    └── tasks.py           # úkoly
```
.

## Data a bezpečnost

- Data se ukládají lokálně do souboru `app.db` (SQLite). Soubor není součástí repozitáře.
- Hesla se neukládají v čitelné podobě, ale jako hash.
- Každý záznam má `user_id` a všechny dotazy podle něj filtrují.
