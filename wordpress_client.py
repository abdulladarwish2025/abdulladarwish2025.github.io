import requests
from requests.auth import HTTPBasicAuth

class WordPressClient:
    def __init__(self, url, username, password):
        self.url = url
        self.auth = HTTPBasicAuth(username, password)
        self.session = requests.Session()

    def get(self, endpoint, params=None):
        api_url = f"{self.url}/wp-json/wp/v2/{endpoint}"
        response = self.session.get(api_url, auth=self.auth, params=params)
        response.raise_for_status()
        return response.json()

    def create(self, endpoint, data):
        api_url = f"{self.url}/wp-json/wp/v2/{endpoint}"
        headers = {'Content-type': 'application/json'}
        response = self.session.post(api_url, auth=self.auth, json=data, headers=headers)
        response.raise_for_status()
        return response.json()

    def update(self, endpoint, item_id, data):
        api_url = f"{self.url}/wp-json/wp/v2/{endpoint}/{item_id}"
        headers = {'Content-type': 'application/json'}
        response = self.session.put(api_url, auth=self.auth, json=data, headers=headers)
        response.raise_for_status()
        return response.json()
