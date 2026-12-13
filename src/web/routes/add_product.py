from fastapi import APIRouter, Form, Request
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel

from src.database.db import (
    add_product as db_add_product,
    get_currency_symbol,
    get_settings,
    save_price,
)
from src.scraper.universal import get_price
from src.web.templating import templates
from src.web.utils.helpers import ALLOWED_INTERVALS

router = APIRouter()


class PreviewPriceRequest(BaseModel):
    url: str
    selector: str


@router.get("/add-product")
def add_product(request: Request):
    default_interval = get_settings()["check_interval"]
    return templates.TemplateResponse(
        request=request,
        name="add-product.html",
        context={
            "form": {"check_interval": default_interval},
            "error": None,
            "default_interval": default_interval,
            "currency_symbol": get_currency_symbol(),
        },
    )


@router.post("/add-product")
def create_product(
    request: Request,
    url: str = Form(""),
    name: str = Form(""),
    selector: str = Form(""),
    target_price: str = Form(""),
    check_interval: int = Form(60),
):
    default_interval = get_settings()["check_interval"]
    clean_url = url.strip()
    clean_name = name.strip()
    clean_selector = selector.strip()
    clean_target = target_price.strip()
    parsed_interval = check_interval if check_interval in ALLOWED_INTERVALS else default_interval

    form_data = {
        "url": clean_url,
        "name": clean_name,
        "selector": clean_selector,
        "target_price": clean_target,
        "check_interval": parsed_interval,
    }

    error = None
    parsed_target = None

    if not clean_url or not clean_url.startswith(("http://", "https://")):
        error = "Please enter a valid product URL starting with http:// or https://."
    elif not clean_name:
        error = "Please enter a product name."
    elif not clean_selector:
        error = "Please enter a CSS selector for the price element."
    else:
        try:
            parsed_target = float(clean_target.replace(",", "."))
            if parsed_target <= 0:
                error = "Target price must be greater than 0."
        except ValueError:
            error = "Target price must be a valid number, e.g. 250.00."

    if error:
        return templates.TemplateResponse(
            request=request,
            name="add-product.html",
            context={
                "form": form_data,
                "error": error,
                "default_interval": default_interval,
                "currency_symbol": get_currency_symbol(),
            },
            status_code=400,
        )

    product_id = db_add_product(
        clean_name,
        clean_url,
        clean_selector,
        parsed_target,
        check_interval=parsed_interval,
    )

    try:
        initial_price = get_price(clean_url, clean_selector)
    except Exception:
        initial_price = None

    save_price(product_id, initial_price)

    return RedirectResponse(f"/product/{product_id}", status_code=303)


@router.post("/api/preview-price")
def preview_price(payload: PreviewPriceRequest):
    clean_url = payload.url.strip()
    clean_selector = payload.selector.strip()

    if not clean_url.startswith(("http://", "https://")) or not clean_selector:
        return JSONResponse({"price": None})

    try:
        price = get_price(clean_url, clean_selector)
    except Exception:
        price = None

    return JSONResponse({"price": price})
