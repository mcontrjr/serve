from playwright.sync_api import Page

from web_ui.pages.base import BasePage
from web_ui.models import User, PageUrls, SELECTORS

class LoginPage(BasePage):
    """ Class representing the login page of saucedemo.com """


    def __init__(self, page: Page, user: User):
        super().__init__(page)
        self.user = user

    def navigate(self):
        self.page.goto(PageUrls.LOGIN)

    def fill_username(self):
        """ Helper method to fill the username input field """
        self.fill_input(SELECTORS.USER, self.user.username)

    def fill_password(self):
        """ Helper method to fill the password input field """
        self.fill_input(SELECTORS.PASSWORD, self.user.password)

    def click_login(self):
        """ Helper method to click the login button """
        self.click(SELECTORS.LOGIN)

    def login(self):
        """ Full login flow using helpers """
        self.fill_username()
        self.fill_password()
        self.click_login()
