# Frontend da Aplicação S-2501

Aplicação frontend para o projeto S-2501, desenvolvida com React.

## Visão Geral

A interface permite aos usuários preencher um formulário detalhado com as informações do evento S-2501 do eSocial. A aplicação inclui funcionalidades de autenticação (Login/Registro) e uma rota protegida para o formulário principal.

O formulário é dinâmico e reage às entradas do usuário, como a geração de períodos de cálculo de tributos com base nas datas de início e fim do processo.

## Componentes Principais

- `App.js`: O componente raiz que gerencia a navegação e as rotas da aplicação. Utiliza `react-router-dom` para definir as rotas públicas (`/login`, `/register`) e a rota privada (`/`) que renderiza o formulário principal.
- `MainForm.js`: O coração da aplicação. Contém o formulário completo do S-2501, com toda a lógica de estado, validação de campos, formatação de dados e interações dinâmicas.
- `Login.js` e `Register.js`: Componentes para autenticação de usuários.
- Componentes de Campo (`InputField`, `SelectField`, `TextAreaField`): Componentes reutilizáveis que encapsulam os campos do formulário para manter o código limpo e consistente.

## Estado e Lógica

- O estado principal do formulário é gerenciado no componente `MainForm.js` usando o hook `useState`.
- O hook `useEffect` é utilizado para:
    - Buscar dados externos (como os códigos de receita da API do `python-backend`).
    - Gerenciar o foco nos campos do formulário para melhorar a experiência do usuário.
    - Gerar dinamicamente os períodos de cálculo de tributos quando as datas de início e fim são preenchidas.
- Funções de formatação são usadas para aplicar máscaras a campos como CPF, CNPJ, datas e valores monetários.

## Como Executar

1. **Instalar as dependências**:
   Navegue até o diretório `frontend` e execute o comando:
   ```sh
   npm install
   ```

2. **Iniciar o servidor de desenvolvimento**:
   Após a instalação, execute o seguinte comando para iniciar a aplicação em modo de desenvolvimento:
   ```sh
   npm start
   ```

   Isso abrirá a aplicação no seu navegador, geralmente em `http://localhost:3000`.

## Scripts Disponíveis

- `npm start`: Inicia a aplicação em modo de desenvolvimento.
- `npm test`: Executa os testes.
- `npm run build`: Gera a versão de produção da aplicação na pasta `build`.
- `npm run eject`: Expõe as configurações do `Create React App` (ação irreversível).