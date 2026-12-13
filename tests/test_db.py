import pytest

from src.database import db


@pytest.fixture()
def temp_db(tmp_path, monkeypatch):
    test_db = tmp_path / "test_price_watcher.db"
    monkeypatch.setattr(db, "DB_NAME", test_db)
    db.init_db()
    return test_db


def test_product_crud_and_price_history(temp_db):
    pid = db.add_product("Test Phone", "https://example.com/p", ".price", 500.0, check_interval=30)
    product = db.get_product(pid)
    assert product is not None
    assert product["name"] == "Test Phone"
    assert product["check_interval"] == 30

    db.save_price(pid, 480.0)
    latest = db.get_latest_price(pid)
    assert latest[0] == 480.0

    db.delete_product(pid)
    assert db.get_product(pid) is None


def test_settings_save_and_reset(temp_db):
    db.save_settings(False, 15, "UAH", False)
    s = db.get_settings()
    assert s["auto_check_enabled"] is False
    assert s["check_interval"] == 15
    assert s["currency"] == "UAH"
    assert db.get_currency_symbol() == "₴"

    db.reset_settings()
    s_default = db.get_settings()
    assert s_default["auto_check_enabled"] is True
    assert s_default["currency"] == "EUR"
