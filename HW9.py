from datetime import date, datetime
import requests


class NbuRate:
    def __init__(
        self,
        nbu_rate: dict | None = None,
        r030: int = 0,
        txt: str = "",
        rate: float = 0.0,
        cc: str = "",
        exchangedate: str = "",
        special: str | None = None,
    ):
        if nbu_rate is not None:
            self.r030 = nbu_rate["r030"]
            self.txt = nbu_rate["txt"]
            self.rate = nbu_rate["rate"]
            self.cc = nbu_rate["cc"]
            self.exchangedate = nbu_rate["exchangedate"]
            self.special = nbu_rate.get("special")
        else:
            self.r030 = r030
            self.txt = txt
            self.rate = rate
            self.cc = cc
            self.exchangedate = exchangedate
            self.special = special

    def __str__(self):
        return f"{self.cc} ({self.txt}): {self.rate:.4f} UAH (на {self.exchangedate})"


def parse_past_date(raw: str) -> date | None:
    raw = raw.strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    return None


def main():
    today = date.today()
    while True:
        raw_date = input("Введіть дату з минулого (РРРР-ММ-ДД або ДД.ММ.РРРР): ")
        target_date = parse_past_date(raw_date)
        if target_date is None:
            print("Невірний формат дати. Спробуйте ще раз.")
            continue
        if target_date >= today:
            print(f"Дата має бути з минулого (раніше за {today}). Спробуйте ще раз.")
            continue
        break

    url = (
        "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange"
        f"?date={target_date.strftime('%Y%m%d')}&json"
    )
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as err:
        print(f"Помилка запиту до API НБУ: {err}")
        return

    if not isinstance(data, list) or not data:
        print("Дані про курси на вказану дату відсутні.")
        return

    rates = [NbuRate(item) for item in data]
    print(f"Завантажено {len(rates)} курсів на {target_date.strftime('%d.%m.%Y')}.")

    query = input("Введіть назву валюти або її код (наприклад, USD або долар): ").strip().lower()
    if not query:
        print("Пошуковий запит порожній.")
        return

    found = [
        r for r in rates
        if query in r.txt.lower() or query in r.cc.lower()
    ]

    if found:
        for r in found:
            print(r)
    else:
        print(f"Валюту за запитом '{query}' не знайдено.")


if __name__ == "__main__":
    main()
