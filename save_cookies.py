"""Сохранить localStorage авторизованного врача в localstorage.json.

Запуск: python save_cookies.py — откроется браузер, войди вручную за 60 секунд.
"""

import time
from pathlib import Path

from selenium import webdriver

from utils.config import Urls

URL = Urls.BASE_URL
OUTPUT_FILE = Path(__file__).resolve().parent / "localstorage.json"

def main():
    driver = webdriver.Chrome()
    try:
        driver.get(URL)
        print("Открылся браузер. Пройди онбординг или авторизацию вручную (у тебя 60 секунд)...")
        for remaining in range(60, 0, -1):
            print(f"Ожидание: {remaining} сек...", end="\r", flush=True)
            time.sleep(1)
        print()

        # Получаем localStorage из браузера
        local_storage_data = driver.execute_script(
            "return JSON.stringify(window.localStorage);"
        )

        # Сохраняем в файл
        OUTPUT_FILE.write_text(local_storage_data, encoding="utf-8")

        print("✅ localStorage сохранён в localstorage.json")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()