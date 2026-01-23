import pytest
from playwright.sync_api import expect, Page

from web_ui.pages import LoginPage, InventoryPage, CartPage
from web_ui.models import PageUrls, SELECTORS, SortOptions, User

# Static Test Data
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
ITEMS_ADDED_TO_CART = 2
FINAL_ITEMS = 1

@pytest.mark.web_ui
def test_sauce_shopping_flow(page: Page, user: User):
    """ Test case for a full shopping flow for sorting, adding to cart, and removing from cart
    Checks along the way:
    - Login page was correctly navigted to
    - Directed to inventory page after logging in
    - sorting low to high was applied by checking the first and last item name and price
    - After adding 2 items this was reflected in the cart badge
    - Clicking cart takes you to cart page
    - Item count and items are in cart after entering and removing items
    """
    login_page = LoginPage(page, user)
    inventory_page = InventoryPage(page)
    cart_page = CartPage(page)
    login_page.navigate()
    expect(page).to_have_url(PageUrls.LOGIN)
    login_page.login()
    expect(page).to_have_url(PageUrls.INVENTORY)

    # Sort items low to high and check first and last items
    inventory_page.sort_product(SortOptions.LOHI)
    assert inventory_page.get_first_item_name() == CHEAPEST_ITEM_NAME
    assert inventory_page.get_first_item_price() == CHEAPEST_ITEM_PRICE
    assert inventory_page.get_last_item_name() == EXPENSIVE_ITEM_NAME
    assert inventory_page.get_last_item_price() == EXPENSIVE_ITEM_PRICE

    # Check badge is not visible since no items are added
    assert inventory_page.is_visible(SELECTORS.SHOPPING_CART_BADGE) is False
    # Add 2 items to cart and go to cart
    for item in ITEMS_TO_ADD:
        inventory_page.add_to_cart(item)
    cart_badge_count = inventory_page.get_badge_count()
    # Validate badge has 2 items
    assert cart_badge_count == ITEMS_ADDED_TO_CART
    inventory_page.go_to_cart()

    expect(page).to_have_url(PageUrls.CART)

    # Check item count and items are in cart
    assert cart_page.get_cart_item_count() == ITEMS_ADDED_TO_CART
    items_in_cart = cart_page.get_cart_item_names()
    for item in [CHEAPEST_ITEM_NAME, EXPENSIVE_ITEM_NAME]:
        assert item in items_in_cart

    # Remove item and assert it's removed
    cart_page.remove_item_from_cart(ITEM_TO_REMOVE)
    assert cart_page.get_cart_item_count() == FINAL_ITEMS
    items_in_cart = cart_page.get_cart_item_names()
    assert CHEAPEST_ITEM_NAME not in items_in_cart

