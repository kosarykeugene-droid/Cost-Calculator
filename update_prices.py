import json
import re
import urllib.request
from datetime import datetime, timezone

URL = "https://index.minfin.com.ua/ua/markets/fuel/tm/upg/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def parse_price(html: str, label_patterns: list[str]):
    clean_html = (
        html.replace("&nbsp;", " ")
        .replace("&shy;", "")
        .replace("\xad", "")
    )
    for label_pattern in label_patterns:
        pattern = rf"{label_pattern}.*?<td[^>]*>\s*([0-9]+[.,][0-9]+)"
        match = re.search(pattern, clean_html, re.IGNORECASE | re.DOTALL)
        if match:
            return float(match.group(1).replace(",", "."))
    return None

def main():
    html = fetch_html(URL)

    petrol = parse_price(html, [
        r"Бензин\s+А-95(?!\+)",
    ])
    gas = parse_price(html, [
        r"Газ\s+автомобільний",
        r"Газ\s+автомобильный",
    ])

    if petrol is None or gas is None:
        raise ValueError(f"Не вдалося розпарсити ціни (А-95: {petrol}, Газ: {gas}).")

    data = {
        "petrol": petrol,
        "gas": gas,
        "source": "UPG (index.minfin.com.ua)",
        "updated_at": datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC")
    }

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Успішно оновлено: А-95 = {petrol}, Газ = {gas}")

if __name__ == "__main__":
    main()
