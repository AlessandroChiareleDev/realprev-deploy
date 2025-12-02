# Backend Python da Aplicação S-2501

Backendprojeto S-2501, desenvolvido em Python com FastAPI.

## Visão Geral

Este backend é responsável principalmente pelo sistema de autenticação de usuários (registro e login) e por fornecer dados auxiliares para o frontend, como a lista de Códigos de Receita (CR).

## Estrutura e Tecnologias

- **Framework**: FastAPI, um framework web moderno e de alta performance para a construção de APIs em Python.
- **ORM**: SQLAlchemy para a modelagem dos dados e interação com o banco de dados.
- **Validação de Dados**: Pydantic para a definição de schemas de dados, garantindo a validação e serialização automática.
- **Autenticação**: Implementa um sistema de autenticação baseado em tokens JWT (JSON Web Tokens) com OAuth2.
- **Banco de Dados**: SQLite.

- **Estrutura de Arquivos**:
    - `main.py`: O arquivo principal que define a aplicação FastAPI, os endpoints da API e a lógica de autenticação.
    - `models.py`: Define os modelos de dados do SQLAlchemy, que representam as tabelas do banco de dados.
    - `schemas.py`: Define os schemas do Pydantic, que são usados para validar os dados de entrada e formatar os dados de saída da API.
    - `database.py`: Configura a conexão com o banco de dados SQLAlchemy.

## API Endpoints

### Autenticação

- `POST /register`: Registra um novo usuário. O primeiro usuário registrado recebe o papel de `admin`.
- `POST /token`: Autentica um usuário e retorna um token de acesso JWT.
- `GET /users/me/`: Retorna as informações do usuário atualmente autenticado.

### Dados Auxiliares

- `GET /tabcrprev/`: Retorna uma lista de todos os Códigos de Receita (CR) e suas descrições, utilizados para preencher listas de seleção no frontend.

## Como Executar

Para executar este backend, você precisará ter o Python e o `pip` instalados.

1. **Instalar as dependências**:
   Navegue até o diretório `python-backend` e instale as bibliotecas necessárias:
   ```sh
   pip install -r requirements.txt
   ```

2. **Iniciar o servidor**:
   Execute o seguinte comando para iniciar a aplicação com o servidor Uvicorn:
   ```sh
   uvicorn main:app --reload
   ```

   O servidor será iniciado, e a API estará disponível em `http://127.0.0.1:8000`.
