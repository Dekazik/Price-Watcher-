import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).resolve().parents[2] / "price_watcher.db"

CURRENCIES = {
    "EUR": {"name": "Euro (€)", "symbol": "€"},
    "USD": {"name": "USD ($)", "symbol": "$"},
    "GBP": {"name": "GBP (£)", "symbol": "£"},
    "CZK": {"name": "CZK (Kč)", "symbol": "Kč"},
    "UAH": {"name": "UAH (₴)", "symbol": "₴"},
}

DEFAULT_SETTINGS = {
    "auto_check_enabled": "1",
    "check_interval": "60",
    "currency": "EUR",
    "convert_currency": "1",
}

def connect():
    return sqlite3.connect(DB_NAME)

def _ensure_products_columns(cur):
    cur.execute("PRAGMA table_info(products)")
    cols = {row[1] for row in cur.fetchall()}
    if "check_interval" not in cols:
        cur.execute("ALTER TABLE products ADD COLUMN check_interval INTEGER")


def init_db():
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            url TEXT,
            selector TEXT,
            target_price REAL,
            check_interval INTEGER
        )
    """)
    _ensure_products_columns(cur)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            price REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    conn.commit()
    conn.close()

def add_product(name, url, selector, target_price, check_interval=None):
    if check_interval is None:
        check_interval = get_settings()["check_interval"]

    conn = connect()
    cur = conn.cursor()
    _ensure_products_columns(cur)

    cur.execute(
        "INSERT INTO products (name, url, selector, target_price, check_interval) VALUES (?, ?, ?, ?, ?)",
        (name, url, selector, target_price, check_interval)
    )

    product_id = cur.lastrowid
    conn.commit()
    conn.close()
    return product_id



def get_all_products():
    conn = connect()
    cur = conn.cursor()
    _ensure_products_columns(cur)

    cur.execute("SELECT id, name, url, selector, target_price, check_interval FROM products")
    rows = cur.fetchall()

    conn.close()

    return [
        {
            "id": r[0],
            "name": r[1],
            "url": r[2],
            "selector": r[3],
            "target_price": r[4],
            "check_interval": r[5],
        }
        for r in rows
    ]

def get_product(product_id):
    conn = connect()
    cur = conn.cursor()
    _ensure_products_columns(cur)

    cur.execute(
        "SELECT id, name, url, selector, target_price, check_interval FROM products WHERE id = ?",
        (product_id,)
    )

    row = cur.fetchone()
    conn.close()

    if row is None:
        return None

    return {
        "id": row[0],
        "name": row[1],
        "url": row[2],
        "selector": row[3],
        "target_price": row[4],
        "check_interval": row[5],
    }


def get_products_count() -> int:
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM products")
    count = cur.fetchone()[0]
    conn.close()
    return count

def save_price(product_id, price):
    conn = connect()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO price_history (product_id, price) VALUES (?, ?)",
        (product_id, price)
    )

    conn.commit()
    conn.close()

def get_latest_price(product_id):
    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT price, timestamp
        FROM price_history
        WHERE product_id = ? AND price IS NOT NULL
        ORDER BY timestamp DESC
        LIMIT 1
        """,
        (product_id,)
    )

    row = cur.fetchone()
    conn.close()

    return row


def get_latest_check(product_id):
    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT price, timestamp
        FROM price_history
        WHERE product_id = ?
        ORDER BY timestamp DESC, id DESC
        LIMIT 1
        """,
        (product_id,)
    )

    row = cur.fetchone()
    conn.close()

    return row


def get_product_last_check_timestamp(product_id):
    row = get_latest_check(product_id)
    return row[1] if row else None


def get_price_history(product_id):
    conn = connect()
    cur = conn.cursor()

    cur.execute(
        "SELECT price, timestamp FROM price_history WHERE product_id = ? ORDER BY timestamp",
        (product_id,)
    )
    rows = cur.fetchall()

    conn.close()
    return rows


def get_last_check_timestamp():
    conn = connect()
    cur = conn.cursor()

    cur.execute(
        "SELECT timestamp FROM price_history ORDER BY timestamp DESC LIMIT 1"
    )
    row = cur.fetchone()
    conn.close()

    return row[0] if row else None


def delete_product(product_id):
    conn = connect()
    cur = conn.cursor()

    cur.execute("DELETE FROM price_history WHERE product_id = ?", (product_id,))
    cur.execute("DELETE FROM products WHERE id = ?", (product_id,))

    conn.commit()
    conn.close()


def _ensure_settings_table(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)


def get_settings():
    conn = connect()
    cur = conn.cursor()
    _ensure_settings_table(cur)
    cur.execute("SELECT key, value FROM settings")
    rows = dict(cur.fetchall())
    conn.close()

    merged = {**DEFAULT_SETTINGS, **rows}
    if merged["currency"] not in CURRENCIES:
        merged["currency"] = DEFAULT_SETTINGS["currency"]
    return {
        "auto_check_enabled": merged["auto_check_enabled"] == "1",
        "check_interval": int(merged["check_interval"]) if str(merged["check_interval"]).isdigit() else 60,
        "currency": merged["currency"],
        "convert_currency": merged["convert_currency"] == "1",
    }


def save_settings(auto_check_enabled: bool, check_interval: int, currency: str, convert_currency: bool):
    if currency not in CURRENCIES:
        currency = DEFAULT_SETTINGS["currency"]

    values = {
        "auto_check_enabled": "1" if auto_check_enabled else "0",
        "check_interval": str(check_interval),
        "currency": currency,
        "convert_currency": "1" if convert_currency else "0",
    }

    conn = connect()
    cur = conn.cursor()
    _ensure_settings_table(cur)
    for k, v in values.items():
        cur.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (k, v)
        )
    conn.commit()
    conn.close()


def reset_settings():
    save_settings(
        auto_check_enabled=DEFAULT_SETTINGS["auto_check_enabled"] == "1",
        check_interval=int(DEFAULT_SETTINGS["check_interval"]),
        currency=DEFAULT_SETTINGS["currency"],
        convert_currency=DEFAULT_SETTINGS["convert_currency"] == "1",
    )


def get_currency_symbol() -> str:
    code = get_settings()["currency"]
    return CURRENCIES.get(code, CURRENCIES["EUR"])["symbol"]
