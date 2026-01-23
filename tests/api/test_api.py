import pytest
import requests
from requests.exceptions import HTTPError

from api.client import TMDBClient
from tests.api.helpers import RespCodes, successful_resp_code

# Static Test Data
EXAMPLE_MOVIE_ID = 278  # The Shawshank Redemption
EXAMPLE_TV_ID = 250307   # The Pitt
INVALID_MEDIA_ID = 9999999999  # For negative test cases
INVALID_ACCOUNT_ID = 0  # Should default to correct account ID
INVALID_TOKEN = "invalid_token"  # For negative test cases

class TestAddFavorite:

    SUCCESS_CODE = 1
    UPDATED_CODE = 12  # Media already in favorites
    DELETE_CODE = 13  # Successfully deleted from favorites
    INVALID_ID_CODE = 6  # Invalid media ID
    INVALID_API_KEY = 7  # Invalid API key
    NOT_FOUND_CODE = 34  # Resource not found

    @pytest.mark.api
    def test_add_favorite_movie_type(self, clean_client):
        """ Test adding a favorite movie to a clean user with no favorites.
        This is the happy path test case that you can favorite a movie type with a valid movie id.
        This only checks that the response is successful and contains expected fields and not that
        the media was actually added to favorites. This will come later.
        """
        resp = clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)
        assert successful_resp_code(resp.status_code) is True
        resp_body = resp.json()
        assert resp_body["status_code"] == self.SUCCESS_CODE
        assert resp_body["status_message"] == "Success."
        assert resp_body["success"] is True

    @pytest.mark.api
    def test_add_favorite_tv_type(self, clean_client):
        """ Test adding a favorite TV show to a clean user with no favorites.
        This is the happy path of adding a favorite tv type with a valid tv id.
        This again only check that the response is successful and contains expected fields.
        This is the other supported media type which is 'tv'.
        """
        resp = clean_client.add_favorite(media_type="tv", media_id=EXAMPLE_TV_ID, favorite=True)
        assert successful_resp_code(resp.status_code) is True
        resp_body = resp.json()
        assert resp_body["status_code"] == self.SUCCESS_CODE
        assert resp_body["status_message"] == "Success."
        assert resp_body["success"] is True

    @pytest.mark.api
    def test_add_duplicate_favorite(self, clean_client):
        """ Test adding a duplicate favorite media (idempotency).
        This can happen if a user gets a but trigger happy in a UI or if there were back to back
        requests due to a retry, regardless the API response has a different response.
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
        assert successful_resp_code(resp.status_code) is True
        resp_body = resp.json()
        assert resp_body["status_code"] == self.UPDATED_CODE
        assert resp_body["status_message"] == "The item/record was updated successfully."
        assert resp_body["success"] is True

    @pytest.mark.api
    def test_remove_favorite(self, clean_client):
        """ Test removing a favorite media by setting favorite to False.
        This is the happy path of removing a favorite media that was previously added.
        The API also returns a specific response for successful deletion so is good for contract regression tests.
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
        assert successful_resp_code(resp.status_code) is True
        resp_body = resp.json()
        assert resp_body["status_code"] == self.DELETE_CODE
        assert resp_body["status_message"] == "The item/record was deleted successfully."
        assert resp_body["success"] is True

    @pytest.mark.api
    def test_remove_favorite_that_is_not_in_list(self, clean_client):
        """ Test removing a favorite media that is not in the favorite list.
        Initially the account has no favorites which we will assert before removing.
        The API allows removing non-existent favorites and returns the same response
        as if the media was actually favorited so good to set a baseline.
        The response for removing a non-existent favorite is checked for:
        - successful response code
        - expected status code for deletion
        - success field being True
        - exact status message
        """
        assert clean_client.movie_favorite_list_is_empty() is True

        remove_resp = clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=False)
        assert successful_resp_code(remove_resp.status_code) is True
        remove_resp_body = remove_resp.json()
        assert remove_resp_body["status_code"] == self.DELETE_CODE
        assert remove_resp_body["status_message"] == "The item/record was deleted successfully."
        assert remove_resp_body["success"] is True

    @pytest.mark.api
    def test_favorite_is_added_to_list(self, clean_client):
        """ Test that after adding a favorite media, it appears in the favorite list.
        This test checks that the added favorite media is present in the favorite movies list.
        This can be seen as an integration test between assing a favorite and retrieving favorites.
        Regardless this validates end to end that not only the request was successful but the media was actually added.
        The response of get favorite movies is validated for:
        - length of results being 1
        - total_results being 1
        - single result's id matches that of the test
        - response status code for GET is successful

        Note: You can create models for the movies added and do more exact checks in the GET endpoint
        but this assignment focuses more on the POST Add Favorite endpoint and implicitly tests the GET endpoint as well.
        """
        # Add a favorite movie
        clean_client.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)

        # Get favorite movies and check if the added movie is present
        resp = clean_client.get_favorite_movies()
        assert successful_resp_code(resp.status_code) is True
        resp_body = resp.json()
        assert resp_body["total_results"] == 1
        assert len(resp_body["results"]) == 1
        result = resp_body["results"][0]
        assert result["id"] == EXAMPLE_MOVIE_ID

    @pytest.mark.api
    def test_add_favorite_invalid_media_id(self, clean_client):
        """ Tests adding an invalid media ID to favorites.
        This is a negative test where we try to add an invalid ID that could have been malicious or an error.
        You can expand this to try the full interger range that the API supports.
        The test checks the response for:
        - valid status code for invalid media ID
        - 404 Response Code
        - exact status message
        - success field being False
        """
        with pytest.raises(HTTPError):
            resp = clean_client.add_favorite(media_type="movie", media_id=INVALID_MEDIA_ID, favorite=True)
            assert resp.status_code == RespCodes.NOT_FOUND
            resp_body = resp.json()
            assert resp_body["status_code"] == self.INVALID_ID_CODE
            assert resp_body["status_message"] == "Invalid id: The pre-requisite id is invalid or not found."
            assert resp_body["success"] is False

    @pytest.mark.api
    def test_add_invalid_media_types(self, clean_client):
        """ Test adding a favorite with invalid media types.
        This is a negative test for invalid media types where non of the requests should go through.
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
                assert resp.status_code == RespCodes.NOT_FOUND
                resp_body = resp.json()
                assert resp_body["status_code"] == self.NOT_FOUND_CODE
                assert resp_body["status_message"] == "The resource you requested could not be found."
                assert resp_body["success"] is False

    @pytest.mark.api
    def test_account_id_defaults_correctly(self, invalid_id_account):
        """ Test that passing an invalid account ID uses the default from the API token.
        I read in the docs that the accound ID should default to the account linked to the
        token and thought this would be good to validate. Also would be good to test another
        valid account ID which is not linked to the token to ensure it still defaults.
        Response is checked for:
        - successful response code
        - status code is successful
        - status message is exact
        - success field being True
        """
        client_with_invalid_account = TMDBClient(account=invalid_id_account)
        resp = client_with_invalid_account.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)
        assert successful_resp_code(resp.status_code) is True
        resp_body = resp.json()
        assert resp_body["status_code"] == self.SUCCESS_CODE
        assert resp_body["status_message"] == "Success."
        assert resp_body["success"] is True

        resp_cleanup = client_with_invalid_account.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=False)
        assert successful_resp_code(resp_cleanup.status_code) is True
        resp_body_cleanup = resp_cleanup.json()
        assert resp_body_cleanup["status_code"] == self.DELETE_CODE

    @pytest.mark.api
    def test_invalid_token(self, invalid_token_account):
        """ Tests adding a favorite with an invalid API token.
        This is more of a security test since no request should succeed without a valid token.
        This is a test that, for redundancy, might be good to run for all endpoints but wanted to include.
        The response checks for:
        - unauthorized response code (401)
        - exact status message
        - success field being False
        - expected status code for invalid API key
        """
        client_with_invalid_token = TMDBClient(account=invalid_token_account)
        with pytest.raises(HTTPError):
            resp = client_with_invalid_token.add_favorite(media_type="movie", media_id=EXAMPLE_MOVIE_ID, favorite=True)
            assert resp.status_code == RespCodes.UNAUTHORIZED
            resp_body = resp.json()
            assert resp_body["status_code"] == self.INVALID_API_KEY
            assert resp_body["status_message"] == "Invalid API key: You must be granted a valid key."
            assert resp_body["success"] is False

    @pytest.mark.api
    @pytest.mark.skip(reason="To get suite to the requirement of 10 test cases. bonus!")
    def test_rapid_toggle_of_favorite(self, clean_client):
        """ Bonus: Test rapid toggling of favorite status for a media item.
        This tests adds the same media item in a loop and finally checks that the item was indeed never added to favorites.
        In a UI rapidly toggling a button can miss one but this mimics the underlying API calls.
        This is very clear that at the end of the loops the media should not be favorited.
        Each response in the add/remove loop is checked for:
        - successful response code
        - success field being True
        - status code being successful
        The last check is for the response of our favorite movie list.
        Response is checked for:
        - successful response code
        - total_results being 0
        """
        loops_to_toggle = 10
        for _ in range(loops_to_toggle):
            # Add to favorites
            resp_add = clean_client.add_favorite(media_type="tv", media_id=EXAMPLE_TV_ID, favorite=True)
            assert successful_resp_code(resp_add.status_code) is True
            resp_body_add = resp_add.json()
            assert resp_body_add["success"] is True
            assert resp_body_add["status_code"] == self.SUCCESS_CODE

            # Remove from favorites
            resp_remove = clean_client.add_favorite(media_type="tv", media_id=EXAMPLE_TV_ID, favorite=False)
            assert successful_resp_code(resp_remove.status_code) is True
            resp_body_remove = resp_remove.json()
            assert resp_body_remove["success"] is True
            assert resp_body_remove["status_code"] == self.DELETE_CODE

        assert clean_client.tv_favorite_list_is_empty() is True
