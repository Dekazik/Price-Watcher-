# PriceWatcher – Product Price Tracker

University course project (Programming in Python, Technical University of Košice, Faculty of Electrical Engineering and Informatics).

**Author:** Artem Lepekh

## About the project

### Short description

PriceWatcher is an application for tracking product prices in online shops. The user enters a product link, a CSS selector of the price element and a desired (target) price. The application periodically checks the current price on the web, stores the history of price changes and notifies the user when the price drops to the desired level.

### Current features

- **Web user interface (FastAPI + Jinja2):**
  - **Dashboard (`/`):** overview of the number of tracked products, the total amount left to reach targets, reached targets, recently added products and the latest price events;
  - **Products (`/products`):** table of tracked products with live search, pagination, statuses (`Monitoring`, `Target reached`, `Check failed`) and a bulk check (`Check all now`);
  - **Add product (`/add-product`):** form with validation, a selectable individual check interval and a live price preview from the page (`/api/preview-price`);
  - **Product detail (`/product/{id}`):** product detail with a 30-day trend, a countdown to the next check, a table of price change history, a `Check now` button and product deletion;
  - **Settings (`/settings`):** enabling/disabling automatic checks, default interval, Telegram bot configuration and test, currency selection (`EUR €`, `USD $`, `GBP £`, `CZK Kč`, `UAH ₴`) applied across the whole application;
- **Automatic background monitoring:** periodic check of products according to their individual interval (`check_interval`);
- **Web scraping:** downloading HTML pages and extracting the price via a CSS selector (`requests` + `BeautifulSoup`);
- **SQLite database (`price_watcher.db`):** storing products, price history and settings;
- **Telegram notifications:** sending an alert when the price drops to the target value.

### Technology areas used

1. **Web backend and user interface:** `FastAPI`, `Uvicorn` and the `Jinja2` templating system (HTML/CSS/JS).
2. **Web scraping:** `requests` and `beautifulsoup4` for downloading HTML pages of online shops, locating the price element via a CSS selector and cleaning the text into a numeric value.
3. **Database:** the built-in `sqlite3` library for persistent storage of tracked products, price history and settings.
4. **HTTP and external API / automation:** integration with the Telegram Bot API for sending alerts and an automatic background monitoring cycle.

## Requirements

- Python 3.10 or newer
- Operating system: Windows, Linux or macOS
- Internet connection (downloading prices from online shops)
- Optional: a Telegram bot for sending notifications

## Installation

1. Clone the repository and go to its folder:
   ```bash
   git clone https://github.com/YOUR_USERNAME/price-watcher.git
   cd price-watcher
   ```
2. Create and activate a virtual environment:
   ```bash
   # Windows
   python -m venv .venv
   .\.venv\Scripts\activate

   # Linux / macOS
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running

```bash
uvicorn src.web.main:app --reload
```

The application will be available at `http://127.0.0.1:8000`. The `price_watcher.db` database is created on first run.

Tests: `pytest -v`

## Configuration

Copy `.env.example` to `.env`. The environment variables are optional, Telegram can also be configured directly in the web interface:

- `TELEGRAM_BOT_TOKEN` – bot token from @BotFather
- `TELEGRAM_CHAT_ID` – your Telegram Chat ID

### Telegram bot

Telegram notifications require your own Telegram bot.

1. Open Telegram and search for [@BotFather](https://t.me/BotFather).
2. Create a new bot with the `/newbot` command.
3. Copy the token that BotFather gives you.
4. Find out your Telegram Chat ID (for example using the bot [@userinfobot](https://t.me/userinfobot)).
5. Start the application and open the **Settings** page.
6. In the Notifications section enter the Bot Token and Chat ID and click **Connect**.
7. After a successful connection you will receive a message in Telegram, which verifies that notifications work.

The configuration is saved locally to the `.env` file. Do not share this file and do not commit it to the Git repository.

## Basic usage

1. Open `http://127.0.0.1:8000` and in **Settings** set the currency, the default check interval and Telegram.
2. On the **Add product** page enter the name, product URL, the CSS selector of the price (in the browser: *Inspect element → Copy selector*), the target price and the check interval. The form shows a live price preview from the page.
3. In the **Products** list you can search products and run a bulk check with the *Check all now* button.
4. In the **product detail** you can see the 30-day trend, the price history and the countdown to the next check. The *Check now* button and product deletion are available there.
5. The application checks prices automatically in the background. When the price drops to the target value, a Telegram notification is sent.

## Sources and tools used

- **Python documentation:** https://docs.python.org/3/
- **Requests documentation:** https://requests.readthedocs.io/
- **Beautiful Soup 4 documentation:** https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- **SQLite3 documentation:** https://docs.python.org/3/library/sqlite3.html
- **FastAPI:** https://fastapi.tiangolo.com/
- **Jinja2:** https://jinja.palletsprojects.com/en/stable/
- **Telegram Bot API:** https://core.telegram.org/bots/api
- **AI assistants:** used for designing the project structure, help with writing and debugging code (web interface, scraping, tests) and for preparing the documentation. I reviewed and tested all the code and I understand it.

## Video presentation

[Watch the PriceWatcher project video presentation on YouTube](https://youtu.be/BNJ-m44ELRM)

## Documentation

Full technical documentation (in Slovak) is available in the `docs/` folder.
