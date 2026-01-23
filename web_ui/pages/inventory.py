from playwright.sync_api import Page

from web_ui.pages.base import BasePage
from web_ui.models import PageUrls, SortOptions, SELECTORS

class InventoryPage(BasePage):
    """ Class representing the inventory page of saucedemo.com """

    def __init__(self, page: Page):
        super().__init__(page)

    def navigate(self):
        self.page.goto(PageUrls.INVENTORY)

    def sort_product(self, sort_option: SortOptions):
        """ Method to click the sort dropdown """
        self.page.get_by_test_id(SELECTORS.SORT_DROPDOWN).select_option(sort_option)

    def get_first_item_name(self) -> str:
        """ Method to get the name of the first inventory-item-name selector on the page """
        return self.page.get_by_test_id(SELECTORS.INVENTORY_ITEM_NAME).first.inner_text()

    def get_last_item_name(self) -> str:
        """ Method to get the name of the last inventory-item-name selector on the page """
        return self.page.get_by_test_id(SELECTORS.INVENTORY_ITEM_NAME).last.inner_text()

    def get_first_item_price(self) -> str:
        """ Method to get the price of the first inventory-item-price selector on the page """
        return self.page.get_by_test_id(SELECTORS.ITEM_PRICE).first.inner_text()

    def get_last_item_price(self) -> str:
        """ Method to get the price of the last inventory-item-price selector on the page """
        return self.page.get_by_test_id(SELECTORS.ITEM_PRICE).last.inner_text()

    def add_to_cart(self, add_to_cart_id: str):
        """ Method to add an item to cart from it's add-to-cart button which is unique to each product
        Ex: 'add-to-cart-sauce-labs-backpack' is the name of the data-test attribute that we can click to add to cart
        """
        self.click(add_to_cart_id)

    def get_badge_count(self) -> int:
        """ Method to get the count of the badge if visible using 'shopping-cart-badge' id
        If not visible assume 0
        """
        if self.is_visible(SELECTORS.SHOPPING_CART_BADGE):
            return int(self.get_text(SELECTORS.SHOPPING_CART_BADGE))
        else:
            return 0

    def go_to_cart(self):
        """ Method to navigate to the cart page by clicking the shopping cart link """
        self.click(SELECTORS.SHOPPING_CART_LINK)






