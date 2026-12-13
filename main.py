import requests

BASE_URL = "https://jsonplaceholder.typicode.com/posts"

def api_request(method: str, endpoint: str, **kwargs) -> list | dict | None:
    try:
        response = requests.request(method, endpoint, timeout=5, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        print("\nTempo limite excedido (5s). Tente novamente em instantes.")
    except requests.exceptions.ConnectionError:
        print("\nFalha na conexão. Verifique sua internet e tente novamente.")
    except requests.exceptions.HTTPError as error:
        status = error.response.status_code if error.response is not None else "desconhecido"
        print(f"\nErro HTTP ({status}) na resposta da API: {error}")
    except ValueError:
        print("\nResposta inválida: o servidor não retornou um JSON válido.")
    except requests.exceptions.RequestException as error:
        print(f"\nErro inesperado na requisição: {error}")
    return None

def display_post(payload: dict, show_user: bool = False) -> None:
    if show_user:
        print(f"\nUserID: {payload.get('userId', 'N/A')}")

    print(f"\nID: {payload.get('id', 'N/A')}")
    print(f"Título: {payload.get('title', 'N/A')}")
    print(f"Conteúdo: {payload.get('body', 'N/A')}")

def list_posts() -> None:
    posts = api_request("GET", BASE_URL)

    if posts is None:
        return
    elif isinstance(posts, list):
        if not posts:
            print("\nNenhuma publicação encontrada!")
        else:
            print(f"\n=== Publicações - qtd:{len(posts)} ===")
            for post in posts:
                display_post(post)
    else:
        print("\nErro: Formato inesperado!", type(posts))

def get_posts_by_user(user_id: int) -> None:
    params = {
            "userId": user_id
        }
    posts = api_request("GET", BASE_URL, params=params)

    if posts is None:
        return
    elif isinstance(posts, list):
        if not posts:
            print(f"\nNenhuma publicação encontrada do Usuário ID {user_id}!")
        else:    
            print(f"\n=== {len(posts)} Publicações do Usuário ID {user_id} ===")
            for post in posts:
                display_post(post)        
    else:
        print("\nErro: Formato inesperado!", type(posts))

def get_post_by_id(post_id: int) -> None:
    post = api_request("GET", f"{BASE_URL}/{post_id}")

    if post is None:
        return
    elif isinstance(post, dict):
        if not post:
            print("\nNenhuma publicação encontrada!")
        else:
            print(f"\n=== Publicação ID {post_id} ===")
            display_post(post, True)
    else:
        print("\nErro: Formato inesperado!", type(post))

def create_post(title: str, body: str) -> None:
    new_post = {
        "title": title,
        "body": body,
        "userId": 11,
    }
    headers = {
        'Content-type': 'application/json; charset=UTF-8',
    }
    submit_post = api_request("POST", BASE_URL, json=new_post, headers=headers)

    if submit_post is None:
        print("Falha ao enviar!")
        return
    elif not isinstance(submit_post, dict):
        print("Erro no envio!")
        return

    print("\nPublicação enviada com sucesso!", submit_post)

def show_menu() -> None:
    while True:
        print("\n===== CONSULTA DE PUBLICAÇÕES =====")
        print("\n1 - Listar todas as publicações\n2 - Buscar publicações por usuário\n3 - Consultar publicação pelo ID\n4 - Enviar uma nova publicação\n5 - Buscar por título\n0 - Sair")
        print(10*"===")
        user_choice = input("\n***Escolha uma opção: ").strip()
        
        try:
            option = int(user_choice)

            if option == 1:
                list_posts()
            elif option == 2:
                user_id = input("\nDigite o ID do usuário para pesquisar: ").strip()
                validate_id = int(user_id)
                if validate_id <= 0:
                    raise ValueError("\nID inválido!")
                get_posts_by_user(validate_id)
            elif option == 3:
                post_id = input("\nDigite o ID da publicação para pesquisar: ").strip()
                validate_id = int(post_id)
                if validate_id <= 0:
                    raise ValueError("\nID inválido!")
                get_post_by_id(validate_id)
            elif option == 4:
                title = input("\nDigite o título da publicação: ").strip()
                body = input("\nDigite o conteúdo da publicação: ").strip()
                if len(title) > 2 and len(body) > 5:
                    create_post(title, body)
                else:
                    raise ValueError("\nTítulo ou conteúdo muito curto!")
            elif option == 5:
                search = input("\nDigite o título procurado: ").strip().lower()
                if len(search) < 2:
                    raise ValueError("\nBusca de título muito curto!")
                search_by_title(search)
            elif option == 0:
                print("\nFIM DO PROGRAMA!\n")
                break
            else:
                print("\nOpção inválida!")
        except ValueError as error:
            print("\nErro:", error)

def search_by_title(word: str) -> None:
    posts = api_request("GET", BASE_URL)

    if posts is None:
        return
    elif isinstance(posts, list):
        if not posts:
            print("\nNenhuma publicação encontrada!")
        else:
            found = [post for post in posts if word in (post.get("title") or "").lower()]
            if not found:
                print("\nNenhuma publicação encontrada!")
            else:
                print(f"\nBusca: {word} - Títulos encontrados: {len(found)}")
                print("\n=== Publicações ===")
                for item in found:
                    display_post(item, True)

if __name__ == "__main__":
    show_menu()