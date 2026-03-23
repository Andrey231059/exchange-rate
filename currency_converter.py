#!/usr/bin/env python3
"""
Консольный интерфейс для определения курса валют.
Загружает данные из currency_rate.json и позволяет узнать курс любой валюты к другой.
"""

import json
from typing import Optional


def load_currency_data(filepath: str = "currency_rate.json") -> dict:
    """Загружает данные о валютах из JSON-файла."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def get_all_currencies(data: dict) -> list[str]:
    """Извлекает список всех доступных валют из данных."""
    # Все валюты находятся в секции rates любой базовой валюты
    first_base = next(iter(data.values()))
    return sorted(first_base["rates"].keys())


def find_rate(data: dict, from_currency: str, to_currency: str) -> Optional[float]:
    """
    Находит курс конвертации из одной валюты в другую.
    Пытается использовать прямую конвертацию, если её нет - вычисляет через USD.
    """
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()

    # Проверяем, есть ли базовая валюта в данных
    if from_currency in data:
        rates = data[from_currency]["rates"]
        if to_currency in rates:
            return rates[to_currency]

    # Пробуем найти через промежуточную валюту (USD)
    if "USD" in data:
        usd_rates = data["USD"]["rates"]
        if from_currency in usd_rates and to_currency in usd_rates:
            # Конвертация: from -> USD -> to
            from_to_usd = usd_rates[from_currency]  # 1 from = X USD
            usd_to = usd_rates[to_currency]  # 1 USD = Y to
            # Значит 1 from = (1/from_to_usd) * usd_to
            return usd_to / from_to_usd

    return None


def print_currency_list(currencies: list[str], columns: int = 4):
    """Выводит список валют в несколько колонок."""
    print("\nДоступные валюты:")
    print("-" * 60)
    
    # Группируем по 4 колонки
    for i in range(0, len(currencies), columns):
        row = currencies[i:i+columns]
        print("  ".join(f"{c:6}" for c in row))
    
    print("-" * 60)


def get_currency_input(prompt: str, valid_currencies: list[str]) -> str:
    """Получает от пользователя код валюты с валидацией."""
    while True:
        user_input = input(prompt).strip().upper()
        
        if not user_input:
            print("Ошибка: введите код валюты.")
            continue
            
        if user_input in valid_currencies:
            return user_input
        
        # Поиск по частичному совпадению
        matches = [c for c in valid_currencies if user_input in c]
        if len(matches) == 1:
            print(f"Автоматически выбрана валюта: {matches[0]}")
            return matches[0]
        elif len(matches) > 1:
            print(f"Найдено несколько совпадений: {', '.join(matches)}")
            print("Пожалуйста, введите точный код валюты.")
        else:
            print(f"Валюта '{user_input}' не найдена. Попробуйте снова.")


def main():
    print("=" * 60)
    print("  КОНВЕРТЕР ВАЛЮТ")
    print("  Определение курса любой валюты к любой другой")
    print("=" * 60)
    
    try:
        data = load_currency_data()
        currencies = get_all_currencies(data)
        
        print(f"\nЗагружено {len(currencies)} валют")
        
        while True:
            print_currency_list(currencies)
            
            # Выбор исходной валюты
            from_curr = get_currency_input("\nВведите исходную валюту (например, USD): ", currencies)
            
            # Выбор целевой валюты
            to_curr = get_currency_input("Введите целевую валюту (например, EUR): ", currencies)
            
            # Получение курса
            rate = find_rate(data, from_curr, to_curr)
            
            if rate is not None:
                print("\n" + "=" * 60)
                print(f"  Курс: 1 {from_curr} = {rate:.6f} {to_curr}")
                print("=" * 60)
                
                # Опционально: конвертация произвольной суммы
                try:
                    amount_input = input("\nВведите сумму для конвертации (или Enter для пропуска): ").strip()
                    if amount_input:
                        amount = float(amount_input.replace(",", "."))
                        result = amount * rate
                        print(f"  {amount:.2f} {from_curr} = {result:.2f} {to_curr}")
                except ValueError:
                    pass
            else:
                print(f"\nНе удалось найти курс для {from_curr} -> {to_curr}")
            
            # Повтор или выход
            print()
            again = input("Хотите выполнить ещё один запрос? (да/нет): ").strip().lower()
            if again not in ("да", "yes", "y", "д", "lf"):
                print("\nДо свидания!")
                break
                
    except FileNotFoundError:
        print("Ошибка: файл currency_rate.json не найден!")
    except json.JSONDecodeError:
        print("Ошибка: не удалось прочитать JSON-файл!")
    except Exception as e:
        print(f"Произошла ошибка: {e}")


if __name__ == "__main__":
    main()
