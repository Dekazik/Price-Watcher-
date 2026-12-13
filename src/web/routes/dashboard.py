from datetime import datetime

from fastapi import APIRouter, Request

from src.database.db import get_all_products, get_price_history, get_currency_symbol
from src.web.templating import templates
from src.web.utils.helpers import (
    parse_dt,
    calculate_progress,
    extract_domain,
    format_relative_day,
    format_today_label,
    format_last_check,
)

router = APIRouter()

@router.get("/")
def home(request: Request):
    now = datetime.now()
    today_label = format_today_label(now)
    currency_symbol = get_currency_symbol()

    products = get_all_products()
    left_to_save = 0.0
    targets_reached = 0
    latest_global_dt = None

    recent_products = []
    events = []

    for product in products:
        pid = product["id"]
        target = product["target_price"]
        raw_history = get_price_history(pid)

        if raw_history:
            last_raw_dt = parse_dt(raw_history[-1][1])
            if last_raw_dt and (latest_global_dt is None or last_raw_dt > latest_global_dt):
                latest_global_dt = last_raw_dt

        valid_entries = [(p, ts, parse_dt(ts)) for p, ts in raw_history if p is not None]
        current_price = valid_entries[-1][0] if valid_entries else None
        first_dt = parse_dt(raw_history[0][1]) if raw_history else None

        progress, amount_to_go = calculate_progress(current_price, target)
        if amount_to_go is not None:
            left_to_save += amount_to_go
        if current_price is not None and target is not None and current_price <= target:
            targets_reached += 1

        recent_products.append({
            "id": pid,
            "name": product["name"],
            "domain": extract_domain(product["url"]),
            "added_label": format_relative_day(first_dt, now),
            "current_price": current_price,
            "target_price": target,
            "progress": progress,
            "amount_to_go": amount_to_go,
        })

        if valid_entries:
            first_price, first_ts, first_vdt = valid_entries[0]
            events.append({
                "sort_key": (first_ts, pid, 0),
                "product_id": pid,
                "type": "add",
                "title": product["name"],
                "meta": (
                    f"Added with a target of {currency_symbol}{target:.2f}"
                    if target is not None else f"First price {currency_symbol}{first_price:.2f}"
                ),
                "time": first_vdt.strftime("%H:%M") if first_vdt else "",
            })

            prev_price = first_price
            for idx, (price, ts, dt) in enumerate(valid_entries[1:], start=1):
                if price != prev_price:
                    if target is not None and price <= target and prev_price > target:
                        ev_type = "target"
                        meta = f"Reached your target of {currency_symbol}{target:.2f}, now {currency_symbol}{price:.2f}"
                    elif price < prev_price:
                        ev_type = "drop"
                        meta = f"Dropped from {currency_symbol}{prev_price:.2f} to {currency_symbol}{price:.2f}"
                    else:
                        ev_type = "rise"
                        meta = f"Rose from {currency_symbol}{prev_price:.2f} to {currency_symbol}{price:.2f}"

                    events.append({
                        "sort_key": (ts, pid, idx),
                        "product_id": pid,
                        "type": ev_type,
                        "title": product["name"],
                        "meta": meta,
                        "time": dt.strftime("%H:%M") if dt else "",
                    })
                    prev_price = price

    recent_products = list(reversed(recent_products))[:4]
    events.sort(key=lambda e: e["sort_key"], reverse=True)
    recent_events = events[:4]

    last_check_time = format_last_check(latest_global_dt, now)

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "today_label": today_label,
            "last_check_time": last_check_time,
            "tracked_count": len(products),
            "left_to_save": left_to_save,
            "targets_reached": targets_reached,
            "recent_products": recent_products,
            "recent_events": recent_events,
            "currency_symbol": currency_symbol,
        }
    )