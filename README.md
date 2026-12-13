# Semestrálny projekt - Programovanie v Pythone

**Študent:** Artem Lepekh  
**Názov projektu:** PriceWatcher (Sledovač cien produktov)

Podrobné a aktuálne znenie zadania je na stránke predmetu:  
https://marek-horvath.github.io/python/projekt/

## Zadanie

Navrhnite a implementujte vlastný individuálny projekt v jazyku Python. Téma je voľná, projekt však musí riešiť konkrétny problém alebo poskytovať ucelenú funkcionalitu.

Projekt musí zmysluplne kombinovať minimálne **3 technologické oblasti**, napríklad:

- skriptovanie, súbory alebo automatizácia;
- GUI alebo webové používateľské rozhranie;
- HTTP a externé API;
- databáza;
- spracovanie alebo vizualizácia dát;
- web scraping alebo automatizácia prehliadača;
- web backend;
- iná primeraná Python technológia.

Samotný import knižnice sa nepočíta. Každá zvolená technológia musí riešiť reálnu časť projektu.

## Míľniky a hodnotenie

| Časť | Termín | Body |
| --- | --- | ---: |
| MVP - prvá funkčná verzia | 6. týždeň semestra | 30 |
| Finálna aplikácia | 11.-13. týždeň semestra | 40 |
| Technická dokumentácia PDF | finálne odovzdanie | 20 |
| Približne 5-minútové video | finálne odovzdanie | 10 |
| **Spolu** | | **100** |

MVP musí obsahovať reálny spustiteľný kód a základ hlavnej funkcionality. Nestačí prázdna štruktúra, mockup ani dokument s návrhom.

## Požadovaný obsah repozitára

- zdrojový kód rozdelený do zmysluplných modulov;
- tento `README.md` doplnený o informácie o projekte;
- `pyproject.toml` alebo `requirements.txt`;
- `.gitignore`;
- `.env.example`, ak projekt používa konfiguračné premenné;
- testy primerané typu projektu;
- potrebné assets alebo malé datasety;
- finálna technická dokumentácia v PDF, odporúčane v rozsahu približne 10-15 strán.

Video necommitujte ako veľký binárny súbor do Git repozitára. Spôsob jeho odovzdania bude oznámený samostatne.

## Pravidlá práce

- Commitujte priebežne. Jeden veľký commit na konci sa nepovažuje za priebežnú prácu.
- Projekt musí byť možné spustiť na inom počítači podľa návodu v README.
- Necommitujte heslá, API kľúče, tokeny, osobné dáta ani obsah súboru `.env`.
- Nepoužívajte hardcoded absolútne cesty závislé od vášho počítača.
- Ošetrite neplatné vstupy a bežné chybové situácie.
- Uprednostnite menší funkčný a kvalitný projekt pred veľkým nefunkčným riešením.

## Použitie AI

AI nástroje sú povolené. Za celý odovzdaný projekt však zodpovedáte vy. Musíte rozumieť použitému kódu, vedieť ho vysvetliť, upraviť a obhájiť svoje technické rozhodnutia.

Výraznejšie použitie AI, externých šablón, tutoriálov alebo prevzatého kódu uveďte v dokumentácii. Nepochopenie podstatnej časti riešenia môže viesť k bodovej penalizácii alebo k nesplneniu podmienok predmetu.

## Výskumné spracovanie

Odovzdaný projekt môže byť použitý na pedagogický alebo vedecký výskum. Pred spracovaním budú odstránené priame identifikátory študenta a výsledky budú prezentované iba v anonymizovanej alebo súhrnnej podobe.

---

## O projekte

### Krátky popis

PriceWatcher je aplikácia na sledovanie cien tovarov na internetových obchodoch. Používateľ si zadá odkaz na produkt, CSS selektor ceny a požadovanú (cieľovú) cenu. Aplikácia pravidelne overuje aktuálnu cenu na webe, ukladá históriu zmien a upozorní používateľa, keď cena klesne na požadovanú úroveň.

### Aktuálna funkcionalita

- **Webové používateľské rozhranie (FastAPI + Jinja2):**
  - **Dashboard (`/`):** prehľad počtu sledovaných produktov, sumy do cieľa, dosiahnutých cieľov, naposledy pridaných produktov a posledných cenových udalostí;
  - **Products (`/products`):** tabuľka sledovaných produktov so živým vyhľadávaním, stránkovaním, stavmi (`Monitoring`, `Target reached`, `Check failed`) a hromadnou kontrolou `Check all now`;
  - **Add product (`/add-product`):** formulár s validáciou, výberom individuálneho intervalu kontroly a živým náhľadom ceny zo stránky (`/api/preview-price`);
  - **Product detail (`/product/{id}`):** detail produktu s 30-dňovým trendom, odpočtom do ďalšej kontroly, tabuľkou histórie zmien cien, tlačidlom `Check now` a zmazaním produktu;
  - **Settings (`/settings`):** zapnutie/vypnutie automatických kontrol, predvolený interval, konfigurácia a test Telegram bota, výber meny (`EUR €`, `USD $`, `GBP £`, `CZK Kč`, `UAH ₴`) aplikovanej v celej aplikácii;
