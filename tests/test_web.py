import pytest
from starlette.requests import Request

from src.database import db
from src.web.main import app
from src.web.routes import add_product, dashboard, product_detail, products, settings


@pytest.fixture()
def seeded_db(tmp_path, monkeypatch):
    test_db = tmp_path / "test_web.db"
    monkeypatch.setattr(db, "DB_NAME", test_db)
    db.init_db()
    pid = db.add_product("Test Item", "https://example.com/item", ".price", 100.0, check_interval=60)
    db.save_price(pid, 90.0)
    return pid


def _make_request(path: str) -> Request:
    scope = {
        "type": "http",
        "method": "GET",
        "path": path,
        "headers": [],
        "query_string": b"",
        "app": app,
        "scheme": "http",
        "server": ("127.0.0.1", 8000),
    }
    return Request(scope)


def test_pages_render_ok(seeded_db):
    assert dashboard.home(_make_request("/")).status_code == 200
    assert products.products(_make_request("/products")).status_code == 200
    assert add_product.add_product(_make_request("/add-product")).status_code == 200
    assert settings.settings(_make_request("/settings")).status_code == 200
    assert product_detail.product_detail(_make_request(f"/product/{seeded_db}"), seeded_db).status_code == 200
