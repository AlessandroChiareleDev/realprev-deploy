# PROMPT PARA INICIAR A MIGRAÇÃO MongoDB → SQLite

> **INSTRUÇÕES**: Copie TUDO abaixo (do "---" até o final) e cole como primeira mensagem numa nova janela do Copilot. Antes de colar, arraste o arquivo `docs/CONTEXTO_MIGRACAO_NOVA_JANELA.md` para o chat como attachment.

---

## O PROMPT:

```
Preciso que você execute uma migração do sistema eSocial de MongoDB para SQLite-only.

LEIA INTEIRAMENTE o arquivo anexado `CONTEXTO_MIGRACAO_NOVA_JANELA.md` — ele contém:
- Todas as decisões já tomadas (NÃO pergunte de novo)
- Os 8 modelos SQLAlchemy para criar
- Os 27 pontos de alteração no main.py
- Os outros arquivos que precisam mudar
- O checklist de execução etapa por etapa

REGRAS:
1. Estamos na branch `feature/embelezamento-s2500-wizard` (Supabase). 
   PRIMEIRO: mude para `main` e crie a branch `feature/mongodb-to-sqlite`
2. Trabalhe ETAPA POR ETAPA conforme o checklist do MD
3. Após cada etapa, TESTE que o backend inicia sem erro
4. NÃO altere as 42 tabelas SQLite existentes
5. NÃO migre dados — banco limpo
6. Quando converter endpoints, mantenha a MESMA interface de resposta JSON 
   (para o frontend não quebrar)
7. Use `str(draft.id)` no response para o campo `_id` (era ObjectId, agora Integer como string)
8. formData: `json.dumps()` ao salvar, `json.loads()` ao ler

COMECE pela ETAPA 1 (Setup):
1. git checkout main
2. git checkout -b feature/mongodb-to-sqlite
3. Backup do s2501.db
4. Me confirme que está na branch certa

Depois vá para ETAPA 2 (adicionar modelos no models.py).

Aguarde meu OK entre cada etapa antes de avançar.
```

---

## ALTERNATIVA: PROMPT COMPLETO SEM ATTACHMENT

Se não quiser anexar o MD, use este prompt que contém tudo inline:

```
Preciso que você execute uma migração do sistema eSocial de MongoDB para SQLite-only.
Abaixo está todo o contexto. LEIA TUDO antes de agir.

## DECISÕES TOMADAS
- Dados MongoDB: NÃO migrar, começar limpo
- Tabelas novas: direto no s2501.db existente
- formData S-2500: guardar como JSON Text
- Branch: criar `feature/mongodb-to-sqlite` a partir da `main`
- Banco: manter nome s2501.db
- Scheduler: precisa funcionar 100%
- Execução: etapa por etapa
- Frontend: verificar IDs
- Modelos: adicionar no models.py existente
- TTL: verificar na leitura + cleanup periódico
- IDs: Integer + coluna mongo_id
- Async→Sync: converter para sync

## TABELAS NOVAS (8 classes SQLAlchemy no models.py)
1. S2500Draft - rascunhos S-2500 (form_data JSON, status, XMLs, metadados)
2. SerproCacheCNPJ - cache CNPJ (cnpj unique, data JSON, cached_at)
3. SerproCacheCPF - cache CPF (cpf unique, data JSON, cached_at)
4. SerproCacheSimples - cache Simples (cnpj unique, data JSON)
5. SerproCacheCAEPF - cache CAEPF (cpf unique, data JSON)
6. S2500WorkerCache - cache workers (cpf+company_id unique, worker_data JSON, expires_at)
7. CPFConsultaExtra - consultas extras (cpf unique, caepf JSON, simples JSON)
8. EsocialEvent - eventos scheduler (event_id unique, draft_id, status, XMLs)

## ARQUIVOS QUE MUDAM
- python-backend/main.py → 27 pontos (remover MongoDB, converter endpoints)
- python-backend/models.py → +8 classes novas
- python-backend/scheduler_s2500.py → PyMongo → SQLAlchemy
- python-backend/services/caepf_simples_service.py → Motor async → sync
- python-backend/routes/consulta_extra.py → Motor async → sync
- python-backend/services/serpro_service.py → remover SerproCacheService

## ARQUIVOS PARA DELETAR (no final)
- python-backend/mongodb_config.py
- python-backend/mongodb_safe.py
- python-backend/create_admin_user_mongodb.py

## ENDPOINTS MONGODB (27 pontos de alteração no main.py)
- 10 endpoints S-2500 drafts (GET/POST/DELETE, linhas ~2785-4135)
- 3 endpoints cache worker (linhas ~4310-4458)
- 4 endpoints SERPRO cache (linhas ~4483-4872)
- 4 pontos startup/shutdown/status
- 1 bloco Simples no save empresa (~linha 695)
- 5 endpoints consulta_extra (no router separado)

## PADRÃO DE CONVERSÃO
collection.find(query) → db.query(Model).filter(...)
collection.find_one() → db.query(Model).filter(...).first()
collection.insert_one(doc) → db.add(Model(**data)); db.commit()
collection.update_one(q, {"$set":d}) → query.update(d); db.commit()
ObjectId(draft_id) → int(draft_id)
str(doc["_id"]) → str(draft.id)

## REGRAS
1. Mude para `main`, crie branch `feature/mongodb-to-sqlite`
2. Etapa por etapa, testar cada uma
3. NÃO alterar 42 tabelas existentes
4. NÃO migrar dados
5. Manter mesma interface JSON nas respostas
6. str(draft.id) para o campo _id
7. json.dumps() ao salvar formData, json.loads() ao ler
8. Cache TTL: (utcnow() - cached_at).days < 90

## DOCUMENTO DETALHADO
Leia `docs/PLANO_MIGRACAO_MONGODB_PARA_SQLITE.md` para detalhes completos.

COMECE pela ETAPA 1 (Setup):
git checkout main → git checkout -b feature/mongodb-to-sqlite → backup s2501.db
Confirme que está na branch certa e aguarde meu OK.
```

---

## 💡 DICAS DE USO

1. **Melhor opção**: Use o primeiro prompt + arraste o `CONTEXTO_MIGRACAO_NOVA_JANELA.md` como attachment
2. Se a janela perder contexto no meio, cole novamente o attachment e diga "continue da ETAPA X"
3. Cada etapa deve ser confirmada com "OK" ou "continue" antes da próxima
4. Se algo der errado: `git checkout main` restaura tudo
5. O plano completo com todos os detalhes está em `docs/PLANO_MIGRACAO_MONGODB_PARA_SQLITE.md`
