# in_touch

UI-тесты для приложения INtouch (Selenium + pytest). Проект организован по паттерну **Page Object**: тесты описывают сценарии, а взаимодействие с UI вынесено в классы страниц.

## Структура проекта

- **`pages/`** — Page Object классы:
  - `base_page.py` — базовый класс с общими методами (клик, ввод, ожидания, навигация).
  - `login_page.py` — страница логина.
  - `doctor/` — сценарии врача:
    - `clients_page.py` — раздел клиентов (добавление, редактирование, удаление).
    - `add_assignment_page.py` — форма создания/редактирования задания и список заданий (My Tasks).
    - `share_assignment_page.py` — шаринг заданий клиенту.
    - `onboarding_page.py` — онбординг (приветствие, Add Assignment, Clients, Client Profile).
- **`locators/`** — селекторы элементов (используются только в Page Object).
- **`tests/`** — тесты (используют Page Object и данные из `data/`).
- **`data/`** — тестовые тексты и константы.
- **`utils/`** — конфиг (URL), учётные данные.

## Установка

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Chromedriver скачивается автоматически (Selenium Manager), отдельно ставить не нужно.

## Запуск тестов

```bash
pytest -v                              # все тесты (testpaths задан в pytest.ini)
pytest tests/test_login.py -v          # отдельный файл
HEADLESS=1 pytest                      # без окна браузера
```

### Настройки через переменные окружения

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `INTOUCH_BASE_URL` | адрес стенда | `https://test24.intouch.care` |
| `INTOUCH_DOCTOR_EMAIL` / `INTOUCH_DOCTOR_PASSWORD` | учётка врача | заглушки |
| `INTOUCH_CLIENT_EMAIL` / `INTOUCH_CLIENT_PASSWORD` | учётка клиента | заглушки |
| `HEADLESS` | `1` — запуск без окна браузера | выключено |
| `INTOUCH_SKIP_HEALTHCHECK` | `1` — не проверять доступность стенда перед запуском | выключено |

Перед запуском проверяется, отвечает ли стенд: если он недоступен, pytest сразу завершится с понятным сообщением, а не будет падать в каждом тесте по таймауту.

При падении теста скриншот сохраняется в `screenshots/<имя_теста>.png`.

Для части тестов нужен предзаполненный `localstorage.json` (фикстура `driver_with_storage`). Создать его можно скриптом `python save_cookies.py`.

### Порядок тестов заданий

`test_create_homework` → `test_edit_homework` → `test_delete_homework` зависят друг от друга: удаление ищет задание, созданное первым тестом (по началу заголовка, поэтому работает и после редактирования).

## Пример использования Page Object в тесте

```python
def test_login_valid(self, login_page: LoginPage):
    login_page.open_login()
    login_page.login_as_doctor()
    login_page.expect_success_login()
    assert "/assignments" in login_page.get_current_url()
```

```python
def test_invite_client(self, doctor_clients_page: DoctorClientsPage):
    doctor_clients_page.open_clients_page()
    doctor_clients_page.create_client(
        ClientsPagetexts.FIRST_NAME_TEXT,
        ClientsPagetexts.EMAIL_TEXT,
    )
    doctor_clients_page.expect_on_clients_page()
```

## Добавление новых тестов

1. Если новая страница или поток — добавить класс в `pages/` (наследование от `BasePage`), методы для действий и проверок, локаторы в `locators/` при необходимости.
2. В `conftest.py` при необходимости добавить фикстуру, возвращающую нужный Page Object (например, `add_assignment_page(driver_with_storage)`).
3. В тесте использовать только методы Page Object и данные из `data/`, без прямых вызовов `driver.find_element` и `WebDriverWait`.
