import math
from datetime import datetime, timedelta

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from src.database.db import (
    delete_product,
    get_currency_symbol,
    get_latest_check,
    get_price_history,
    get_product,
    get_settings,
)
from src.web.templating import templates
from src.web.utils.helpers import (
    calculate_progress,
    check_product_now,
    format_interval_label,
    format_last_check,
    parse_dt,
    resolve_product_status,
)

router = APIRouter()


@router.get("/product/{product_id}")
def product_detail(request: Request, product_id: int):
    product = get_product(product_id)

    if product is None:
        return RedirectResponse("/products", status_code=303)

    app_settings = get_settings()
    check_interval_minutes = product.get("check_interval") or app_settings["check_interval"]
    currency_symbol = get_currency_symbol()
    interval_label = format_interval_label(check_interval_minutes)

    raw_history = get_price_history(product_id)
    target = product["target_price"]

    valid_entries = [(price, ts, parse_dt(ts)) for price, ts in raw_history if price is not None]

    now = datetime.now()
    current_price = valid_entries[-1][0] if valid_entries else None
    last_dt = parse_dt(raw_history[-1][1]) if raw_history else None
    latest_attempt = get_latest_check(product_id)
    latest_attempt_price = latest_attempt[0] if latest_attempt else None

    last_check_time = format_last_check(last_dt, now)
    next_check_in = None
    if last_dt:
        step = check_interval_minutes * 60
        if last_dt + timedelta(minutes=check_interval_minutes) > now:
            next_dt = last_dt + timedelta(minutes=check_interval_minutes)
        else:
            elapsed = (now - last_dt).total_seconds()
            steps = int(elapsed // step) + 1
            next_dt = last_dt + timedelta(seconds=steps * step)
        mins_left = max(1, math.ceil((next_dt - now).total_seconds() / 60))
        next_check_time = next_dt.strftime("%H:%M")
        next_check_in = f"in {mins_left} min"
    else:
        next_check_time = "—"

    progress, amount_to_go = calculate_progress(current_price, target)

    trend_pct = None
    trend_direction = "neutral"
    if len(valid_entries) >= 2 and current_price is not None:
        latest_dt = valid_entries[-1][2]
        baseline_price = valid_entries[0][0]
        if latest_dt is not None:
            cutoff = latest_dt - timedelta(days=30)
            for p_val, _, p_dt in valid_entries:
                if p_dt is not None and p_dt >= cutoff:
                    baseline_price = p_val
                    break
        if baseline_price and baseline_price > 0:
            delta = current_price - baseline_price
            if delta < 0:
                trend_direction = "down"
                trend_pct = abs(delta) / baseline_price * 100
            elif delta > 0:
                trend_direction = "up"
                trend_pct = abs(delta) / baseline_price * 100
            else:
                trend_pct = 0.0

    price_changes = []
    if valid_entries:
        first_price, first_ts, first_dt = valid_entries[0]
        price_changes.append({
            "date": first_dt.strftime("%d %b %Y, %H:%M") if first_dt else first_ts,
            "prev_price": None,
            "new_price": first_price,
            "diff": None,
            "pct": None,
            "is_first": True,
        })
        prev_price = first_price
        for price, ts, dt in valid_entries[1:]:
            if price != prev_price:
                diff = price - prev_price
                pct = (abs(diff) / prev_price * 100) if prev_price > 0 else 0.0
                price_changes.append({
                    "date": dt.strftime("%d %b %Y, %H:%M") if dt else ts,
                    "prev_price": prev_price,
                    "new_price": price,
                    "diff": diff,
                    "pct": pct,
                    "is_first": False,
                })
                prev_price = price

    price_changes.reverse()
    changes_count = max(0, len(price_changes) - 1)
    first_date_label = (
        valid_entries[0][2].strftime("%d %B").lstrip("0")
        if valid_entries and valid_entries[0][2]
        else None
    )

    status_key, status_label = resolve_product_status(
        current_price,
        target,
        latest_attempt_price,
    )

    return templates.TemplateResponse(
        request=request,
        name="product.html",
        context={
            "product": product,
            "current_price": current_price,
            "progress": progress,
            "amount_to_go": amount_to_go,
            "trend_pct": trend_pct,
            "trend_direction": trend_direction,
            "last_check_time": last_check_time,
            "next_check_time": next_check_time,
            "next_check_in": next_check_in,
            "check_interval_minutes": check_interval_minutes,
            "interval_label": interval_label,
            "currency_symbol": currency_symbol,
            "price_changes": price_changes,
            "changes_count": changes_count,
            "first_date_label": first_date_label,
            "status_key": status_key,
            "status_label": status_label,
        }
    )


@router.post("/product/{product_id}/check-now")
def check_single_product(product_id: int):
    check_product_now(product_id)
    return RedirectResponse(f"/product/{product_id}", status_code=303)


@router.post("/product/{product_id}/delete")
def remove_product(product_id: int):
    delete_product(product_id)
    return RedirectResponse("/products", status_code=303)
