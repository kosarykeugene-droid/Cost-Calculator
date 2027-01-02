import json
import re
import urllib.request
from datetime import datetime, timezone

UPG_URL = "https://upg.ua/cini-na-palne/"
UKRNAFTA_URL = "https://index.minfin.com.ua/ua/markets/fuel/tm/ukrnafta/"
TARGET_REGION = "Львівська"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "uk-UA,uk;q=0.9",
}

def fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def fetch_upg():
    html = fetch_html(UPG_URL)
    objects = re.findall(
        r'\{"RegionID":\d+,"RegionName":"[^"]+","AveragePrice":"[0-9.]+","FuelTypeId":\d+,"Title":"[^"]+"\}',
        html
    )
    if not objects:
        raise ValueError("UPG: не знайдено JSON-об'єктів з цінами")

    petrol = None
    gas = None
    for raw_obj in objects:
        item = json.loads(raw_obj)
        region = item.get("RegionName", "")
        title = item.get("Title", "")
        fuel_id = item.get("FuelTypeId")
        price = float(item["AveragePrice"])

        if TARGET_REGION.lower() in region.lower():
            if title == "A-95" or fuel_id == 2:
                petrol = price
            elif title == "Газ" or fuel_id == 4:
                gas = price

    if petrol is None or gas is None:
        raise ValueError(f"UPG: не знайдено ціни для '{TARGET_REGION}' (A-95: {petrol}, Газ: {gas})")

    return {
        "petrol": petrol,
        "gas": gas,
        "source": f"UPG ({TARGET_REGION} обл.)"
    }

def parse_minfin_row_price(html: str, label_patterns: list[str]):
    clean_html = (
        html.replace("&nbsp;", " ")
        .replace("&shy;", "")
        .replace("\xad", "")
    )
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", clean_html, re.IGNORECASE | re.DOTALL)
    for row in rows:
        row_text = re.sub(r"<[^>]+>", " ", row)
        row_text = re.sub(r"\s+", " ", row_text).strip()
        for pattern in label_patterns:
            if re.search(pattern, row_text, re.IGNORECASE):
                price_match = re.search(r"(\d{2,3}[.,]\d{2})", row_text)
                if price_match:
                    return float(price_match.group(1).replace(",", "."))
    return None

def fetch_ukrnafta():
    html = fetch_html(UKRNAFTA_URL)
    petrol = parse_minfin_row_price(html, [
        r"Бензин\s+А-95(?!\s*(?:\+|преміум|премиум|Energy|Енерджі))",
    ])
    gas = parse_minfin_row_price(html, [
        r"Газ\s+автомобільний",
        r"Газ\s+автомобильный",
    ])

    if petrol is None or gas is None:
        raise ValueError(f"UKRNAFTA: не вдалося розпарсити ціни (А-95: {petrol}, Газ: {gas})")

    return {
        "petrol": petrol,
        "gas": gas,
        "source": "UKRNAFTA (Мінфін)"
    }

def main():
    updated_at = datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC")
    data = {
        "updated_at": updated_at,
        "upg": fetch_upg(),
        "ukrnafta": fetch_ukrnafta(),
    }

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"UPG: A-95={data['upg']['petrol']}, Газ={data['upg']['gas']}")
    print(f"UKRNAFTA: A-95={data['ukrnafta']['petrol']}, Газ={data['ukrnafta']['gas']}")

if __name__ == "__main__":
    main()
