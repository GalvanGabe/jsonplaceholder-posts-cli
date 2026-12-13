import requests

url = "https://jsonplaceholder.typicode.com/posts"

def requisicao_api(metodo: str, endpoint: str, **kwargs):
    try:
        resposta = requests.request(metodo, endpoint, timeout=5, **kwargs)
        resposta.raise_for_status()
        return resposta.json()
    except requests.exceptions.Timeout:
        print("\nTempo excedido!")
    except requests.exceptions.ConnectionError:
        print("\nFalha na conexão!")
    except requests.exceptions.HTTPError as erro:
        print(f"\nErro HTTP na resposta: {erro}")
    except ValueError:
        print("\nJSON inválido!")
    except requests.exceptions.RequestException as erro:
        print(f"\nErro de requisição: {erro}")
    return None

def exibir_publicacao(publicacao: dict, exibir_usuario: bool = False):
    if exibir_usuario:
        print(f"\nUserID: {publicacao.get('userId', 'N/A')}")

    print(f"\nID: {publicacao.get('id', 'N/A')}")
    print(f"Título: {publicacao.get('title', 'N/A')}")
    print(f"Conteúdo: {publicacao.get('body', 'N/A')}")

def listar_publicacoes():
    publicacoes = requisicao_api("GET", url)

    if publicacoes is None:
        return
    elif isinstance(publicacoes, list):
        if not publicacoes:
            print("\nNenhuma publicação encontrada!")
        else:
            print(f"\n=== Publicações - qtd:{len(publicacoes)} ===")
            for publicacao in publicacoes:
                exibir_publicacao(publicacao)
    else:
        print("\nFormato inesperado!", type(publicacoes))

def buscar_por_usuario(id_usuario: int):
    parametros = {
            "userId": id_usuario
        }
    publicacoes = requisicao_api("GET", url, params=parametros)

    if publicacoes is None:
        return
    elif isinstance(publicacoes, list):
        if not publicacoes:
            print(f"\nNenhuma publicação encontrada do Usuário ID {id_usuario}!")
        else:    
            print(f"\n=== {len(publicacoes)} Publicações do Usuário ID {id_usuario} ===")
            for publicacao in publicacoes:
                exibir_publicacao(publicacao)        
    else:
        print("\nFormato inesperado!", type(publicacoes))

def consultar_por_id(pub_id: int):
    publicacao = requisicao_api("GET", f"{url}/{pub_id}")

    if publicacao is None:
        return
    elif isinstance(publicacao, dict):
        if not publicacao:
            print("\nNenhuma publicação encontrada!")
        else:
            print(f"\n=== Publicação ID {pub_id} ===")
            exibir_publicacao(publicacao, True)
    else:
        print("\nFormato inesperado!", type(publicacao))

def criar_publicacao(titulo: str, conteudo: str):
    nova_publicacao = {
        "title": titulo,
        "body": conteudo,
        "userId": 11,
    }
    cabecalhos = {
        'Content-type': 'application/json; charset=UTF-8',
    }
    enviar_publicacao = requisicao_api("POST", url, json=nova_publicacao, headers=cabecalhos)

    if enviar_publicacao is None:
        print("Falha ao enviar!")
        return
    elif not isinstance(enviar_publicacao, dict):
        print("Erro no envio!")
        return

    print("\nPublicação enviada com sucesso!", enviar_publicacao)

def exibir_menu():
    while True:
        print("\n===== CONSULTA DE PUBLICAÇÕES =====")
        print("\n1 - Listar todas as publicações\n2 - Buscar publicações por usuário\n3 - Consultar publicação pelo ID\n4 - Enviar uma nova publicação\n5 - Buscar por título\n0 - Sair")
        print(10*"===")
        escolha_usuario = input("\n***Escolha uma opção: ").strip()
        
        try:
            opcao = int(escolha_usuario)

            if opcao == 1:
                listar_publicacoes()
            elif opcao == 2:
                id_usuario = input("\nDigite o ID do usuário para pesquisar: ").strip()
                id_valido = int(id_usuario)
                if id_valido <= 0:
                    raise ValueError("\nID inválido!")
                buscar_por_usuario(id_valido)
            elif opcao == 3:
                id_publicacao = input("\nDigite o ID da publicação para pesquisar: ").strip()
                id_valido = int(id_publicacao)
                if id_valido <= 0:
                    raise ValueError("\nID inválido!")
                consultar_por_id(id_valido)
            elif opcao == 4:
                titulo = input("\nDigite o título da publicação: ").strip()
                conteudo = input("\nDigite o conteúdo da publicação: ").strip()
                if len(titulo) > 2 and len(conteudo) > 5:
                    criar_publicacao(titulo, conteudo)
                else:
                    raise ValueError("\nTítulo ou conteúdo muito curto!")
            elif opcao == 5:
                busca = input("\nDigite o título procurado: ").strip().lower()
                if len(busca) < 2:
                    raise ValueError("\nBusca de título muito curto!")
                busca_titulo(busca)
            elif opcao == 0:
                print("\nFIM DO PROGRAMA!\n")
                break
            else:
                print("\nOpção inválida!")
        except ValueError as erro:
            print("\nErro:", erro)

def busca_titulo(palavra: str):
    publicacoes = requisicao_api("GET", url)

    if publicacoes is None:
        return
    elif isinstance(publicacoes, list):
        if not publicacoes:
            print("\nNenhuma publicação encontrada!")
        else:
            encontrados = [publicacao for publicacao in publicacoes if palavra in (publicacao.get("title") or "").lower()]
            if not encontrados:
                print("\nNenhuma publicação encontrada!")
            else:
                print(f"\nBusca: {palavra} - Títulos encontrados: {len(encontrados)}")
                print("\n=== Publicações ===")
                for item in encontrados:
                    exibir_publicacao(item, True)

if __name__ == "__main__":
    exibir_menu()