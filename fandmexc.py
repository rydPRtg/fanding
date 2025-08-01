import tkinter as tk
import requests
from datetime import datetime, timezone

def get_all_funding_rates(pos_threshold, neg_threshold):
    url = "https://contract.mexc.com/api/v1/contract/funding_rate"

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        if data.get("success"):
            funding_data = data.get("data", [])
            significant_rates = []

            for item in funding_data:
                funding_rate = item.get("fundingRate")
                symbol = item.get("symbol")
                next_settle_time = item.get("nextSettleTime")

                if funding_rate is not None and next_settle_time is not None:
                    funding_rate_percent = float(funding_rate) * 100
                    if funding_rate_percent >= pos_threshold or funding_rate_percent <= neg_threshold:
                        next_settle_time = datetime.fromtimestamp(next_settle_time / 1000, tz=timezone.utc)
                        current_time = datetime.now(timezone.utc)
                        time_until_settle = next_settle_time - current_time

                        total_seconds = int(time_until_settle.total_seconds())
                        hours, remainder = divmod(total_seconds, 3600)
                        minutes, seconds = divmod(remainder, 60)
                        time_until_settle_formatted = f"{hours:02}:{minutes:02}:{seconds:02}"

                        significant_rates.append((symbol, funding_rate_percent, time_until_settle_formatted))

            return significant_rates
        else:
            print(f"Ошибка API: {data.get('msg', 'Неизвестная ошибка')}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к API: {e}")
        return None

def start_analysis():
    try:
        pos_threshold = float(pos_entry.get())
        neg_threshold = -float(neg_entry.get())
    except ValueError:
        result_text.set("Пожалуйста, введите корректные числовые значения.")
        return

    significant_rates = get_all_funding_rates(pos_threshold, neg_threshold)

    if significant_rates:
        result = "\n".join([f"Символ: {symbol}, Ставка финансирования: {rate:.4f}%, Время до следующего фандинга: {time}" for symbol, rate, time in significant_rates])
        result_text.set(result)
    else:
        result_text.set("Не удалось получить информацию о финансировании.")

# Создание основного окна
root = tk.Tk()
root.title("Анализ ставок финансирования")

# Поля ввода для процентов
pos_frame = tk.Frame(root)
pos_frame.pack(pady=10)
pos_label = tk.Label(pos_frame, text="Положительный порог (%):")
pos_label.grid(row=0, column=0, padx=5)
pos_entry = tk.Entry(pos_frame)
pos_entry.grid(row=0, column=1, padx=5)
pos_entry.insert(0, "0.90")

neg_frame = tk.Frame(root)
neg_frame.pack(pady=10)
neg_label = tk.Label(neg_frame, text="Отрицательный порог (%):")
neg_label.grid(row=0, column=0, padx=5)
neg_entry = tk.Entry(neg_frame)
neg_entry.grid(row=0, column=1, padx=5)
neg_entry.insert(0, "0.90")

# Кнопка старта
start_button = tk.Button(root, text="Старт", command=start_analysis)
start_button.pack(pady=10)

# Поле для вывода результатов
result_text = tk.StringVar()
result_label = tk.Label(root, textvariable=result_text, justify=tk.LEFT, wraplength=400)
result_label.pack(pady=10)

root.mainloop()
