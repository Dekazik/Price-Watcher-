from datetime import datetime

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from src.database.db import (
    get_all_products,
    get_currency_symbol,
    get_last_check_timestamp,
    get_latest_check,
    get_latest_price,
)
from src.web.templating import templates
from src.web.utils.helpers import (
    calculate_progress,
    check_all_products_now,
    format_last_check,
    format_today_label,
    parse_dt,
    resolve_product_status,
)

router = APIRouter()


@router.get("/products")
def products(request: Request):
    now = datetime.now()
    today_label = format_today_label(now)
    last_ts = get_last_check_timestamp()
    last_check_time = format_last_check(parse_dt(last_ts), now) if last_ts else None

    products = get_all_products()

    for product in products:
        latest = get_latest_price(product["id"])
        latest_attempt = get_latest_check(product["id"])
        latest_attempt_price = latest_attempt[0] if latest_attempt else None

        if latest:
            current_price = latest[0]
            product["current_price"] = current_price
            progress, amount_to_go = calculate_progress(current_price, product["target_price"])
            product["progress"] = progress
            product["amount_to_go"] = amount_to_go
        else:
            current_price = None
            product["current_price"] = None
            product["progress"] = 0
            product["amount_to_go"] = None

        status_key, status_label = resolve_product_status(
            current_price,
            product["target_price"],
            latest_attempt_price,
        )
        product["status_key"] = status_key
        product["status_label"] = status_label

    return templates.TemplateResponse(
        request=request,
        name="products.html",
        context={
            "products": products,
            "today_label": today_label,
            "last_check_time": last_check_time,
            "currency_symbol": get_currency_symbol(),
        }
    )


@router.post("/check-now")
def check_now(redirect_to: str = Form("/")):
    check_all_products_now()
    target = redirect_to if redirect_to in {"/", "/products"} else "/"
    return RedirectResponse(target, status_code=303)
