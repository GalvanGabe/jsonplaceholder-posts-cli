import unittest
from unittest.mock import MagicMock, patch
import requests
import io
import re
import main

class BaseCliTest(unittest.TestCase):
    def strip_ansi(self, text: str) -> str:
        return re.sub(r"\x1b\[[0-9;]*m", "", text)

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

class TestListPosts(BaseCliTest):

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_returns_early_when_api_returns_none(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = None
        result = main.list_posts()
        self.assertIsNone(result)
        mock_api_request.assert_called_once_with("GET", main.BASE_URL)
        self.assertEqual(mock_stdout.getvalue(), "")

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_warning_when_posts_list_is_empty(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = []
        main.list_posts()
        output = mock_stdout.getvalue()
        self.assertIn("Nenhuma publicação encontrada!", output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_displays_posts_when_list_has_items(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = [
            {"id": 1, "title": "Primeiro post", "body": "Conteúdo um"},
            {"id": 2, "title": "Segundo post", "body": "Conteúdo dois"},
        ]
        main.list_posts()
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Publicações - qtd: 2", clean_output)
        self.assertIn("ID: 1", clean_output)
        self.assertIn("Título: Primeiro post", clean_output)
        self.assertIn("Conteúdo: Conteúdo um", clean_output)
        self.assertIn("ID: 2", clean_output)
        self.assertIn("Título: Segundo post", clean_output)
        self.assertIn("Conteúdo: Conteúdo dois", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_error_when_response_has_unexpected_type(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = {"unexpected": "data"}
        main.list_posts()
        output = mock_stdout.getvalue()
        self.assertIn("Formato inesperado!", output)

class TestGetPostsByUser(BaseCliTest):

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_returns_early_when_api_returns_none(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = None
        result = main.get_posts_by_user(1)
        self.assertIsNone(result)
        mock_api_request.assert_called_once_with("GET", main.BASE_URL, params={"userId": 1})
        self.assertEqual(mock_stdout.getvalue(), "")

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_warning_when_user_has_no_posts(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = []
        main.get_posts_by_user(99)
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Nenhuma publicação encontrada do Usuário ID 99!", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_displays_posts_for_valid_user(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = [
            {"userId": 2, "id": 11, "title": "Post do usuário 2", "body": "Conteúdo do post"}
        ]
        main.get_posts_by_user(2)
        mock_api_request.assert_called_once_with("GET", main.BASE_URL, params={"userId": 2})
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Publicações do Usuário ID 2", clean_output)
        self.assertIn("ID: 11", clean_output)
        self.assertIn("Título: Post do usuário 2", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_error_when_response_has_unexpected_type(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = {"error": "unexpected"}
        main.get_posts_by_user(1)
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Formato inesperado!", clean_output)

class TestGetPostById(BaseCliTest):

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_returns_early_when_api_returns_none(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = None
        result = main.get_post_by_id(1)
        self.assertIsNone(result)
        mock_api_request.assert_called_once_with("GET", f"{main.BASE_URL}/1")
        self.assertEqual(mock_stdout.getvalue(), "")

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_displays_post_when_found(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = {
            "userId": 1,
            "id": 5,
            "title": "Quinto post",
            "body": "Conteúdo do quinto post",
        }
        main.get_post_by_id(5)
        mock_api_request.assert_called_once_with("GET", f"{main.BASE_URL}/5")
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("ID: 5", clean_output)
        self.assertIn("Título: Quinto post", clean_output)
        self.assertIn("Conteúdo: Conteúdo do quinto post", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_warning_when_post_not_found(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = {}
        main.get_post_by_id(9999)
        mock_api_request.assert_called_once_with("GET", f"{main.BASE_URL}/9999")
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Nenhuma publicação encontrada", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_error_when_response_has_unexpected_type(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = [{"id": 1}]
        main.get_post_by_id(1)
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Formato inesperado!", clean_output)

class TestCreatePost(BaseCliTest):

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_creates_post_successfully(self, mock_api_request, mock_stdout):
        expected_payload = {
            "title": "Novo título",
            "body": "Novo conteúdo detalhado",
            "userId": 11,
        }
        expected_headers = {
            "Content-type": "application/json; charset=UTF-8",
        }
        mock_api_request.return_value = {"id": 101, **expected_payload}
        main.create_post("Novo título", "Novo conteúdo detalhado")
        mock_api_request.assert_called_once_with(
            "POST",
            main.BASE_URL,
            json=expected_payload,
            headers=expected_headers,
        )
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Publicação enviada com sucesso!", clean_output)
        self.assertIn("101", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_failure_when_api_returns_none(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = None
        main.create_post("Título", "Conteúdo válido")
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Falha ao enviar!", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_error_when_response_is_not_dict(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = ["lista_inesperada"]
        main.create_post("Título", "Conteúdo válido")
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Erro no envio!", clean_output)

class TestSearchByTitle(BaseCliTest):

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_returns_early_when_api_returns_none(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = None
        main.search_by_title("teste")
        mock_api_request.assert_called_once_with("GET", main.BASE_URL)
        self.assertEqual(mock_stdout.getvalue(), "")

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_warning_when_api_returns_empty_list(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = []
        main.search_by_title("teste")
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Nenhuma publicação encontrada!", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_prints_warning_when_no_title_matches(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = [
            {"userId": 1, "id": 1, "title": "Primeiro Título", "body": "Conteúdo 1"},
            {"userId": 2, "id": 2, "title": "Segundo Título", "body": "Conteúdo 2"},
        ]
        main.search_by_title("teste")
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Nenhuma publicação encontrada!", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.api_request")
    def test_displays_matching_posts_with_user_id(self, mock_api_request, mock_stdout):
        mock_api_request.return_value = [
            {"userId": 1, "id": 10, "title": "Primeiro xyz", "body": "Teste 1"},
            {"userId": 2, "id": 11, "title": "Segundo abc", "body": "Teste 2"},
            {"userId": 3, "id": 12, "title": "Terceiro xyz", "body": "Teste 3"},
        ]
        main.search_by_title("xyz")
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Busca: xyz - Títulos encontrados: 2", clean_output)
        self.assertIn("=== Publicações ===", clean_output)
        self.assertIn("UserID: 1", clean_output)
        self.assertIn("ID: 10", clean_output)
        self.assertIn("Título: Primeiro xyz", clean_output)
        self.assertIn("UserID: 3", clean_output)
        self.assertIn("ID: 12", clean_output)
        self.assertIn("Título: Terceiro xyz", clean_output)
        self.assertNotIn("Testes", clean_output)

class TestShowMenu(BaseCliTest):

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("builtins.input", side_effect=["0"])
    def test_exits_cleanly_when_option_is_zero(self, mock_input, mock_stdout):
        main.show_menu()
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("FIM DO PROGRAMA!", clean_output)
        mock_input.assert_called_once()

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.list_posts")
    @patch("builtins.input", side_effect=["1", "0"])
    def test_calls_list_posts_on_option_one_and_exits(self, mock_input, mock_list_posts, mock_stdout):
        main.show_menu()
        mock_list_posts.assert_called_once_with()
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("FIM DO PROGRAMA!", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.create_post")
    @patch("builtins.input", side_effect=["4", "Título válido", "Conteúdo válido", "0"])
    def test_calls_create_post_when_title_and_body_are_valid(self, mock_input, mock_create_post, mock_stdout):
        main.show_menu()
        mock_create_post.assert_called_once_with("Título válido", "Conteúdo válido")

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.create_post")
    @patch("builtins.input", side_effect=["4", "ab", "123456", "0"])
    def test_rejects_short_title_on_create_post(self, mock_input, mock_create_post, mock_stdout):
        main.show_menu()
        mock_create_post.assert_not_called()
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Erro: Título ou conteúdo muito curto!", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("main.get_post_by_id")
    @patch("builtins.input", side_effect=["-5", "3", "7", "0"])
    def test_handles_invalid_menu_option_and_routes_valid_id(self, mock_input, mock_get_post_by_id, mock_stdout):
        main.show_menu()
        mock_get_post_by_id.assert_called_once_with(7)
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Opção inválida!", clean_output)

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("builtins.input", side_effect=["abc", "0"])
    def test_handles_non_numeric_menu_input(self, mock_input, mock_stdout):
        main.show_menu()
        clean_output = self.strip_ansi(mock_stdout.getvalue())
        self.assertIn("Erro:", clean_output)