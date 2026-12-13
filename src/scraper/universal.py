
import re
import requests
from bs4 import BeautifulSoup


def get_price(url, selector):
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    tag = soup.select_one(selector)

    if not tag:
        print("Element not found:", selector)
        print("Page status:", response.status_code)
        return None

    text = tag.get_text(" ", strip=True)
    match = re.search(r"\d+(?:[\s\xa0.,]\d+)*", text)
    if not match:
        print("Failed to convert price:", text)
        return None

    cleaned = (
        match.group(0)
        .replace("\xa0", "")
        .replace(" ", "")
    )

    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")

    try:
        return float(cleaned)
    except ValueError:
        print("Failed to convert price:", text)
        return None
