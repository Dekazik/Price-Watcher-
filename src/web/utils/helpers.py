import os
import threading
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

ENV_PATH = Path(__file__).resolve().parents[3] / ".env"
ALLOWED_INTERVALS = {15, 30, 60, 180, 360, 1440}
_check_lock = threading.Lock()


def parse_dt(ts: str):
    """Parse SQLite UTC timestamp string into local naive datetime, or None."""
    try:
        dt_utc = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        return dt_utc.astimezone().replace(tzinfo=None)
    except (ValueError, TypeError):
        return None


def format_today_label(now: datetime | None = None) -> str:
    """Format header date label like 'Thursday, 3 December'."""
    now = now or datetime.now()
    return f"{now.strftime('%A')}, {now.day} {now.strftime('%B')}"


def format_last_check(dt: datetime | None, now: datetime | None = None) -> str | None:
    """Format last check timestamp as 'HH:MM' if today, or 'DD Mon, HH:MM' otherwise."""
    if dt is None:
        return None
    now = now or datetime.now()
    if dt.date() == now.date():
        return dt.strftime("%H:%M")
    return dt.strftime("%d %b, %H:%M")


def calculate_progress(current_price, target_price):
    if current_price is None or not target_price or current_price <= 0:
        return 0, None

    if current_price <= target_price:
        return 100, 0

    return min(100, target_price / current_price * 100), current_price - target_price


def extract_domain(url: str) -> str:
    netloc = urlparse(url).netloc

    if netloc.startswith("www."):
        return netloc[4:]

    return netloc or url


def format_relative_day(dt: datetime | None, now: datetime) -> str:
    if dt is None:
        return "recently added"

    days = (now.date() - dt.date()).days

    if days <= 0:
        return "added today"

    if days == 1:
        return "added yesterday"

    return f"added {days} days ago"


def format_interval_label(minutes: int) -> str:
    """Format interval minutes like '15 min', '1 hour', or 'Daily'."""
    if minutes >= 1440:
        return "Daily"
    if minutes >= 60 and minutes % 60 == 0:
        hours = minutes // 60
        return "Every hour" if hours == 1 else f"Every {hours} hours"
    return f"Every {minutes} min"


def resolve_product_status(current_price, target_price, latest_attempt_price=None) -> tuple[str, str]:
    """Return (css_status_key, human_label) for a product."""
    if current_price is None or latest_attempt_price is None:
        return "failed", "Check failed"
    if target_price is not None and current_price <= target_price:
        return "target-reached", "Target reached"
    return "monitoring", "Monitoring"


def read_telegram_env() -> tuple[str, str]:
    """Read Telegram bot token and chat ID from .env or environment."""
    values = {}
    if ENV_PATH.exists():
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                values[key.strip()] = val.strip().strip('"').strip("'")
    token = values.get("TELEGRAM_BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or ""
    chat_id = values.get("TELEGRAM_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID") or ""
    return token, chat_id


def send_telegram_message(token: str, chat_id: str, text: str) -> tuple[bool, str]:
    """Send a Telegram message and return (ok, status_message)."""
    if not token or not chat_id:
        return False, "Enter Telegram bot token and chat ID first."

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        resp = requests.post(
            url,
            data={"chat_id": chat_id, "text": text},
            timeout=10,
        )
        if resp.status_code == 200:
            return True, "Test message sent!"
        return False, f"Telegram error ({resp.status_code}). Check token and chat ID."
    except Exception as exc:
        return False, f"Connection failed: {exc}"


def _check_single_product(product: dict, symbol: str, token: str, chat_id: str) -> float | None:
    """Scrape a single product price, record history, and notify Telegram if target reached."""
    from src.database.db import save_price
    from src.scraper.universal import get_price

    try:
        price = get_price(product["url"], product["selector"])
    except Exception:
        price = None

    save_price(product["id"], price)

    target = product["target_price"]
    if price is not None and target is not None and price <= target and token and chat_id:
        msg = (
            f"🎯 PriceWatcher: price reached target!\n\n"
            f"Product: {product['name']}\n"
            f"Current price: {symbol}{price:.2f}\n"
            f"Your target: {symbol}{target:.2f}\n"
            f"Link: {product['url']}"
        )
        send_telegram_message(token, chat_id, msg)

    return price


def check_all_products_now() -> int:
    """Scrape current prices for all products, save history, and send target alerts."""
    from src.database.db import get_all_products, get_currency_symbol

    with _check_lock:
        products = get_all_products()
        if not products:
            return 0

        symbol = get_currency_symbol()
        token, chat_id = read_telegram_env()

        checked = 0
        for product in products:
            _check_single_product(product, symbol, token, chat_id)
            checked += 1

        return checked


def check_product_now(product_id: int) -> bool:
    """Scrape current price for a single product by ID."""
    from src.database.db import get_currency_symbol, get_product

    with _check_lock:
        product = get_product(product_id)
        if product is None:
            return False

        symbol = get_currency_symbol()
        token, chat_id = read_telegram_env()
        _check_single_product(product, symbol, token, chat_id)
        return True


def check_due_products() -> int:
    """Check products whose per-product check_interval has elapsed."""
    from src.database.db import (
        get_all_products,
        get_currency_symbol,
        get_product_last_check_timestamp,
        get_settings,
    )

    settings = get_settings()
    if not settings["auto_check_enabled"]:
        return 0

    if not _check_lock.acquire(blocking=False):
        return 0

    try:
        now = datetime.now()
        products = get_all_products()
        if not products:
            return 0

        symbol = get_currency_symbol()
        token, chat_id = read_telegram_env()
        default_interval = settings["check_interval"]

        checked = 0
        for product in products:
            interval_minutes = product.get("check_interval") or default_interval
            last_ts = get_product_last_check_timestamp(product["id"])
            last_dt = parse_dt(last_ts) if last_ts else None

            if last_dt is None or (now - last_dt).total_seconds() >= interval_minutes * 60:
                _check_single_product(product, symbol, token, chat_id)
                checked += 1

        return checked
    finally:
        _check_lock.release()
