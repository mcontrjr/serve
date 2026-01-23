from enum import StrEnum
from playwright.sync_api import Page

from web_ui.pages.base import BasePage
from web_ui.models import PageUrls

class CartPage(BasePage):
    """ Class representing the cart page of saucedemo.com """

    PAGE_URL = "https://www.saucedemo.com/cart.html"

    class SELECTORS(StrEnum):
        """ This class holds the selectors used on this page passed to page locators """
        CART_ITEM = "inventory-item"
        INVENTORY_ITEM_NAME = "inventory-item-name"

    def __init__(self, page: Page):
        self.page = page

    def navigate(self):
        """ Method to navigate to the cart page URL """
        self.page.goto(PageUrls.CART)

    def get_cart_item_count(self) -> int:
        """ Method to get the number of items in the cart by counting .cart_item selectors """
        return self.get_element_count(self.SELECTORS.CART_ITEM)

    def get_cart_item_names(self) -> list[str]:
        """ Method to get the names of all items in the cart with the .inventory_item_name class """
        return self.get_element_texts(self.SELECTORS.INVENTORY_ITEM_NAME)

    def check_if_item_in_cart(self, name: str) -> bool:
        """ Method to check if an item with a given name is in the cart
        Ex: 'Sauce Labs Onesie'
        """
        item_names = self.get_cart_item_names()
        return name in item_names

    def remove_item_from_cart(self, remove_id: str):
        """ Method to remove an item from the cart by clicking its remove-* id
        Similar to the add-to-cart-* ids on the inventory page, the remove buttons have unique ids for each item.
        Ex: 'remove-sauce-labs-onesie' is the data-test id in the cart page we can click
        """
        self.click(remove_id)
