import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import requests
from datetime import datetime

class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.geometry("800x600")

        # API ключ (замените на свой)
        self.api_key = "3118f988f653ea5d9a301c0f"  # Получите на exchangerate-api.com
        self.base_url = "https://api.exchangerate-api.com/v4/latest/"

        # История конвертаций
        self.history = []
        self.load_history()

        self.setup_ui()
        self.update_currencies()

    def setup_ui(self):
        """Настройка интерфейса"""
        # Фрейм для ввода данных
        input_frame = ttk.Frame(self.root)
        input_frame.pack(pady=20)

        # Поле выбора валюты «из»
        ttk.Label(input_frame, text="Из валюты:").grid(row=0, column=0, padx=5, sticky="w")
        self.from_currency = ttk.Combobox(input_frame, width=10)
        self.from_currency.grid(row=0, column=1, padx=5)

        # Поле выбора валюты «в»
        ttk.Label(input_frame, text="В валюту:").grid(row=0, column=2, padx=5, sticky="w")
        self.to_currency = ttk.Combobox(input_frame, width=10)
        self.to_currency.grid(row=0, column=3, padx=5)

        # Поле ввода суммы
        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=4, padx=5, sticky="w")
        self.amount_entry = ttk.Entry(input_frame, width=15)
        self.amount_entry.grid(row=0, column=5, padx=5)

        # Кнопка конвертации
        convert_button = ttk.Button(input_frame, text="Конвертировать", command=self.convert_currency)
        convert_button.grid(row=0, column=6, padx=10)

        # Метка для результата
        self.result_label = ttk.Label(self.root, text="Результат: ", font=("Arial", 12))
        self.result_label.pack(pady=10)

        # Таблица истории конвертаций
        columns = ("ID", "Дата", "Сумма", "Из валюты", "В валюту", "Результат")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)

        for col in columns:
            self.tree.heading(col, text=col)
            if col == "Дата":
                self.tree.column(col, width=120)
            elif col == "Сумма" or col == "Результат":
                self.tree.column(col, width=100)
            else:
                self.tree.column(col, width=80)

        self.tree.pack(padx=10, pady=10, fill="both", expand=True)

    def update_currencies(self):
        """Обновление списка валют"""
        try:
            response = requests.get(f"{self.base_url}USD")  # Базовый запрос для получения списка валют
            data = response.json()
            currencies = list(data["rates"].keys())
            self.from_currency["values"] = currencies
            self.to_currency["values"] = currencies
            # Устанавливаем значения по умолчанию
            self.from_currency.set("USD")
            self.to_currency.set("EUR")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить список валют: {e}")
            # В случае ошибки используем базовый набор валют
            default_currencies = ["USD", "EUR", "GBP", "JPY", "RUB", "CNY"]
            self.from_currency["values"] = default_currencies
            self.to_currency["values"] = default_currencies

    def validate_input(self, amount_str):
        """Проверка корректности ввода суммы"""
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом")
                return False, 0
            return True, amount
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный формат суммы")
            return False, 0

    def get_exchange_rate(self, from_curr, to_curr):
        """Получение курса обмена через API"""
        try:
            response = requests.get(f"{self.base_url}{from_curr}")
            data = response.json()
            rate = data["rates"][to_curr]
            return rate
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить курс обмена: {e}")
            return None

    def convert_currency(self):
        """Конвертация валюты"""
        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()
        amount_str = self.amount_entry.get().strip()

        if not from_curr or not to_curr:
            messagebox.showerror("Ошибка", "Выберите валюты для конвертации")
            return

        is_valid, amount = self.validate_input(amount_str)
        if not is_valid:
            return

        rate = self.get_exchange_rate(from_curr, to_curr)
        if rate is None:
            return

        result = amount * rate

        # Отображение результата
        self.result_label.config(text=f"Результат: {amount:.2f} {from_curr} = {result:.2f} {to_curr}")

        # Добавление в историю
        record = {
            "id": len(self.history) + 1,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "amount": amount,
            "from_currency": from_curr,
            "to_currency": to_curr,
            "result": result
        }
        self.history.append(record)
        self.save_history()
        self.refresh_table()

    def refresh_table(self):
        """Обновление таблицы с историей конвертаций"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in self.history:
            self.tree.insert("", "end", values=(
                record["id"],
                record["date"],
                f"{record['amount']:.2f}",
                record["from_currency"],
                record["to_currency"],
                f"{record['result']:.2f}"
            ))

    def save_history(self):
        """Сохранение истории в JSON-файл"""
        try:
            with open("conversion_history.json", "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка сохранения истории: {e}")

    def load_history(self):
        """Загрузка истории из JSON-файла"""
        if os.path.exists("conversion_history.json"):
            try:
                with open("conversion_history.json", "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка загрузки истории: {e}")
                self.history = []
        else:
            self.history = []

# Запуск приложения
if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()
