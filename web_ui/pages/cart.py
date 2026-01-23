from enum import StrEnum
from playwright.sync_api import Page

from web_ui.pages.base import BasePage
from web_ui.models import PageUrls, SELECTORS

class CartPage(BasePage):
    """ Class representing the cart page of saucedemo.com """

    PAGE_URL = "https://www.saucedemo.com/cart.html"


    def __init__(self, page: Page):
        self.page = page

    def navigate(self):
        """ Method to navigate to the cart page URL """
        self.page.goto(PageUrls.CART)

    def get_cart_item_count(self) -> int:
        """ Method to get the number of items in the cart from data-test attribute """
        return self.get_element_count(SELECTORS.CART_ITEM)

    def get_cart_item_names(self) -> list[str]:
        """ Method to get the names of all items in the cart matching the data-test attribute """
        return self.get_all_texts(SELECTORS.INVENTORY_ITEM_NAME)

    def check_if_item_in_cart(self, name: str) -> bool:
        """ Helper method to check if an item with a given name is in the cart
        Ex: 'Sauce Labs Onesie'
        """
        item_names = self.get_cart_item_names()
        return name in item_names

    def remove_item_from_cart(self, remove_id: str):
        """ Method to remove an item from the cart by clicking its remove-* id
        Ex: 'remove-sauce-labs-onesie' is the data-test id in the cart page we can click
        """
        self.click(remove_id)

