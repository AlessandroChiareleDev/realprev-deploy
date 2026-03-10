# Correção: Migração "drafts" → "processos" no S-2500

**Data:** 09/03/2026  
**Arquivos afetados:** 8 (2 backend + 6 frontend)  
**Severidade:** Bloqueante (impedia carregar registros no Repositório S-2500 e no modal Gerar XML)

---

## Erros Reportados

1. **Repositório WebService S-2500**: `Erro ao carregar registros: Method Not Allowed`
2. **Modal Gerar XML S-2500**: "Nenhum rascunho encontrado" + "Carregando trabalhadores..." infinito

## Causa Raiz

Após o merge da branch `feature/s2500-sem-draft` (que removeu o conceito de "drafts" e adotou "processos"), o frontend foi atualizado para chamar `GET /api/s2500/processos`, mas:

1. **Backend** — só existia `POST /api/s2500/processos` (criar processo). O `GET` só existia em `/api/s2500/drafts`  
   → Resultado: **405 Method Not Allowed**

2. **Frontend** — acessava `response.data.drafts` como chave da resposta, mas esse era o nome antigo  
   → Resultado: array vazio, "Nenhum rascunho encontrado"

## Correção Aplicada

### Backend (`main.py`)

| Antes | Depois |
|-------|--------|
| `GET /api/s2500/drafts` (rota principal) | `GET /api/s2500/processos` (rota principal) |
| `GET /api/s2500/processos` (não existia) | `GET /api/s2500/drafts` (alias legado) |
| Resposta: `{"drafts": [...]}` | Resposta: `{"processos": [...]}` |

### Frontend (6 arquivos)

| Arquivo | Mudanças |
|---------|----------|
| `Employees.js` | URL `/drafts` → `/processos`, `.data.drafts` → `.data.processos` |
| `ReposWebServiceS2500.js` | 6x `.data.drafts` → `.data.processos` |
| `ReposWebService.js` | URL + 6x `.data.drafts` → `.data.processos` |
| `S2500Selector.js` | URL + `.data.drafts` → `.data.processos` |
| `Step8XMLGeneration.js` | URL + `.data.drafts` → `.data.processos` |
| `WizardS2500.js` | URL + `.data.drafts` → `.data.processos` |

## Compatibilidade

A rota legada `GET /api/s2500/drafts` foi mantida como alias que redireciona para `GET /api/s2500/processos`. Isso garante que testes antigos (`tests_fase7.py`, `_baseline_tests.py`) continuem funcionando.

## Verificação

```
GET /api/s2500/processos → 401 (auth required, não mais 405) ✅
GET /api/s2500/drafts    → 401 (alias funcional) ✅
```

---

## Correção Adicional: Remoção do Status "RA" (Rascunho)

### Problema

A legenda oficial do Repositório WebService S-2500 é:

> **G = Gerado | A = Assinado | S = Enviado com Sucesso | PS = Processado com Sucesso | RJ = Rejeitado | E = Erro**

Porém, processos com status `"rascunho"` apareciam no repositório com código **"RA"**, que não faz parte da legenda. Rascunhos não devem aparecer no repositório — somente após a geração do XML S-2500.

### Alterações (`ReposWebServiceS2500.js`)

1. **Mapa de status** — `rascunho`/`draft` agora mapeiam para `'G'` (fallback seguro caso apareçam):
   ```javascript
   const statusMap = {
       'rascunho': 'G',
       'draft': 'G',
       'generated': 'G',
       'signed': 'A',
       'sent': 'S',
       'processed': 'PS',
       'rejected': 'RJ',
       'error': 'E'
   };
   ```

2. **Filtro do repositório** — processos com status `rascunho` ou `draft` são **excluídos** da listagem:
   ```javascript
   let filteredProcessos = allProcessos.filter(d => 
       d.status !== 'rascunho' && d.status !== 'draft'
   );
   ```

3. **Legenda** — restaurada sem "RA":
   ```
   G = Gerado | A = Assinado | S = Enviado com Sucesso | PS = Processado com Sucesso | RJ = Rejeitado | E = Erro
   ```

4. **Cor do badge** — entrada `RA` removida do mapa de cores (não é mais necessária).

---

## Correção Adicional: Database Locked ao Gerar XML S-2500

### Problema

Ao gerar o XML S-2500, ocorria erro:

```
sqlite3.OperationalError: database is locked
[SQL: INSERT INTO s2500_repos_web_service ...]
```

### Causa Raiz

1. **DB Browser for SQLite aberto** — mantém lock exclusivo no `s2501.db`, impedindo escritas do backend
2. **Sem `busy_timeout`** — o SQLite falhava imediatamente ao encontrar lock, sem esperar

### Correção (`database.py`)

Adicionado `PRAGMA busy_timeout=30000` (30 segundos) na conexão. Agora o SQLite espera até 30s por um lock antes de falhar:

```python
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA busy_timeout=30000")
    cursor.close()
```

### Recomendação

Fechar o **DB Browser for SQLite** antes de operar o sistema (gerar XML, salvar dados, etc.).

---

## Correção Adicional: `'S2500IdeEstab' object has no attribute 'abono'`

### Problema

Ao clicar "Gerar XML" no S-2500, o sistema retornava erro:

```
AttributeError: 'S2500IdeEstab' object has no attribute 'abono'
```

### Causa Raiz

No arquivo `comparador_dados.py` (função `comparar_dados_s2500`), a linha 119 acessava `estab.abono` (singular), mas o modelo `S2500IdeEstab` define o atributo como `abonos` (plural) — trata-se de um **relationship** para a tabela `s2500_abonos`, não de um campo escalar.

O erro ocorria **antes** da geração do XML, na etapa de comparação de dados (que verifica se houve alterações para decidir se regenera o XML).

### Correção (`comparador_dados.py`, linha 119)

| Antes | Depois |
|-------|--------|
| `"abono": estab.abono or ''` | `"abonos": [{"anoBase": a.anoBase or ''} for a in estab.abonos] if estab.abonos else []` |

O campo agora serializa corretamente a lista de abonos do relationship SQLAlchemy, incluindo o `anoBase` de cada registro.
