import unittest
from unittest.mock import MagicMock, patch
import requests

import main

class TestApiRequest(unittest.TestCase):

    @patch("main.requests.request")
    def test_returns_none_on_timeout(self, mock_request):
        mock_request.side_effect = requests.exceptions.Timeout("Request timed out")
        result = main.api_request("GET", main.BASE_URL)
        self.assertIsNone(result)
        mock_request.assert_called_once()

    @patch("main.requests.request")
    def test_returns_json_on_success(self, mock_request):
        mock_response = MagicMock()
        expected_data = [{"id": 1, "title": "Post Teste", "body": "Conteúdo"}]
        mock_response.json.return_value = expected_data
        mock_request.return_value = mock_response
        result = main.api_request("GET", main.BASE_URL)
        mock_response.raise_for_status.assert_called_once()
        self.assertEqual(result, expected_data)
        mock_request.assert_called_once_with("GET", main.BASE_URL, timeout=5)

    @patch("main.requests.request")
    def test_returns_none_on_connection_error(self, mock_request):
        mock_request.side_effect = requests.exceptions.ConnectionError()
        result = main.api_request("GET", main.BASE_URL)
        self.assertIsNone(result)
        mock_request.assert_called_once()

    @patch("main.requests.request")
    def test_returns_none_on_http_error(self, mock_request):
        mock_request.side_effect = requests.exceptions.HTTPError("404 Client Error")
        result = main.api_request("GET", main.BASE_URL)
        self.assertIsNone(result)
        mock_request.assert_called_once()

    @patch("main.requests.request")
    def test_returns_none_on_invalid_json(self, mock_request):
        mock_response = MagicMock()
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_request.return_value = mock_response
        result = main.api_request("GET", main.BASE_URL)
        self.assertIsNone(result)
        mock_request.assert_called_once()

    @patch("main.requests.request")
    def test_returns_none_on_request_exception(self, mock_request):
        mock_request.side_effect = requests.exceptions.RequestException("Erro genérico")
        result = main.api_request("GET", main.BASE_URL)
        self.assertIsNone(result)
        mock_request.assert_called_once()

class TestListPosts(unittest.TestCase):
    ...

class TestGetPostsByUser(unittest.TestCase):
    ...

class TestGetPostById(unittest.TestCase):
    ...

class TestCreatePost(unittest.TestCase):
    ...

class TestSearchByTitle(unittest.TestCase):
    ...

class TestShowMenu(unittest.TestCase):
    ...