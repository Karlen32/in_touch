import json
import os
import ssl
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

from helpers.generators import make_png
from pages.doctor.add_assignment_page import AddAssignmentPage
from pages.doctor.clients_page import DoctorClientsPage
from pages.doctor.share_assignment_page import ShareAssignmentPage
from pages.login_page import LoginPage
from utils.config import Doctor, Urls

PROJECT_ROOT = Path(__file__).resolve().parent
LOCALSTORAGE_FILE = PROJECT_ROOT / "localstorage.json"
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"


# --------------------------------------------------------------------------- #
# Проверка доступности стенда: если сайт лежит, не гоняем весь набор впустую.
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="session", autouse=True)
def ensure_site_available():
    if os.getenv("INTOUCH_SKIP_HEALTHCHECK"):
        return
    try:
        urllib.request.urlopen(Urls.BASE_URL, timeout=10)
    except urllib.error.HTTPError:
        # Сервер ответил (пусть и ошибкой) — значит, он жив.
        return
    except (urllib.error.URLError, ssl.SSLError, TimeoutError, OSError) as exc:
        pytest.exit(f"Стенд {Urls.BASE_URL} недоступен: {exc}", returncode=3)


# --------------------------------------------------------------------------- #
# Браузер
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="function")
def driver():
    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS", "").lower() in ("1", "true", "yes"):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")

    # Selenium >= 4.6 сам скачивает chromedriver (Selenium Manager) — webdriver_manager не нужен.
    driver = webdriver.Chrome(options=options)
    # Неявное ожидание не используем: оно конфликтует с явными WebDriverWait
    # (особенно с ожиданием исчезновения элементов) и замедляет тесты.
    yield driver
    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Скриншот при падении теста — сохраняется в screenshots/."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            SCREENSHOTS_DIR.mkdir(exist_ok=True)
            drv.save_screenshot(str(SCREENSHOTS_DIR / f"{item.name}.png"))


# --------------------------------------------------------------------------- #
# Авторизация
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="function")
def driver_with_storage(driver):
    """Авторизованный врач через сохранённый localStorage (см. save_cookies.py)."""
    if not LOCALSTORAGE_FILE.exists():
        pytest.skip("localstorage.json не найден — сначала запусти save_cookies.py")

    localstorage_data = json.loads(LOCALSTORAGE_FILE.read_text(encoding="utf-8"))

    # localStorage привязан к origin, поэтому сначала открываем сайт.
    driver.get(Urls.BASE_URL)
    driver.execute_script("window.localStorage.clear();")
    for key, value in localstorage_data.items():
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        driver.execute_script("window.localStorage.setItem(arguments[0], arguments[1]);", key, value)

    driver.get(Doctor.HEAD_URL)
    return driver


@pytest.fixture
def login_without_onboarding(driver):
    """Авторизация врача с закрытием онбординга (ESC)."""
    page = LoginPage(driver)
    page.open_login()
    page.login_as_doctor()
    page.expect_success_login(timeout=10)

    ActionChains(driver).send_keys(Keys.ESCAPE).perform()
    page.expect_logout_button_clickable(timeout=10)
    return driver


@pytest.fixture()
def login_doctor(driver):
    page = LoginPage(driver)
    page.open_login()
    page.login_as_doctor()
    page.expect_success_login(timeout=10)
    return driver


@pytest.fixture()
def login_client(driver):
    page = LoginPage(driver)
    page.open_login()
    page.login_as_client()
    page.expect_success_login(timeout=10)
    return driver


# --------------------------------------------------------------------------- #
# Page Objects
# --------------------------------------------------------------------------- #
@pytest.fixture
def login_page(driver):
    """Page Object страницы логина."""
    return LoginPage(driver)


@pytest.fixture
def doctor_clients_page(driver_with_storage):
    """Page Object страницы клиентов врача (требует авторизованный driver)."""
    return DoctorClientsPage(driver_with_storage)


@pytest.fixture
def add_assignment_page(driver_with_storage):
    """Page Object формы создания/редактирования задания и списка заданий."""
    return AddAssignmentPage(driver_with_storage)


@pytest.fixture
def share_assignment_page(driver_with_storage):
    """Page Object сценариев шаринга заданий клиенту."""
    return ShareAssignmentPage(driver_with_storage)


# --------------------------------------------------------------------------- #
# Тестовые файлы
# --------------------------------------------------------------------------- #
@pytest.fixture
def test_image(tmp_path) -> str:
    """Картинка для загрузки в задание (создаётся во временной папке)."""
    return str(make_png(tmp_path / "image.png"))


@pytest.fixture
def test_image_edit(tmp_path) -> str:
    """Вторая картинка (другого цвета) — для сценария редактирования."""
    return str(make_png(tmp_path / "image_edit.png", color=(200, 120, 60)))
