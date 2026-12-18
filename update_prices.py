import json
import re
import urllib.request
from datetime import datetime, timezone

URL = "https://upg.ua/cini-na-palne/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "uk-UA,uk;q=0.9",
}

def main():
    req = urllib.request.Request(URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read().decode("utf-8", errors="ignore")

    clean_html = html.replace("&nbsp;", " ").replace("&shy;", "").replace("\xad", "")

    # 1. Виводимо в лог контекст навколо A-95 та Газ, щоб побачити точну структуру
    print("=== ДІАГНОСТИКА A-95 ===")
    for i, m in enumerate(re.finditer(r"[AА]-95", clean_html, re.IGNORECASE)):
        snippet = clean_html[max(0, m.start() - 100):m.end() + 150].replace("\n", " ")
        print(f"[{i}] {snippet}")
        if i >= 4:
            break

    print("=== ДІАГНОСТИКА ГАЗ ===")
    for i, m in enumerate(re.finditer(r"\bГаз\b", clean_html, re.IGNORECASE)):
        snippet = clean_html[max(0, m.start() - 100):m.end() + 150].replace("\n", " ")
        print(f"[{i}] {snippet}")
        if i >= 4:
            break

    # 2. Пошук строго по JSON-даних, якщо сайт передає їх у скрипті
    prices_match = re.findall(r'"(?:a95|A-95|gas|lpg)"[^}]{0,120}', clean_html, re.IGNORECASE)
    if prices_match:
        print("=== ЗНАЙДЕНО JSON-ФРАГМЕНТИ ===")
        for item in prices_match[:5]:
            print(item)

    raise RuntimeError("Діагностика завершена. Скопіюйте вивід вище в чат для точного налаштування парсера.")

if __name__ == "__main__":
    main()