- **Automatické monitorovanie na pozadí:** periodická kontrola produktov podľa ich individuálneho intervalu (`check_interval`);
- **Web scraping:** sťahovanie HTML stránok a extrakcia ceny cez CSS selektor (`requests` + `BeautifulSoup`);
- **SQLite databáza (`price_watcher.db`):** ukladanie produktov, histórie cien a nastavení;
- **Telegram notifikácie:** odoslanie upozornenia pri poklese ceny na cieľovú hodnotu.

### Použité technologické oblasti

1. **Web backend a používateľské rozhranie:** `FastAPI`, `Uvicorn` a šablónovací systém `Jinja2` (HTML/CSS/JS).
2. **Web scraping:** `requests` a `beautifulsoup4` na sťahovanie HTML stránok e-shopov, vyhľadanie elementu ceny cez CSS selektor a očistenie textu na číselnú hodnotu.
3. **Databáza:** zabudovaná knižnica `sqlite3` na trvalé ukladanie sledovaných produktov, histórie cien a nastavení.
4. **HTTP a externé API / automatizácia:** integrácia s Telegram Bot API na odosielanie upozornení a automatický monitorovací cyklus na pozadí.

## Požiadavky

- Python 3.10 alebo novší
- Operačný systém: Windows, Linux alebo macOS
- Pripojenie na internet (sťahovanie cien z e-shopov)
- Voliteľne: Telegram bot na odosielanie upozornení

## Inštalácia

1. Naklonujte repozitár a prejdite do jeho priečinka:
   ```bash
   git clone https://git.kpi.fei.tuke.sk/python/2026/artem-lepekh.git
   cd artem-lepekh
   ```
2. Vytvorte a aktivujte virtuálne prostredie:
   ```bash
   # Windows
   python -m venv .venv
   .\.venv\Scripts\activate

   # Linux / macOS
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. Nainštalujte závislosti:
   ```bash
   pip install -r requirements.txt
   ```

## Spustenie

```bash
uvicorn src.web.main:app --reload
```
Aplikácia bude dostupná na adrese `http://127.0.0.1:8000`. Databáza `price_watcher.db` sa vytvorí pri prvom spustení.

Testy: `pytest -v`

## Konfigurácia

Skopírujte `.env.example` do `.env`. Premenné prostredia sú voliteľné, Telegram je možné nastaviť aj priamo vo webovom rozhraní:

- `TELEGRAM_BOT_TOKEN` – token bota od @BotFather
- `TELEGRAM_CHAT_ID` – vaše Telegram Chat ID


### Telegram bot

Telegram notifikácie vyžadujú vlastného Telegram bota.

1. Otvorte Telegram a vyhľadajte [@BotFather](https://t.me/BotFather).
2. Vytvorte nového bota pomocou príkazu `/newbot`.
3. Skopírujte token, ktorý vám BotFather poskytne.
4. Zistite svoje Telegram Chat ID (napríklad pomocou bota [@userinfobot](https://t.me/userinfobot)).
5. Spustite aplikáciu a otvorte stránku **Settings**.
6. V sekcii Notifications zadajte Bot Token a Chat ID a kliknite na tlačidlo **Connect**.
7. Po úspešnom pripojení vám príde správa v Telegrame, čím sa overí, že notifikácie fungujú.

Konfigurácia sa uloží lokálne do súboru `.env`. Tento súbor nezdieľajte a necommitujte do Git repozitára.

## Základné použitie

1. Otvorte `http://127.0.0.1:8000` a v časti **Settings** nastavte menu, predvolený interval kontroly a Telegram.
2. Na stránke **Add product** zadajte názov, URL produktu, CSS selektor ceny (v prehliadači *Inspect element → Copy selector*), cieľovú cenu a interval kontroly. Formulár zobrazí živý náhľad ceny zo stránky.
3. V zozname **Products** môžete produkty vyhľadávať a spustiť hromadnú kontrolu tlačidlom *Check all now*.
4. V **detaile produktu** vidíte 30-dňový trend, históriu cien a odpočet do ďalšej kontroly. K dispozícii je tlačidlo *Check now* a zmazanie produktu.
5. Aplikácia kontroluje ceny automaticky na pozadí. Keď cena klesne na cieľovú hodnotu, príde upozornenie cez Telegram.

## Zdroje a použité nástroje

- **Dokumentácia Python:** https://docs.python.org/3/
- **Requests dokumentácia:** https://requests.readthedocs.io/
- **Beautiful Soup 4 dokumentácia:** https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- **SQLite3 dokumentácia:** https://docs.python.org/3/library/sqlite3.html
- **FastAPI:** https://fastapi.tiangolo.com/
- **Jinja2:** https://jinja.palletsprojects.com/en/stable/
- **Telegram Bot API:** https://core.telegram.org/bots/api
- **AI asistenti:** použité na návrh štruktúry projektu, pomoc pri písaní a ladení kódu (webové rozhranie, scraping, testy) a na prípravu dokumentácie. Všetok kód som prešiel, otestoval a rozumiem mu.

## Video prezentácia

[Pozrieť video prezentáciu projektu PriceWatcher na YouTube](https://youtu.be/BNJ-m44ELRM)