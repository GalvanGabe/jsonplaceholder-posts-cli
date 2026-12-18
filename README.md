# JSONPlaceholder Posts CLI

CLI interativo em Python para consultar e enviar publicações usando a API pública do [JSONPlaceholder](https://jsonplaceholder.typicode.com/), com formatação visual no terminal via `rich`.

## Funcionalidades

- **Listar publicações:** Exibe todas as publicações com paginação interativa (`10` por página).
- **Buscar por usuário:** Filtra publicações de um `userId` específico.
- **Consultar por ID:** Busca uma publicação individual pelo seu ID.
- **Criar publicação:** Envia uma nova publicação (`POST`) com validação básica de título e conteúdo.
- **Buscar por título:** Filtra publicações que contenham o termo informado no título.

## Estrutura do projeto

```text
jsonplaceholder-posts-cli/
├── main.py
├── requirements.txt
└── tests/
    ├── __init__.py
    └── test_cli.py
```

## Como executar

1. Clone o repositório e acesse a pasta do projeto:

   ```bash
   git clone <url-do-repositorio>
   cd jsonplaceholder-posts-cli
   ```

2. Crie e ative o ambiente virtual:

   ```bash
   python -m venv .venv
   source .venv/Scripts/activate   # Windows (MINGW64 / Git Bash)
   # ou: .venv\Scripts\activate      # Windows (CMD / PowerShell)
   ```

3. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

4. Execute o CLI:

   ```bash
   python main.py
   ```

## Testes

A suíte de testes utiliza `unittest` e mocks para simular respostas HTTP, entradas do usuário (`input`) e saída do terminal (`sys.stdout`) sem depender de rede real.

```bash
python -m unittest discover -s tests -v
```

## Observações

- O **JSONPlaceholder** é uma API de testes: requisições `POST` retornam resposta simulada (como `id: 101`), mas não persistem novos registros no servidor.
- Certifique-se de rodar os comandos com o ambiente virtual (`.venv`) ativado para utilizar as dependências instaladas.