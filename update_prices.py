import json
import re
import urllib.request
from datetime import datetime, timezone

URL = "https://upg.ua/cini-na-palne/"
TARGET_REGION = "Львівська"  # За потреби змініть, наприклад, на "Київська"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "uk-UA,uk;q=0.9",
}

def main():
    req = urllib.request.Request(URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read().decode("utf-8", errors="ignore")

    # Знаходимо всі JSON-об'єкти з цінами по областях
    objects = re.findall(
        r'\{"RegionID":\d+,"RegionName":"[^"]+","AveragePrice":"[0-9.]+","FuelTypeId":\d+,"Title":"[^"]+"\}',
        html
    )

    if not objects:
        raise ValueError("Не знайдено JSON-об'єктів з цінами на сторінці upg.ua")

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
        available_regions = sorted({json.loads(o)["RegionName"] for o in objects})
        raise ValueError(
            f"Не знайдено ціни для області '{TARGET_REGION}' "
            f"(A-95: {petrol}, Газ: {gas}). Доступні області: {', '.join(available_regions)}"
        )

    data = {
        "petrol": petrol,
        "gas": gas,
        "source": f"UPG ({TARGET_REGION} обл.)",
        "updated_at": datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC"),
    }

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Успішно оновлено ({TARGET_REGION}): A-95 = {petrol}, Газ = {gas}")

if __name__ == "__main__":
    main()
