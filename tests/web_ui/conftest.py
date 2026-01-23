
import pytest
import os
from dotenv import load_dotenv
from playwright.sync_api import Playwright

from web_ui.models import User

load_dotenv()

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
