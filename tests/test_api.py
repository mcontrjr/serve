import pytest
import os
from dotenv import load_dotenv
from requests.exceptions import HTTPError

from api.client import TMDBClient

load_dotenv()

# Static Test Data
EXAMPLE_MOVIE_ID = 278  # The Shawshank Redemption
EXAMPLE_TV_ID = 250307   # The Pitt
INVALID_MEDIA_ID = 9999999999  # For negative test cases
INVALID_ACCOUNT_ID = 0  # Should default to correct account ID


@pytest.fixture(scope="session")
def token():
    """ Token fixture for tests for the entire pytest session """
    token = os.getenv("READ_ACCESS_TOKEN")
    if not token:
        pytest.skip("READ_ACCESS_TOKEN not set in environment variables")
    return token

@pytest.fixture(scope="session")
def account_id():
    """ Account ID fixture for tests for the entire pytest session """
    account_id = os.getenv("ACCOUNT_ID")
    if not account_id:
        pytest.skip("ACCOUNT_ID not set in environment variables")
    return account_id



@pytest.fixture
def clean_client(token, account_id):
    """ Test client fixture that is generated once per test and cleaned up after use """
    clean_client = TMDBClient(token=token, account_id=account_id)
    yield clean_client

    # (id, media_type)
    items_to_remove = [
        (EXAMPLE_MOVIE_ID, "movie"),
        (EXAMPLE_TV_ID, "tv"),
    ]

    for id, media_type in items_to_remove:
        try:
            clean_client.add_favorite(media_type=media_type, media_id=id, favorite=False)
        except Exception as e:
            print(f"Cleanup failed for {media_type} with ID {id}: {e}")
            print("Failure occured in clean up and not test case")


