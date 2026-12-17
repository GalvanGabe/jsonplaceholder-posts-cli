import requests
from rich import print

BASE_URL = "https://jsonplaceholder.typicode.com/posts"

def api_request(method: str, endpoint: str, **kwargs) -> list | dict | None:
    try:
        response = requests.request(method, endpoint, timeout=5, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        print("\n[red]Tempo limite excedido (5s). Tente novamente em instantes.[/red]")
    except requests.exceptions.ConnectionError:
        print("\n[red]Falha na conexão. Verifique sua internet e tente novamente.[/red]")
    except requests.exceptions.HTTPError as error:
        status = error.response.status_code if error.response is not None else "desconhecido"
        print(f"\n[red]Erro HTTP ({status}) na resposta da API: {error}[/red]")
    except ValueError:
        print("\n[red]Resposta inválida: o servidor não retornou um JSON válido.[/red]")
    except requests.exceptions.RequestException as error:
        print(f"\n[red]Erro inesperado na requisição: {error}[/red]")
    return None

def display_post(payload: dict, show_user: bool = False) -> None:
    if show_user:
        print(f"\n[green]UserID: {payload.get('userId', 'N/A')}[/green]")

    print(f"\n[green]ID: {payload.get('id', 'N/A')}[/green]")
    print(f"[bold cyan]Título: {payload.get('title', 'N/A')}[/bold cyan]")
    print(f"[bold white]Conteúdo: {payload.get('body', 'N/A')}[/bold white]")

def paginate_posts(posts: list[dict], page_size: int = 10, show_user: bool = False) -> None:
    total = len(posts)

    for start in range(0, total, page_size):
        batch = posts[start : start + page_size]

        for post in batch:
            display_post(post, show_user=show_user)

        shown = start + len(batch)
        remaining = total - shown

        if remaining <= 0:
            break

        next_count = min(page_size, remaining)
        choice = input(f"\nExibindo {shown} de {total}. Deseja ver mais {next_count} publicações? (s/n): ").strip().lower()

        if choice != "s":
            break

def list_posts() -> None:
    posts = api_request("GET", BASE_URL)

    if posts is None:
        return
    elif isinstance(posts, list):
        if not posts:
            print("\n[yellow]Nenhuma publicação encontrada![/yellow]")
        else:
            print(f"\n[green]=== Publicações - qtd: {len(posts)} ===[/green]")
            paginate_posts(posts, show_user=False)
    else:
        print(f"\n[red]Erro: Formato inesperado! {type(posts)}[/red]")

def get_posts_by_user(user_id: int) -> None:
    params = {
            "userId": user_id
        }
    posts = api_request("GET", BASE_URL, params=params)

    if posts is None:
        return
    elif isinstance(posts, list):
        if not posts:
            print(f"\n[yellow]Nenhuma publicação encontrada do Usuário ID {user_id}![/yellow]")
        else:    
            print(f"\n[green]=== {len(posts)} Publicações do Usuário ID {user_id} ===[/green]")
            paginate_posts(posts, show_user=False)       
    else:
        print(f"\n[red]Erro: Formato inesperado! {type(posts)}[/red]")

def get_post_by_id(post_id: int) -> None:
    post = api_request("GET", f"{BASE_URL}/{post_id}")

    if post is None:
        return
    elif isinstance(post, dict):
        if not post:
            print("\n[yellow]Nenhuma publicação encontrada![/yellow]")
        else:
            print(f"\n[green]=== Publicação ID {post_id} ===[/green]")
            display_post(post, True)
    else:
        print(f"\n[red]Erro: Formato inesperado! {type(post)}[/red]")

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
        print("[red]Falha ao enviar![/red]")
        return
    elif not isinstance(submit_post, dict):
        print("[red]Erro no envio![/red]")
        return

    print(f"\n[green]Publicação enviada com sucesso! {submit_post}[/green]")

def search_by_title(word: str) -> None:
    posts = api_request("GET", BASE_URL)

    if posts is None:
        return
    elif isinstance(posts, list):
        if not posts:
            print("\n[yellow]Nenhuma publicação encontrada![/yellow]")
        else:
            found = [post for post in posts if word in (post.get("title") or "").lower()]
            if not found:
                print("\n[yellow]Nenhuma publicação encontrada![/yellow]")
            else:
                print(f"\n[green]Busca: {word} - Títulos encontrados: {len(found)}[/green]")
                print("\n[green]=== Publicações ===[/green]")
                paginate_posts(found, show_user=True)

def show_menu() -> None:
    while True:
        print("\n[bold magenta]===== CONSULTA DE PUBLICAÇÕES =====[/bold magenta]")
        print("\n1 - Listar todas as publicações\n2 - Buscar publicações por usuário\n3 - Consultar publicação pelo ID\n4 - Enviar uma nova publicação\n5 - Buscar por título\n0 - Sair")
        print("[blue]" + ("===" * 10) + "[/blue]")
        user_choice = input("\nEscolha uma opção: ").strip()
        
        try:
            option = int(user_choice)

            if option == 1:
                list_posts()
            elif option == 2:
                user_id = input("\nDigite o ID do usuário para pesquisar: ").strip()
                validate_id = int(user_id)
                if validate_id <= 0:
                    raise ValueError("ID inválido!")
                get_posts_by_user(validate_id)
            elif option == 3:
                post_id = input("\nDigite o ID da publicação para pesquisar: ").strip()
                validate_id = int(post_id)
                if validate_id <= 0:
                    raise ValueError("ID inválido!")
                get_post_by_id(validate_id)
            elif option == 4:
                title = input("\nDigite o título da publicação: ").strip()
                body = input("\nDigite o conteúdo da publicação: ").strip()
                if len(title) > 2 and len(body) > 5:
                    create_post(title, body)
                else:
                    raise ValueError("Título ou conteúdo muito curto!")
            elif option == 5:
                search = input("\nDigite o título procurado: ").strip().lower()
                if len(search) < 2:
                    raise ValueError("Busca de título muito curto!")
                search_by_title(search)
            elif option == 0:
                print("\n[yellow]FIM DO PROGRAMA![/yellow]\n")
                break
            else:
                print("\n[yellow]Opção inválida![/yellow]")
        except ValueError as error:
            print(f"\n[red]Erro: {error}[/red]")
        
if __name__ == "__main__":
    show_menu()