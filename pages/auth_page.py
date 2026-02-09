from pages.base_page import BasePage
from selenium.webdriver.common.by import By


class RTAuthPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)
        self.driver.get("https://b2c.passport.rt.ru")

        self.username = (By.ID, 'username')
        self.password = (By.ID, 'password')
        self.login_btn = (By.ID, 'kc-login')

        self.tab_phone = (By.ID, 't-btn-tab-phone')
        self.tab_email = (By.ID, 't-btn-tab-mail')
        self.tab_login = (By.ID, 't-btn-tab-login')
        self.tab_ls = (By.ID, 't-btn-tab-ls')

        self.active_tab = (By.CSS_SELECTOR, '.rt-tab--active')

        self.forgot_link = (By.ID, 'forgot_password')
        self.forgot_btn = (By.ID, 'forgot_password')

        self.social_vk = (By.ID, 'oidc_vk')
        self.social_ok = (By.ID, 'oidc_ok')
        self.social_mail = (By.ID, 'oidc_mail')
        self.social_google = (By.ID, 'oidc_google')

        self.slogan = (By.CLASS_NAME, 'what-is__title')
        self.logo = (By.CLASS_NAME, 'rt-logo')

    def enter_username(self, value):
        self.find_element(self.username).send_keys(value)

    def enter_password(self, value):
        self.find_element(self.password).send_keys(value)

    def get_active_tab_text(self):
        return self.find_element(self.active_tab).text