class TestAddFavorite:

    SUCCESS_CODE = 1
    UPDATED_CODE = 12  # Media already in favorites
    DELETE_CODE = 13  # Successfully deleted from favorites
    INVALID_ID_CODE = 6  # Invalid media ID
    INVALID_API_KEY = 7  # Invalid API key
    NOT_FOUND_CODE = 34  # Resource not found

    def test_add_favorite_movie_type(self, clean_client):
        """ Test adding a favorite movie to a clean user with no favorites.
        This is the happy path test case that you can favorite a movie type with a valid movie id.
        """
        resp = clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)
        assert resp.status_code >= 200 and resp.status_code < 300
        resp_body = resp.json()
        assert resp_body["status_code"] == self.SUCCESS_CODE
        assert resp_body["status_message"] == "Success."
        assert resp_body["success"] is True

    def test_add_favorite_tv_type(self, clean_client):
        """ Test adding a favorite TV show to a clean user with no favorites.
        This is the happy path of adding a favorite tv type with a valid tv id.
        """
        resp = clean_client.add_favorite(media_type="tv", media_id=EXAMPLE_TV_ID, favorite=True)
        assert resp.status_code >= 200 and resp.status_code < 300
        resp_body = resp.json()
        assert resp_body["status_code"] == self.SUCCESS_CODE
        assert resp_body["status_message"] == "Success."
        assert resp_body["success"] is True

    def test_add_duplicate_favorite(self, clean_client):
        """ Test adding a duplicate favorite media (idempotency).
        This test checks the response for:
        - Successful response code
        - expected status code for adding duplicate favorite
        - success field being True

        The first case of adding the initial favorite is already covered so no assertions are made on the first response.
        For redundancy we can add the same checks as well.
        """
        # First add the favorite
        clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)

        # Now try to add the same favorite again
        resp = clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)
        assert resp.status_code >= 200 and resp.status_code < 300
        resp_body = resp.json()
        assert resp_body["status_code"] == self.UPDATED_CODE
        assert resp_body["status_message"] == "The item/record was updated successfully."
        assert resp_body["success"] is True

    def test_remove_favorite(self, clean_client):
        """ Test removing a favorite media by setting favorite to False.
        This test checks the response for:
        - Successful response code
        - expected status code in body for deletion
        - success field being True
        - exact status message
        """
        # Add a favorite
        clean_client.add_favorite(media_type="tv", media_id=EXAMPLE_TV_ID, favorite=True)

        # Remove the entry and check response
        resp = clean_client.add_favorite(media_type="tv", media_id=EXAMPLE_TV_ID, favorite=False)
        assert resp.status_code >= 200 and resp.status_code < 300
        resp_body = resp.json()
        assert resp_body["status_code"] == self.DELETE_CODE
        assert resp_body["status_message"] == "The item/record was deleted successfully."
        assert resp_body["success"] is True

    def test_remove_favorite_that_is_not_in_list(self, clean_client):
        """ Test removing a favorite media that is not in the favorite list.
        Initially the account has no favorites which we will assert before removing.
        The response for removing a non-existent favorite is checked for:
        - successful response code
        - expected status code for deletion
        - success field being True
        - exact status message
        """
        get_resp = clean_client.get_favorite_movies()
        assert get_resp.status_code >= 200 and get_resp.status_code < 300
        get_resp_body = get_resp.json()
        assert get_resp_body["total_results"] == 0

        remove_resp = clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=False)
        assert remove_resp.status_code >= 200 and remove_resp.status_code < 300
        remove_resp_body = remove_resp.json()
        assert remove_resp_body["status_code"] == self.DELETE_CODE
        assert remove_resp_body["status_message"] == "The item/record was deleted successfully."
        assert remove_resp_body["success"] is True

    def test_favorite_is_added_to_list(self, clean_client):
        """ Test that after adding a favorite media, it appears in the favorite list.
        This test checks that the added favorite media is present in the favorite movies list.
        The response of get favorite movies is validated for:
        - length of results being 1
        - total_results being 1
        - single result's id matches that of the test
        - response status code for GET is successful
        """
        # Add a favorite movie
        clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)

        # Get favorite movies and check if the added movie is present
        resp = clean_client.get_favorite_movies()
        assert resp.status_code >= 200 and resp.status_code < 300
        resp_body = resp.json()
        assert resp_body["total_results"] == 1
        assert len(resp_body["results"]) == 1
        result = resp_body["results"][0]
        assert result["id"] == EXAMPLE_MOVIE_ID

    def test_add_favorite_invalid_media_id(self, clean_client):
        """ Tests adding an invalid media ID to favorites.
        The test checks the response for:
        - valid status code for invalid media ID
        - 404 Response Code
        - exact status message
        - success field being False
        """
        with pytest.raises(HTTPError):
            resp = clean_client.add_favorite(media_type="movie", media_id=INVALID_MEDIA_ID, favorite=True)
            assert resp.status_code == 404
            resp_body = resp.json()
            assert resp_body["status_code"] == self.INVALID_ID_CODE
            assert resp_body["status_message"] == "Invalid id: The pre-requisite id is invalid or not found."
            assert resp_body["success"] is False

    def test_add_invalid_media_types(self, clean_client):
        """ Test adding a favorite with invalid media types.
        The response is expected to raise an HTTPError and will check the response for:
        - Not found status code (404)
        - exact status message
        - status code matches that of resource not found
        - success field being False
        """
        invalid_types = [
            "MOVIE"
            "movies",
            "TV",
            "invalid_type",
            "television",
            "series"
        ]
        for invalid_type in invalid_types:
            with pytest.raises(HTTPError):
                resp = clean_client.add_favorite(media_type=invalid_type, media_id=EXAMPLE_MOVIE_ID, favorite=True)
                assert resp.status_code == 404
                resp_body = resp.json()
                assert resp_body["status_code"] == self.NOT_FOUND_CODE
                assert resp_body["status_message"] == "The resource you requested could not be found."
                assert resp_body["success"] is False

    def test_account_id_defaults_correctly(self, token):
        """ Test that passing an invalid account ID uses the default from the API token.
        Putting an invalid account ID should not raise an error and the request should succeed.
        Response is checked for:
        - successful response code
        - status code is successful
        - status message is exact
        - success field being True
        """
        client_with_invalid_account = TMDBClient(token=token, account_id=INVALID_ACCOUNT_ID)
        resp = client_with_invalid_account.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)
        assert resp.status_code >= 200 and resp.status_code < 300
        resp_body = resp.json()
        assert resp_body["status_code"] == self.SUCCESS_CODE
        assert resp_body["status_message"] == "Success."
        assert resp_body["success"] is True

        resp_cleanup = client_with_invalid_account.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=False)
        assert resp_cleanup.status_code >= 200 and resp_cleanup.status_code < 300
        resp_body_cleanup = resp_cleanup.json()
        assert resp_body_cleanup["status_code"] == self.DELETE_CODE

    def test_invalid_token(self, account_id):
        client_with_invalid_token = TMDBClient(token="invalid_token", account_id=account_id)
        with pytest.raises(HTTPError):
            resp = client_with_invalid_token.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)
            assert resp.status_code == 401
            resp_body = resp.json()
            assert resp_body["status_code"] == self.INVALID_API_KEY
            assert resp_body["status_message"] == "Invalid API key: You must be granted a valid key."
            assert resp_body["success"] is False

    def test_rapid_toggle_of_favorite(self, clean_client):
        """ Test rapid toggling of favorite status for a media item.
        This tests adds the same media item in a loop and finally checks that the item was indeed never added to favorites.
        Each response in the add/remove loop is checked for:
        - successful response code
        - success field being True
        - status code being successful
        The last check is for the response of our favorite movie list.
        Response is checked for:
        - successful response code
        - total_results being 0
        """

        loops_to_toggle = 3
        for loop in range(loops_to_toggle):
            # Add to favorites
            resp_add = clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)
            assert resp_add.status_code >= 200 and resp_add.status_code < 300
            resp_body_add = resp_add.json()
            assert resp_body_add["success"] is True
            assert resp_body_add["status_code"] == self.SUCCESS_CODE

            # Remove from favorites
            resp_remove = clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=False)
            assert resp_remove.status_code >= 200 and resp_remove.status_code < 300
            resp_body_remove = resp_remove.json()
            assert resp_body_remove["success"] is True
            assert resp_body_remove["status_code"] == self.DELETE_CODE

        resp_final = clean_client.get_favorite_movies()
        assert resp_final.status_code >= 200 and resp_final.status_code < 300
        resp_body_final = resp_final.json()
        assert resp_body_final["total_results"] == 0

