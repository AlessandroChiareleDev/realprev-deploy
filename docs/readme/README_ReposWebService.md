# Repositório WebService - Documentação

## Visão Geral
A funcionalidade Repositório WebService foi criada para armazenar e acompanhar todos os envios e retornos da webservice do eSocial S-2501.

## Estrutura da Tabela

A tabela `repos_web_service` contém os seguintes campos:

| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | Integer | Identificador único (auto-incremento) |
| cnpjEmpr | String | CNPJ do Empregador (opcional) |
| cpfTrab | String | CPF do Trabalhador (obrigatório, indexado) |
| processo | String | Número do Processo (obrigatório) |
| tipo | String | Tipo de operação: E=Envio, R=Retorno, D=Deleção |
| nrorecibo | String | Número do recibo |
| dtenvio | DateTime | Data e hora do envio |
| dtrecep | DateTime | Data e hora da recepção |
| status | String | Status: S=Sucesso, R=Rejeição |
| ocorr | String(300) | Ocorrências ou mensagens de erro |

## Endpoints da API

### 1. Criar Registro
```http
POST /repos-webservice/
Content-Type: application/json

{
  "cnpjEmpr": "12345678000100",
  "cpfTrab": "12345678901",
  "processo": "00000.0000.000.00.00-0",
  "tipo": "E",
  "nrorecibo": "123456",
  "dtenvio": "2025-12-19T10:30:00",
  "dtrecep": null,
  "status": "S",
  "ocorr": ""
}
```

### 2. Listar Todos os Registros
```http
GET /repos-webservice/
```

### 3. Buscar por CPF
```http
GET /repos-webservice/{cpf}
```

### 4. Atualizar Registro
```http
PUT /repos-webservice/{id}
Content-Type: application/json

{
  "cnpjEmpr": "12345678000100",
  "cpfTrab": "12345678901",
  "processo": "00000.0000.000.00.00-0",
  "tipo": "R",
  "nrorecibo": "123456",
  "dtenvio": "2025-12-19T10:30:00",
  "dtrecep": "2025-12-19T10:35:00",
  "status": "S",
  "ocorr": "Processado com sucesso"
}
```

### 5. Excluir Registro
```http
DELETE /repos-webservice/{id}
```

## Interface Frontend

A interface está disponível na aba **"Repositório WebService"** do formulário principal e possui:

### Funcionalidades:
- ✅ **Visualização em Planilha**: Todas as colunas da tabela exibidas
- ✅ **Filtro por CPF**: Campo de busca rápida por CPF do trabalhador
- ✅ **Adicionar Novo Registro**: Botão "+ Novo Registro" abre modal de criação
- ✅ **Editar Registro**: Botão "Editar" em cada linha
- ✅ **Excluir Registro**: Botão "Excluir" com confirmação
- ✅ **Formatação Visual**:
  - CPF formatado (999.999.999-99)
  - Data/hora no formato brasileiro (DD/MM/YYYY HH:MM)
  - Tags coloridas para Tipo (E/R/D)
  - Tags coloridas para Status (S/R)
  - Hover nas linhas para melhor visualização
  - Responsive design para mobile

### Modal de Criação/Edição:
O modal contém todos os campos da tabela com validação:
- Campos obrigatórios: CPF Trabalhador, Processo, Tipo, Status
- Campos opcionais: CNPJ Empregador, Nº Recibo, Datas, Ocorrências
- Seletor dropdown para Tipo (E/R/D)
- Seletor dropdown para Status (S/R)
- Campo datetime para datas de envio e recepção
- TextArea para ocorrências (máximo 300 caracteres)

## Arquivos Criados/Modificados

### Backend:
- ✅ `python-backend/models.py` - Classe ReposWebService
- ✅ `python-backend/schemas.py` - Schemas de validação
- ✅ `python-backend/main.py` - 5 endpoints CRUD
- ✅ `python-backend/create_repos_webservice_table.py` - Script de migração

### Frontend:
- ✅ `frontend/src/components/ReposWebService.js` - Componente React
- ✅ `frontend/src/MainForm.js` - Adicionada nova aba "repos"
- ✅ `frontend/src/App.css` - Estilos para tabela

## Como Usar

1. **Iniciar o Backend**:
   ```bash
   cd python-backend
   py -m uvicorn main:app --host 0.0.0.0 --port 8000
   ```

2. **Iniciar o Frontend**:
   ```bash
   cd frontend
   npm start
   ```

3. **Acessar a Aba**:
   - No formulário principal, clique na aba "Repositório WebService"
   - A tabela carregará automaticamente todos os registros
   - Use os filtros e botões conforme necessário

## Dicas de Uso

- **Acompanhamento de Envios**: Registre cada envio ao webservice com tipo "E"
- **Registro de Retornos**: Ao receber retorno, atualize com tipo "R" e preencha dtrecep
- **Controle de Erros**: Use o campo "ocorr" para registrar mensagens de erro ou observações
- **Busca Rápida**: O filtro por CPF facilita encontrar registros específicos
- **Histórico Completo**: Todos os registros ficam persistidos no banco de dados

## Melhorias Futuras Sugeridas

- [ ] Exportar dados para Excel/CSV
- [ ] Gráficos de acompanhamento (envios por dia, taxa de sucesso)
- [ ] Filtros adicionais (por período, por status, por tipo)
- [ ] Paginação para grandes volumes de dados
- [ ] Busca por número de processo
- [ ] Integração automática com envio do S-2501
