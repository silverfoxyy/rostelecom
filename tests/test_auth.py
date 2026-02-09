import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from pages.auth_page import RTAuthPage
from selenium.webdriver.common.by import By

@pytest.fixture(scope="function")
def web_browser():
    from selenium.webdriver.chrome.options import Options

    chrome_options = Options()
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.maximize_window()

    yield driver
    driver.quit()


def test_auth_page_default_tab_is_phone(web_browser):
    """ TK-01: По умолчанию выбран таб «Телефон» """
    page = RTAuthPage(web_browser)
    assert page.get_active_tab_text() == "Телефон"


def test_auto_tab_change_to_email(web_browser):
    """ TK-02: Автоматическое переключение таба на «Почта» при вводе почты """
    page = RTAuthPage(web_browser)
    page.enter_username("test@mail.ru")
    page.find_element(page.password).click()

    assert page.get_active_tab_text() == "Почта"


def test_auth_invalid_credentials_error_text(web_browser):
    """ TK-03: Появление ошибки при неверной связке логин/пароль """
    page = RTAuthPage(web_browser)
    page.enter_username("79001112233")
    page.enter_password("wrong_password")
    page.find_element(page.login_btn).click()

    error_msg = page.find_element((By.ID, 'form-error-message'))
    valid_errors = ["Неверный логин или пароль", "Неверно введен текст с картинки"]
    assert error_msg.text in valid_errors


def test_forgot_password_link_color_change(web_browser):
    """ TK-04: Проверка, что ссылка «Забыл пароль» оранжевая после ошибки """
    page = RTAuthPage(web_browser)
    page.enter_username("79001112233")
    page.enter_password("wrong_password")
    page.find_element(page.login_btn).click()

    forgot_link = page.find_element((By.ID, 'forgot_password'))
    color = forgot_link.value_of_css_property("color")
    assert "255, 79, 18" in color


def test_registration_link_leads_to_reg_form(web_browser):
    """ TK-05: Кликабельность ссылки «Зарегистрироваться» """
    page = RTAuthPage(web_browser)
    page.find_element((By.ID, 'kc-register')).click()

    assert "registration" in web_browser.current_url


@pytest.mark.parametrize("invalid_pass, expected_error", [
    # 1. Слишком короткий
    ("123", "Длина пароля должна быть не менее 8 символов"),
    # 2. Только строчные
    ("password", "Пароль должен содержать хотя бы 1 спецсимвол или хотя бы одну цифру"),
    # 3. Кириллица
    ("ПАРОЛЬ123", "Пароль должен содержать только латинские буквы"),
    # 4. Цифры + заглавная
    ("1234567A", "Пароль должен содержать хотя бы одну строчную букву"),
    # 5. Только буквы (заглавные и строчные)
    ("Password", "Пароль должен содержать хотя бы 1 спецсимвол или хотя бы одну цифру")
])
def test_password_validation_errors(web_browser, invalid_pass, expected_error):
    """ Проверка сообщений об ошибках при нарушении правил пароля в регистрации """
    page = RTAuthPage(web_browser)
    page.find_element((By.ID, 'kc-register')).click()

    pass_field = page.find_element((By.ID, 'password'))
    pass_field.send_keys(invalid_pass)

    page.find_element((By.ID, 'password-confirm')).click()

    error_hint = page.find_element((By.CLASS_NAME, 'rt-input-container__meta--error'))
    assert error_hint.text == expected_error


def test_tab_ls_activation(web_browser):
    """ TK-11: Проверка ручного переключения на таб «Лицевой счёт» """
    page = RTAuthPage(web_browser)
    page.find_element(page.tab_ls).click()
    assert page.get_active_tab_text() == "Лицевой счёт"


def test_login_tab_activation(web_browser):
    """ TK-12: Проверка ручного переключения на таб «Логин» """
    page = RTAuthPage(web_browser)
    page.find_element(page.tab_login).click()
    assert page.get_active_tab_text() == "Логин"


def test_forgot_password_page_open(web_browser):
    """ TK-13: Переход на страницу восстановления пароля """
    page = RTAuthPage(web_browser)
    page.find_element(page.forgot_link).click()
    header = page.find_element((By.TAG_NAME, 'h1'))
    assert header.text == "Восстановление пароля"


def test_empty_fields_login_attempt(web_browser):
    """ TK-14: Попытка входа с пустыми полями (проверка появления подсказки) """
    page = RTAuthPage(web_browser)
    page.find_element(page.login_btn).click()
    error = page.find_element((By.CLASS_NAME, 'rt-input-container__meta--error'))
    assert error.is_displayed()


def test_footer_links_present(web_browser):
    """ TK-15: Проверка наличия ссылки на политику конфиденциальности в футере """
    page = RTAuthPage(web_browser)
    policy_link = page.find_element((By.LINK_TEXT, "Политикой конфиденциальности"))
    assert policy_link.is_enabled()


def test_social_icons_present(web_browser):
    """ TK-16: Проверка наличия иконок входа через соцсети (надежный поиск) """
    page = RTAuthPage(web_browser)

    social_ids = ['oidc_tinkoff', 'oidc_ya', 'oidc_vk', 'oidc_mail', 'oidc_ok']
    found_icons = []

    for s_id in social_ids:
        try:
            icon = page.find_element((By.ID, s_id), time=2)
            if icon.is_displayed():
                found_icons.append(s_id)
        except:
            continue

    print(f"\nНайдено соцсетей: {len(found_icons)} ({', '.join(found_icons)})")

    assert len(found_icons) > 0, "На странице не найдено ни одной иконки соцсетей"

def test_right_block_slogan(web_browser):
    """ TK-17: Проверка наличия слогана """
    page = RTAuthPage(web_browser)
    slogan = page.find_element(page.slogan)
    assert "Личный кабинет" in slogan.text or "Ростелеком ID" in slogan.text

def test_logo_is_present(web_browser):
    """ TK-18: Наличие логотипа Ростелекома на странице """
    page = RTAuthPage(web_browser)
    assert page.find_element(page.logo).is_displayed()

def test_agreement_link_in_registration(web_browser):
    """ TK-19: Проверка ссылки на пользовательское соглашение в регистрации """
    page = RTAuthPage(web_browser)
    page.find_element((By.ID, 'kc-register')).click()
    link = page.find_element((By.LINK_TEXT, "пользовательского соглашения"))
    assert link.is_enabled()


def test_ls_input_placeholder(web_browser):
    """ TK-20: Проверка подсказки (placeholder) при выборе Лицевого счета """
    page = RTAuthPage(web_browser)
    page.find_element(page.tab_ls).click()
    placeholder_element = page.find_element((By.CSS_SELECTOR, '.rt-input__placeholder'))
    assert "Лицевой счёт" in placeholder_element.text
