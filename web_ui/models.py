from dataclasses import dataclass
from enum import StrEnum

@dataclass
class User:
    username: str
    password: str

class PageUrls(StrEnum):
    BASE = "https://www.saucedemo.com/"
    LOGIN = BASE
    INVENTORY = BASE + "inventory.html"
    CART = BASE + "cart.html"