class TestGetFavoriteMovies:
    """ This class holds all the tests for the GET favorite movies endpoint.
    Note: This test is not counted towards the assignment just for me to test the client.
    """

    @pytest.mark.skip(reason="Not part of assignment requirements")
    def test_get_favorite_movies(self, clean_client):
        """ Test the response for the endpoint has expected fields and values.
        This test would ensure that all expected fields are present."""
        resp = clean_client.get_favorite_movies()
        assert resp.status_code >= 200 and resp.status_code < 300
        resp_body = resp.json()
        assert "results" in resp_body
        assert isinstance(resp_body["results"], list)
        assert resp_body["page"] == 1
        assert resp_body["total_pages"] == 0
        assert resp_body["total_results"] == 0

class TestGetFavoriteTV:
    """ This class holds all the tests for the GET favorite TV endpoint.
    Note: This test is not counted towards the assignment just for me to test the client.
    """

    @pytest.mark.skip(reason="Not part of assignment requirements")
    def test_get_favorite_tv(self, clean_client):
        """ Test the response for the endpoint has expected fields and values.
        This test would ensure that all expected fields are present."""
        resp = clean_client.get_favorite_tv()
        assert resp.status_code >= 200 and resp.status_code < 300
        resp_body = resp.json()
        assert "results" in resp_body
        assert isinstance(resp_body["results"], list)
        assert resp_body["page"] == 1
        assert resp_body["total_pages"] == 0
        assert resp_body["total_results"] == 0
