import pytest
import os
from dotenv import load_dotenv

from api.client import TMDBClient, Account

load_dotenv()

# Static Test Data
EXAMPLE_MOVIE_ID = 278  # The Shawshank Redemption
EXAMPLE_TV_ID = 250307   # The Pitt
INVALID_MEDIA_ID = 9999999999  # For negative test cases
INVALID_ACCOUNT_ID = 0  # Should default to correct account ID
INVALID_TOKEN = "invalid_token"  # For negative test cases

@pytest.fixture(scope="session")
def token() -> str:
    """ Token fixture for tests for the entire pytest session """
    token = os.getenv("READ_ACCESS_TOKEN")
    if not token:
        pytest.skip("READ_ACCESS_TOKEN not set in environment variables")
    return token

@pytest.fixture(scope="session")
def account_id() -> int:
    """ Account ID fixture for tests for the entire pytest session """
    account_id = os.getenv("ACCOUNT_ID")
    if not account_id:
        pytest.skip("ACCOUNT_ID not set in environment variables")
    return int(account_id)

@pytest.fixture(scope="session")
def account(token: str, account_id: int) -> Account:
    """ Account fixture for tests for the entire pytest session """
    return Account(token=token, id=account_id)

@pytest.fixture(scope="session")
def invalid_id_account(token: str) -> Account:
    return Account(token=token, id=INVALID_ACCOUNT_ID)

@pytest.fixture(scope="session")
def invalid_token_account(account_id: int) -> Account:
    return Account(token=INVALID_TOKEN, id=account_id)

@pytest.fixture(scope="session")
def items_to_remove():
    # (id, media_type)
    return [
        (EXAMPLE_MOVIE_ID, "movie"),
        (EXAMPLE_TV_ID, "tv"),
    ]

@pytest.fixture
def clean_client(account: Account, items_to_remove: list[tuple]):
    """ Test client fixture that is generated once per test and cleaned up after use """
    clean_client = TMDBClient(account)
    yield clean_client

    for id, media_type in items_to_remove:
        try:
            clean_client.add_favorite(media_type=media_type, media_id=id, favorite=False)
        except Exception as e:
            print(f"Cleanup failed for {media_type} with ID {id}: {e}")
            print("Failure occured in clean up and not test case")

