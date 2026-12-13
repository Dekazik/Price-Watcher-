from unittest.mock import MagicMock

from src.scraper.universal import get_price


def test_parses_standard_euro_price(monkeypatch):
    mock_resp = MagicMock()
    mock_resp.text = "<html><body><span class='price'>€289.00</span></body></html>"
    monkeypatch.setattr("src.scraper.universal.requests.get", lambda *args, **kwargs: mock_resp)

    assert get_price("https://example.com", ".price") == 289.0


def test_parses_slovak_price_with_label_and_nbsp(monkeypatch):
    mock_resp = MagicMock()
    mock_resp.text = (
        "<html><body><div class='actual'>"
        "<span class='sr-only'>Cena s DPH:</span>799,90\xa0€"
        "</div></body></html>"
    )
    monkeypatch.setattr("src.scraper.universal.requests.get", lambda *args, **kwargs: mock_resp)

    assert get_price("https://example.com", ".actual") == 799.9


def test_returns_none_when_selector_missing(monkeypatch):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.text = "<html><body><p>No price</p></body></html>"
    monkeypatch.setattr("src.scraper.universal.requests.get", lambda *args, **kwargs: mock_resp)

    assert get_price("https://example.com", ".price") is None
