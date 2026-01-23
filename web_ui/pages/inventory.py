from enum import StrEnum
from playwright.sync_api import Page

from web_ui.pages.base import BasePage
from web_ui.models import PageUrls

class InventoryPage(BasePage):
    """ Class representing the inventory page of saucedemo.com """

    class SELECTORS(StrEnum):
        """ This class holds the locators for buttons on the inventory page by their data-test attributes """
        SORT_DROPDOWN = "product-sort-container"
        SHOPPING_CART_LINK = "shopping-cart-link"
        ITEM_NAME = "inventory-item"
        ITEM_PRICE = "inventory-item-price"


    class SortOptions(StrEnum):
        """ This class holds the current sort options for the inventory page as a class attribute for global access """
        AZ = "az"
        ZA = "za"
        LOHI = "lohi"
        HILO = "hilo"


    def __init__(self, page: Page):
        super().__init__(page)

    def navigate(self):
        self.page.goto(PageUrls.INVENTORY)

    def sort_product(self, sort_option: SortOptions):
        """ Method to click the sort dropdown """
        self.page.get_by_test_id(self.SELECTORS.SORT_DROPDOWN).select_option(sort_option)

    def get_first_item_name(self) -> str:
        """ Method to get the name of the first inventory-item-name selector on the page """
        return self.page.get_by_test_id(self.SELECTORS.ITEM_NAME).first.inner_text()

    def get_last_item_name(self) -> str:
        """ Method to get the name of the last inventory-item-name selector on the page """
        return self.page.get_by_test_id(self.SELECTORS.ITEM_NAME).last.inner_text()

    def get_first_item_price(self) -> str:
        """ Method to get the price of the first inventory-item-price selector on the page """
        return self.page.get_by_test_id(self.SELECTORS.ITEM_PRICE).first.inner_text()

    def get_last_item_price(self) -> str:
        """ Method to get the price of the last inventory-item-price selector on the page """
        return self.page.get_by_test_id(self.SELECTORS.ITEM_PRICE).last.inner_text()

    def add_to_cart(self, add_to_cart_id: str):
        """ Method to add an item to cart from it's add-to-cart button which is unique to each product
        Ex: 'add-to-cart-sauce-labs-backpack' is the element that we can click to add to cart
        """
        self.click(add_to_cart_id)

    def go_to_cart(self):
        """ Method to navigate to the cart page by clicking the shopping cart link """
        self.click(self.SELECTORS.SHOPPING_CART_LINK)






