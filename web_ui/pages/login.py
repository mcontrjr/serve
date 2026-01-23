from playwright.sync_api import Page

from web_ui.pages.base import BasePage
from web_ui.models import User, PageUrls

class LoginPage(BasePage):

    def __init__(self, page: Page, user: User):
        super().__init__(page)
        self.user = user

    def navigate(self):
        self.page.goto(PageUrls.LOGIN)

    def fill_username(self):
        self.fill_input("username", self.user.username)

    def fill_password(self):
        self.fill_input("password", self.user.password)

    def click_login(self):
        self.click("login-button")

    def login(self):
        self.fill_username()
        self.fill_password()
        self.click_login()
