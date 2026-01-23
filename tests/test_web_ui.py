import pytest
import os
from dotenv import load_dotenv
from playwright.sync_api import expect, Playwright

from web_ui.pages import LoginPage, InventoryPage, CartPage
from web_ui.models import User, PageUrls

load_dotenv()

CHEAPEST_ITEM_NAME = "Sauce Labs Onesie"
EXPENSIVE_ITEM_NAME = "Sauce Labs Fleece Jacket"
CHEAPEST_ITEM_PRICE = "$7.99"
EXPENSIVE_ITEM_PRICE = "$49.99"
# data-test ids for adding/remove items from their respective pages
ITEMS_TO_ADD = [  # InventoryPage
    "add-to-cart-sauce-labs-onesie",
    "add-to-cart-sauce-labs-fleece-jacket"
]
ITEM_TO_REMOVE = "remove-sauce-labs-onesie"  # CartPage

@pytest.fixture(scope="session", autouse=True)
def set_test_id_attribute(playwright: Playwright):
    playwright.selectors.set_test_id_attribute("data-test")

@pytest.fixture()
def user():
    username = os.getenv("SAUCE_USERNAME")
    password = os.getenv("SAUCE_PASSWORD")
    if username is None or password is None:
        raise ValueError("Environment variables SAUCE_USERNAME and SAUCE_PASSWORD must be set")
    return User(username=username, password=password)


@pytest.mark.web_ui
@pytest.mark.skip(reason="Skipping homepage test for demonstration purposes")
def test_sauce_homepage(page):
    page.goto("https://www.saucedemo.com/")

@pytest.mark.web_ui
@pytest.mark.skip(reason="Skipping login test for demonstration purposes")
def test_login_page(page, user):
    login_page = LoginPage(page, user)
    login_page.navigate()
    expect(login_page.page).to_have_url(PageUrls.LOGIN)

    login_page.login()
    expect(page).to_have_url(PageUrls.INVENTORY)

@pytest.mark.web_ui
@pytest.mark.skip(reason="Skipping sorting test for demonstration purposes")
def test_sorting_flow(page, user):
    login_page = LoginPage(page, user)
    inventory_page = InventoryPage(page)
    login_page.navigate()
    login_page.login()

    # Sort items low to high
    inventory_page.sort_product(InventoryPage.SortOptions.LOHI)
    assert inventory_page.get_first_item_name() == CHEAPEST_ITEM_NAME
    assert inventory_page.get_first_item_price() == CHEAPEST_ITEM_PRICE
    assert inventory_page.get_last_item_name() == EXPENSIVE_ITEM_NAME
    assert inventory_page.get_last_item_price() == EXPENSIVE_ITEM_PRICE

@pytest.mark.web_ui
def test_sauce_shopping_flow(page, user):
    login_page = LoginPage(page, user)
    inventory_page = InventoryPage(page)
    cart_page = CartPage(page)
    login_page.navigate()
    login_page.login()

    # Sort items low to high
    inventory_page.sort_product(InventoryPage.SortOptions.LOHI)

    # Add 2 items to cart and go to cart
    for item in ITEMS_TO_ADD:
        inventory_page.add_to_cart(item)
    inventory_page.go_to_cart()

    expect(page).to_have_url(PageUrls.CART)

    # Check item count and items are in cart
    assert cart_page.get_cart_item_count() == 2
    items_in_cart = cart_page.get_cart_item_names()
    for item in [CHEAPEST_ITEM_NAME, EXPENSIVE_ITEM_NAME]:
        assert item in items_in_cart

    # Remove item and assert it's removed
    cart_page.remove_item_from_cart(ITEM_TO_REMOVE)
    assert cart_page.get_cart_item_count() == 1
    items_in_cart = cart_page.get_cart_item_names()
    assert CHEAPEST_ITEM_NAME not in items_in_cart








