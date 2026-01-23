from playwright.sync_api import Page
from abc import ABC, abstractmethod


class BasePage(ABC):
    """ Abstract base class for all pgaes ojects for saucedemo.com
    Upon inspection this website has elements with data-test attributes and that
    is how all interactions will be done in the page objects.
    """

    def __init__(self, page: Page):
        self.page = page

    @abstractmethod
    def navigate(self):
        """ Abstract method to navigate to a given URL for a page
        Note: All parent classes must implement this method
        """
        pass

    def click(self, data_id: str):
        """ Base method to click an element by its data-test attribute """
        self.page.get_by_test_id(data_id).click()

    def fill_input(self, data_id: str, value: str):
        """ Base method to fill an input field by its data-test attribute """
        self.page.get_by_test_id(data_id).fill(value)

    def get_text(self, data_id: str) -> str:
        """ Base method to get the inner text of an element by its data-test attribute """
        return self.page.get_by_test_id(data_id).inner_text()

    def get_element_count(self, data_id: str) -> int:
        """ Base method to get the count of elements from data-test attribute """
        return self.page.get_by_test_id(data_id).count()

    def get_all_texts(self, data_id: str) -> list[str]:
        """ Base method to get the inner texts of all elements with the data-test attribute """
        return self.page.get_by_test_id(data_id).all_inner_texts()

    def is_visible(self, data_id: str) -> bool:
        """ Base method to check if an element is visible from the data-test attribute """
        return self.page.get_by_test_id(data_id).is_visible()
