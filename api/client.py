import os
import requests
import json
from enum import StrEnum
from dotenv import load_dotenv

# Load .env variables using os.getenv
load_dotenv()

class MovieClient:
    """ This client is made to interface with TMDB API for testing and automation use cases
    """

    class Endpoints(StrEnum):
        """ Endpoint class to hold all endpoint templates for this client """
        FAVORITE_TEMPLATE = "/account/{}/favorite"
        FAVORITE_MOVIE_TEMPLATE = "/account/{}/favorite/movies"
        FAVORITE_TV_TEMPLATE = "/account/{}/favorite/tv"
        ACCOUNT = "/account"

    def __init__(self):
        # Init client configuration
        self.base_url = "https://api.themoviedb.org/3"
        self.token = os.getenv("READ_ACCESS_TOKEN")
        if self.token is None:
            raise ValueError("READ_ACCESS_TOKEN environment variable not set in .env")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
        }
        # Get account id for client calls
        self.account_id = os.getenv("ACCOUNT_ID")
        if self.account_id is None:
                raise ValueError("ACCOUNT_ID environment variable not set in .env")

    def _get(self, endpoint, params: dict = {}) -> dict:
        resp = requests.get(url=endpoint, headers=self.headers, params=params)
        resp.raise_for_status()
        return resp.json()

    def _post(self, endpoint, payload: dict) -> dict:
        resp = requests.post(url=endpoint, headers=self.headers, json=payload)
        resp.raise_for_status()
        return resp.json()

    def add_favorite(self, media_type: str, media_id: int, favorite: bool = True) -> dict:
        """ Method to add a favorite media to user's account """
        endpoint = self.base_url + self.Endpoints.FAVORITE_TEMPLATE.format(self.account_id)
        payload = {
            "media_type": media_type,
            "media_id": media_id,
            "favorite": favorite
        }
        return self._post(endpoint, payload)

    def get_favorite_movies(self, lang: str = "en-US", page: int = 1, sort_by: str = "created_at.asc") -> dict:
        """ Method to get user's favorite movies """
        endpoint = self.base_url + self.Endpoints.FAVORITE_MOVIE_TEMPLATE.format(self.account_id)
        params = {
            "language": lang,
            "page": page,
            "sort_by": sort_by
        }
        return self._get(endpoint, params)

    def get_favorite_tv(self, lang: str = "en-US", page: int = 1, sort_by: str = "created_at.asc") -> dict:
        endpoint = self.base_url + self.Endpoints.FAVORITE_TV_TEMPLATE.format(self.account_id)
        paranms = {
            "language": lang,
            "page": page,
            "sort_by": sort_by
        }
        return self._get(endpoint, paranms)


if __name__ == "__main__":

    print("Creating MovieClient instance...")
    client = MovieClient()
    print(f"Initialized MovieClient with account {client.account_id}")

    # This client can be used as a standalone tool as well for quick probes or other high level interactions with the API
    # Would recommend adding args with argparse for more flexibility



