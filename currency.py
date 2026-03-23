import requests
import json

FAVORITE_CURRENCIES = ["USD", "EUR", "GBP", "RUB"]


def get_currency_rate(currency_code: str) -> dict:  # возвращает dict, а не float
    URL = f"https://open.er-api.com/v6/latest/{currency_code}"  # f-строка + без пробелов

    response = requests.get(URL)
    if response.status_code != 200:
        print(f"Ошибка: {response.status_code}")
        return None

    data = response.json()
    return data


def save_to_file(data: dict):
    with open("currency_rate.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
    print(f"Данные сохранены в файл currency_rate.json")


if __name__ == "__main__":
    all_data = {}
    for currency in FAVORITE_CURRENCIES:
        rate = get_currency_rate(currency)
        all_data[currency] = rate

    save_to_file(all_data)


