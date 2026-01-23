from dataclasses import dataclass
from enum import StrEnum

@dataclass
class User:
    username: str
    password: str

class PageUrls(StrEnum):
    """ Class storing the page urls for SauceDemo """
    BASE = "https://www.saucedemo.com/"
    LOGIN = BASE
    INVENTORY = BASE + "inventory.html"
    CART = BASE + "cart.html"


class SELECTORS(StrEnum):
    """ Class storing the selectors from the data-test attributes for SauceDemo
    Note: some entries are duplicated to due to the context of the page that uses them
    """
    USER = "username"
    PASSWORD = "password"
    LOGIN = "login-button"
    SORT_DROPDOWN = "product-sort-container"
    SHOPPING_CART_LINK = "shopping-cart-link"
    SHOPPING_CART_BADGE = "shopping-cart-badge"
    CART_ITEM = "inventory-item"
    INVENTORY_ITEM_NAME = "inventory-item-name"
    ITEM_NAME = "inventory-item"
    ITEM_PRICE = "inventory-item-price"

# Inventory Page Sort Options
class SortOptions(StrEnum):
    """ Class stores sort options for the inventory page """
    AZ = "az"
    ZA = "za"
    LOHI = "lohi"
    HILO = "hilo"
