import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os

# ====== Настройка ======
API_KEY = "3118f988f653ea5d9a301c0f"
API_URL = 'https://api.exchangerate-api.com/v4/latest/'  # Базовый URL для API

history_file = 'history.json'  # Файл для хранения истории
history = []

# ====== Загрузка истории ======
def load_history():
    if os.path.exists(history_file):
        with open(history_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

# ====== Сохранение истории ======
def save_history():
    with open(history_file, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=4)

# ====== Обновление таблицы истории ======
def fill_history():
    for item in history:
        history_tree.insert('', 'end', values=(item['from'], item['to'], item['amount'], item['result']))

# ====== Получить курс обмена ======
def get_rate(from_curr, to_curr):
    response = requests.get(API_URL + from_curr)
    if response.status_code != 200:
        raise Exception("Ошибка API при запросе курса")
    data = response.json()
    rate = data['rates'].get(to_curr)
    if rate is None:
        raise Exception("Недоступна валюта или ошибка API")
    return rate

# ====== Проверка правильности ввода суммы ======
def validate_input():
    try:
        amount = float(amount_entry.get().replace(',', '.'))
        if amount <= 0:
            raise ValueError
        return amount
    except ValueError:
        messagebox.showerror("Ошибка", "Пожалуйста, введите положительное число")
        return None

# ====== Выполнить конвертацию ======
def convert():
    from_curr = from_currency_cb.get()
    to_curr = to_currency_cb.get()
    amount = validate_input()
    if amount is None:
        return
    try:
        rate = get_rate(from_curr, to_curr)
        result = round(amount * rate, 4)
        messagebox.showinfo("Результат", f"{amount} {from_curr} = {result} {to_curr}")
        record = {'from': from_curr, 'to': to_curr, 'amount': amount, 'result': result}
        history.append(record)
        save_history()
        history_tree.insert('', 'end', values=(from_curr, to_curr, amount, result))
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))

# ====== Основное окно ======
root = tk.Tk()
root.title("Currency Converter")
root.geometry('500x400')

# Виды валют
currencies = ['USD', 'EUR', 'RUB', 'GBP', 'JPY']

# Комбо-боксы для выбора валют
from_currency_cb = ttk.Combobox(root, values=currencies, state='readonly')
to_currency_cb = ttk.Combobox(root, values=currencies, state='readonly')
from_currency_cb.current(0)
to_currency_cb.current(1)

# Поле для суммы
amount_entry = tk.Entry(root)
amount_entry.insert(0, "Введите сумму")

# Кнопка конвертации
convert_btn = tk.Button(root, text="Конвертировать", command=convert)

# Таблица истории
columns = ('from', 'to', 'amount', 'result')
history_tree = ttk.Treeview(root, columns=columns, show='headings')
for col in columns:
    history_tree.heading(col, text=col.capitalize())

# Расположение элементов
from_currency_cb.grid(row=0, column=0, padx=10, pady=10)
to_currency_cb.grid(row=0, column=1, padx=10, pady=10)
amount_entry.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky='ew')
convert_btn.grid(row=2, column=0, columnspan=2, padx=10, pady=10)
history_tree.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky='nsew')

# Настроить растяжение таблицы
root.grid_rowconfigure(3, weight=1)
root.grid_columnconfigure([0,1], weight=1)

# Загрузить историю при запуске
history = load_history()
fill_history()

# Запуск приложения
root.mainloop()
