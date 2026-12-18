import json
import re
import urllib.request
from datetime import datetime, timezone

URL = "https://upg.ua/cini-na-palne/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "uk-UA,uk;q=0.9",
}

def fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def parse_price_near_label(html: str, label_pattern: str):
    # Шукаємо точну назву пального та найближчу ціну формату XX.XX або XX,XX у межах 250 символів
    # (не перестрибуючи далеко по сторінці)
    pattern = rf"{label_pattern}(?:(?!{label_pattern}).){{0,250}}?([0-9]{{2}}[.,][0-9]{{2}})"
    match = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
    if match:
        return float(match.group(1).replace(",", "."))
    return None

def main():
    html = fetch_html(URL)
    clean_html = html.replace("&nbsp;", " ").replace("&shy;", "").replace("\xad", "")

    # На upg.ua підписи можуть містити як латинську "A", так і кириличну "А"
    petrol = parse_price_near_label(clean_html, r">\s*[AА]-95\s*<")
    gas = parse_price_near_label(clean_html, r">\s*Газ\s*<")

    if petrol is None or gas is None:
        # Запасний варіант без жорстких меж тегів
        if petrol is None:
            petrol = parse_price_near_label(clean_html, r"\b[AА]-95\b(?!\+)")
        if gas is None:
            gas = parse_price_near_label(clean_html, r"\bГаз\b")

    if petrol is None or gas is None:
        print("Фрагменти з A-95:", re.findall(r".{0,40}[AА]-95.{0,80}", clean_html, re.IGNORECASE)[:5])
        print("Фрагменти з Газ:", re.findall(r".{0,40}Газ.{0,80}", clean_html, re.IGNORECASE)[:5])
        raise ValueError(f"Не вдалося розпарсити ціни з upg.ua (A-95: {petrol}, Газ: {gas}).")

    data = {
        "petrol": petrol,
        "gas": gas,
        "source": "UPG (upg.ua/cini-na-palne)",
        "updated_at": datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC"),
    }

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Успішно оновлено: A-95 = {petrol}, Газ = {gas}")

if __name__ == "__main__":
    main()
