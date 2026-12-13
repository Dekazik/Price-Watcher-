import os

from fastapi import APIRouter, Form, Request
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel

from src.database.db import (
    CURRENCIES,
    get_currency_symbol,
    get_settings,
    reset_settings,
    save_settings,
)
from src.web.templating import templates
from src.web.utils.helpers import (
    ALLOWED_INTERVALS,
    ENV_PATH,
    read_telegram_env,
    send_telegram_message,
)

router = APIRouter()


class TelegramTestRequest(BaseModel):
    token: str = ""
    chat_id: str = ""


def _write_telegram_env(token: str, chat_id: str) -> None:
    lines = []
    if ENV_PATH.exists():
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()

    updates = {
        "TELEGRAM_BOT_TOKEN": token,
        "TELEGRAM_CHAT_ID": chat_id,
    }
    seen = set()
    new_lines = []
    for line in lines:
        key = line.split("=", 1)[0].strip() if "=" in line else ""
        if key in updates:
            new_lines.append(f"{key}={updates[key]}")
            seen.add(key)
        else:
            new_lines.append(line)

    for key, val in updates.items():
        if key not in seen:
            new_lines.append(f"{key}={val}")

    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(new_lines) + "\n")

    os.environ["TELEGRAM_BOT_TOKEN"] = token
    os.environ["TELEGRAM_CHAT_ID"] = chat_id


@router.get("/settings")
def settings(request: Request):
    current = get_settings()
    token, chat_id = read_telegram_env()
    status_param = request.query_params.get("status")

    notice = None
    if status_param == "saved":
        notice = "Settings saved."
    elif status_param == "reset":
        notice = "Settings reset to defaults."

    return templates.TemplateResponse(
        request=request,
        name="settings.html",
        context={
            "settings": current,
            "currencies": CURRENCIES,
            "currency_symbol": get_currency_symbol(),
            "telegram_bot_token": token,
            "telegram_chat_id": chat_id,
            "notice": notice,
        },
    )


@router.post("/settings")
def update_settings(
    auto_check_enabled: str | None = Form(None),
    check_interval: int = Form(60),
    telegram_bot_token: str = Form(""),
    telegram_chat_id: str = Form(""),
    currency: str = Form("EUR"),
    convert_currency: str | None = Form(None),
):
    interval = check_interval if check_interval in ALLOWED_INTERVALS else 60
    save_settings(
        auto_check_enabled=auto_check_enabled is not None,
        check_interval=interval,
        currency=currency.strip().upper(),
        convert_currency=convert_currency is not None,
    )
    _write_telegram_env(telegram_bot_token.strip(), telegram_chat_id.strip())
    return RedirectResponse("/settings?status=saved", status_code=303)


@router.post("/settings/reset")
def restore_default_settings():
    reset_settings()
    return RedirectResponse("/settings?status=reset", status_code=303)


@router.post("/settings/test-telegram")
def test_telegram(payload: TelegramTestRequest):
    ok, message = send_telegram_message(
        payload.token.strip(),
        payload.chat_id.strip(),
        "✅ PriceWatcher: Telegram connected!",
    )
    return JSONResponse({"ok": ok, "message": message})
