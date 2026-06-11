import sys
import unittest
from unittest.mock import MagicMock, patch

# Mock streamlit before importing app
mock_st = MagicMock()
mock_st.secrets = {"FUB_API_KEY": "test_fub", "ASANA_API_KEY": "test_asana"}
def mock_cache_data(*args, **kwargs):
    def decorator(func):
        return func
    return decorator
mock_st.cache_data = mock_cache_data
sys.modules['streamlit'] = mock_st

import app

class TestLookupClients(unittest.TestCase):
    @patch('app.requests.get')
    def test_lookup_clients_success(self, mock_get):
        # Configure the mock to return a 200 response with some data
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"people": [{"name": "John Doe"}]}
        mock_get.return_value = mock_response

        # Call the function
        result = app.lookup_clients("John Doe")

        # Verify the success path returns the people list
        self.assertEqual(result, [{"name": "John Doe"}])
        mock_get.assert_called_once_with(
            "https://api.followupboss.com/v1/people",
            auth=("test_fub", ""),
            params={"limit": 50, "sort": "updated", "name": "John Doe"}
        )

    @patch('app.requests.get')
    def test_lookup_clients_non_200(self, mock_get):
        # Configure the mock to return a non-200 response
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        # Call the function
        result = app.lookup_clients("John Doe")

        # Verify the non-200 path returns an empty list
        self.assertEqual(result, [])
        mock_get.assert_called_once()

    @patch('app.requests.get')
    def test_lookup_clients_exception(self, mock_get):
        # Configure the mock to raise an exception
        mock_get.side_effect = Exception("Network error")

        # Call the function
        result = app.lookup_clients("John Doe")

        # Verify the exception was handled and returned an empty list
        self.assertEqual(result, [])
        mock_get.assert_called_once()

if __name__ == '__main__':
    unittest.main()
