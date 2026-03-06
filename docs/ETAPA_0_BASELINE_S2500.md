# ETAPA 0 — Observação e Baseline do Sistema S-2500

**Data**: 2026-03-06  
**Fase**: ANTES do refactor (eliminação de drafts)  
**Branch**: `feature/s2500-sem-draft` (código novo está em `git stash`)

---

## 1. Estado Atual do Banco de Dados

### 1.1 Tabelas S-2500 — Estado Final (após reparo e migração)

| Tabela | Registros | Status |
|--------|-----------|--------|
| `s2500_drafts` | 7 | ✅ Reparada (draft #1 perdido) |
| `s2500_ide_evento` | 8 | ✅ OK |
| `s2500_ide_empregador` | 8 | ✅ OK |
| `s2500_info_processo` | 8 | ✅ OK |
| `s2500_ide_trab` | 8 | ✅ OK |
| `s2500_info_contr` | 8 | ✅ OK |
| `s2500_ide_estab` | 7 | ✅ Migrada do form_data JSON |
| `s2500_ide_periodo` | 44 | ✅ Migrada do form_data JSON |
| `s2500_remuneracao` | 1 | ✅ Migrada do form_data JSON |
| `s2500_worker_cache` | 7 | ✅ OK |

### 1.2 Corrupção do Banco

O `PRAGMA integrity_check` retorna múltiplos erros:
- `Tree 18 page 18 cell 0: invalid page number 422` (e mais ~15 erros similares)
- Páginas não utilizadas: 150, 173-175, 179, 347-348, 360, 362, 370, 373

**Impacto direto**: Qualquer query que toca a tabela `s2500_drafts` falha com 500.

### 1.3 Tabelas que NÃO existiam antes do restart

As tabelas `s2500_ide_estab`, `s2500_ide_periodo` e `s2500_remuneracao` estão definidas no `models.py` mas **nunca tinham sido criadas** no banco. O `Base.metadata.create_all()` as criou ao iniciar o servidor, mas com 0 registros.

Isso explica por que o `_sync_s2500_draft_to_tables()` funciona parcialmente — ele tenta deletar/inserir nessas tabelas mas elas não existiam antes.

### 1.4 Dados nos Drafts Existentes

| Draft | CPF | Nome | Processo | Empresa |
|-------|-----|------|----------|---------|
| 1 | 17610623873 | MARCIO TEIXEIRA DA SILVA | 0012604-07.2022.5.15.0122 | 95591723000119 |
| 2 | 89259378249 | DENIS DAFERSON LIMA BARBOSA | 0000755-10.2025.5.08.0128 | 33890542000136 |
| 3 | 89259378249 | DENIS DAFERSON LIMA BARBOSA | 0000755-10.2025.5.08.0128 | 33890542000136 |
| 4 | 01064093523 | MARGARETE NEVES DA COSTA | 1000197-02.2024.5.02.0038 | 09332337870 |
| 5 | 11634750845 | DOMINGOS RIBEIRO DE SOUSA | 1000646-12.2023.5.02.0323 | 05969071000110 |
| 6 | 43042378888 | IAGO CARVALHO DE OLIVEIRA | (vazio) | 95591723000119 |
| 7 | (vazio) | (vazio) | (vazio) | (vazio) |
| 8 | 43042378888 | IAGO CARVALHO DE OLIVEIRA | (vazio) | 00882430000184 |

---

## 2. Fluxo Atual do Sistema

### 2.1 SAVE (POST /api/s2500/draft)

```
Frontend (WizardS2500.js)
  → useAutoSave.js → POST formData completo como JSON blob
    → Backend recebe {company_id, employee_id, formData, status}
      ① Busca draft existente por company_id + employee_id + nr_proc_trab
      ② Se existe: ATUALIZA form_data JSON + campos denormalizados
      ③ Se não: CRIA novo S2500Draft com form_data JSON
      ④ Atualiza S2500WorkerCache (CPF → dados para S-2501)
      ⑤ Chama _sync_s2500_draft_to_tables():
         - DELETE ALL em todas as tabelas normalizadas para esse draft_id
         - INSERT tudo de novo (full delete+insert a cada save)
      ⑥ Retorna {success: true, draft_id: X}
```

### 2.2 LOAD (GET /api/s2500/draft/{id})

```
Backend
  ① Query S2500Draft por ID (FALHA se corrupto)
  ② Se draft existe:
     → Chama _reconstruct_form_data_from_tables()
       - Lê S2500IdeEvento por draft_id
       - Se NÃO tem dados normalizados → fallback para JSON blob (form_data)
       - Se TEM → reconstrói formData completo de todas as tabelas
       - Preserva xmlGerado e validacao do JSON blob (não estão normalizados)
  ③ Retorna {formData: {...}, id, status, etc}
```

### 2.3 GENERATE (POST /api/s2500/generate/{id})

```
Backend
  ① Query S2500Draft por ID
  ② Se já existe XML válido → compara com dados atuais (hash)
     - Se SEM alterações → 409 "XML já existe"
     - Se COM alterações → permite regenerar
  ③ Validações:
     - Campos obrigatórios (dtSent, ufVara, etc.)
     - compIni vs dtAdm (regra XSD 1762)
     - Auto-retificação se nr_recibo existente
  ④ Lê dados das tabelas normalizadas (NÃO do JSON blob)
  ⑤ Gera XML via xml_generator
  ⑥ Salva XML no draft (form_data JSON + xml_gerado coluna)
```

### 2.4 LIST (GET /api/s2500/drafts)

```
Backend
  ① Query S2500Draft com filtros (company_id, employee_id, cpf)
  ② Converte via _draft_to_dict() — NÃO inclui formData completo
  ③ Retorna lista resumida
```

---

## 3. Resultados dos Testes Baseline

### 3.1 Testes de API

| Teste | Endpoint | Status | Resultado |
|-------|----------|--------|-----------|
| T01 | GET /api/s2500/drafts | 500 ❌ | `database disk image is malformed` |
| T02 | GET /api/s2500/drafts?company_id=3 | 500 ❌ | Idem |
| T03 | GET /api/s2500/draft/1 | 500 ❌ | Idem (draft antigo) |
| T04 | GET /api/s2500/draft/999 | 404 ✅ | Correto (não existe) |
| T05 | GET /api/s2500/draft/by-cpf/... | 500 ❌ | Idem |
| T06 | POST /api/s2500/draft (criar) | 200 ✅ | Draft criado (id=9) |
| T07 | GET /api/s2500/draft/9 (novo) | 200 ✅ | Leitura OK das tabelas normalizadas |
| T08 | POST /api/s2500/draft (update) | 200 ✅ | Nome atualizado, 2 períodos |
| T09 | GET /api/s2500/draft/9 (verificar) | 200 ✅ | Dados corretos após update |
| T10 | POST /api/s2500/generate/9 | 200 ✅ | XML retornado (vazio — dados de teste incompletos) |
| T11 | DELETE /api/s2500/draft/9 | 200 ✅ | Deletado com sucesso |
| T12 | GET /api/s2500/draft/9 (após delete) | 404 ✅ | Correto (deletado) |

**Resultado: 6/12 passaram, 6/12 falharam (todos por corrupção do banco)**

### 3.2 Descoberta Crítica

Drafts **NOVOS** (criados após o server iniciar) funcionam perfeitamente em todas as operações:
- Create → Read → Update → Read → Generate → Delete → Verify

Drafts **ANTIGOS** (1-8) não podem ser lidos porque o SQLAlchemy tenta carregar TODAS as colunas de `s2500_drafts` incluindo `form_data` (Text gigante que está na área corrompida).

---

## 4. Problemas Identificados

### 4.1 CRÍTICO: Corrupção do Banco
- A tabela `s2500_drafts` está corrompida
- Todas as operações que listam ou leem drafts antigos falham
- **Solução**: Recriar a tabela `s2500_drafts` ou reparar o banco

### 4.2 IMPORTANTE: Tabelas que não existiam
- `s2500_ide_estab`, `s2500_ide_periodo`, `s2500_remuneracao` nunca existiram no banco
- Foram criadas pelo `create_all()` ao reiniciar o servidor
- Isso significa que NENHUM draft antigo tem dados de ideEstab/periodos/remuneracao normalizados
- A função `_reconstruct_form_data_from_tables()` retorna periodos=[] e ideEstab vazio para todos os 8 drafts

### 4.3 DESIGN: Full-delete+insert em cada save
- Cada save chama `_sync_s2500_draft_to_tables()` que faz DELETE ALL → INSERT ALL
- Isso é ineficiente e destrói IDs das tabelas normalizadas
- No refactor, devemos usar UPSERT (não delete+insert)

### 4.4 DESIGN: JSON blob ainda é master
- Apesar de ter tabelas normalizadas, o `form_data` JSON blob é a fonte de verdade
- O reconstruct faz fallback para o JSON blob se não encontrar dados normalizados
- O `xmlGerado` e `validacao` SÓ existem no JSON blob

---

## 5. Testes Pós-Refactor (Checklist)

Estes testes devem ser executados APÓS o refactor para garantir paridade:

### 5.1 Operações CRUD
- [ ] **T-POST-01**: Criar novo processo (POST /api/s2500/...) deve retornar ID
- [ ] **T-GET-01**: Ler processo por ID deve retornar formData completo
- [ ] **T-PUT-01**: Atualizar dados do ideEvento deve persistir
- [ ] **T-PUT-02**: Atualizar dados do ideEmpregador deve persistir
- [ ] **T-PUT-03**: Atualizar dados do infoProcesso deve persistir
- [ ] **T-PUT-04**: Atualizar dados do ideTrab deve persistir
- [ ] **T-PUT-05**: Atualizar dados do infoContr (completo) deve persistir
- [ ] **T-PUT-06**: Adicionar periodos deve persistir
- [ ] **T-PUT-07**: Atualizar periodos deve persistir
- [ ] **T-PUT-08**: Adicionar remuneração deve persistir
- [ ] **T-LIST-01**: Listar processos (sem filtro) deve funcionar
- [ ] **T-LIST-02**: Listar por company_id deve filtrar corretamente
- [ ] **T-LIST-03**: Listar por CPF deve filtrar corretamente
- [ ] **T-DEL-01**: Deletar processo deve limpar todas as tabelas normalizadas

### 5.2 Geração XML
- [ ] **T-XML-01**: Gerar XML com dados completos deve produzir XML válido
- [ ] **T-XML-02**: Gerar XML sem dados obrigatórios deve retornar 422
- [ ] **T-XML-03**: Regenerar XML sem alterações deve retornar 409
- [ ] **T-XML-04**: Regenerar XML com alterações deve permitir

### 5.3 Cache/Integração
- [ ] **T-CACHE-01**: Salvar S-2500 deve atualizar s2500_worker_cache
- [ ] **T-CACHE-02**: Cache deve ser consultável pelo S-2501

### 5.4 Dados Legados
- [ ] **T-LEGACY-01**: Dados dos 8 drafts existentes devem ser preservados nas tabelas normalizadas
- [ ] **T-LEGACY-02**: Periodos e ideEstab dos drafts antigos devem ser migrados

---

## 6. Ações Executadas

### ✅ Passo 1: Banco Reparado
- Backup criado: `s2501.db.bak_20260306_151527`
- Banco recriado via dump/restore (tabela por tabela)
- Draft #1 irrecuperável (data corrompida) — 7/8 drafts preservados
- Tabelas com dados perdidos: `cnae`, `fpas`, `info_cr_contribs`, `serpro_cache_cnpj`, `user_logs`, `calcAuto100_correc_detalhes`
- Integridade: **ok** ✅

### ✅ Passo 2: Dados Migrados
- Script `_migrate_periodos.py` executado
- `s2500_ide_estab`: 0 → **7 registros**
- `s2500_ide_periodo`: 0 → **44 registros** (21+21+1+1 dos drafts 2-5)
- `s2500_remuneracao`: 0 → **1 registro** (draft 4)
- Todos os drafts agora retornam periodos corretamente via API

### 📊 Resultado Final dos Testes (pós-reparo)

| Teste | Endpoint | Status | Resultado |
|-------|----------|--------|-----------|
| T01 | GET /api/s2500/drafts | 200 ✅ | Lista 7 drafts |
| T02 | GET /api/s2500/drafts?company_id=3 | 200 ✅ | Filtra corretamente |
| T03 | GET /api/s2500/draft/1 | 404 ⚠️ | Draft #1 perdido na corrupção |
| T04 | GET /api/s2500/draft/999 | 404 ✅ | Correto (não existe) |
| T05 | GET /api/s2500/draft/by-cpf/... | 200 ✅ | Retorna draft correto |
| T06 | POST /api/s2500/draft (criar) | 200 ✅ | Draft criado |
| T07 | GET /api/s2500/draft/9 (novo) | 200 ✅ | Dados corretos |
| T08 | POST /api/s2500/draft (update) | 200 ✅ | Atualização OK |
| T09 | GET /api/s2500/draft/9 (verify) | 200 ✅ | Dados atualizados |
| T10 | POST /api/s2500/generate/9 | 200 ⚠️ | XML vazio (dados de teste incompletos) |
| T11 | DELETE /api/s2500/draft/9 | 200 ✅ | Deletado |
| T12 | GET /api/s2500/draft/9 (após del) | 404 ✅ | Correto |

**10/12 OK, 1 esperado (draft perdido), 1 parcial (XML vazio por dados de teste)**

### Passo 3: Próximo — Executar Refactor
1. `git stash pop` — recuperar o código novo
2. Integrar no WizardS2500.js
3. Rodar `_baseline_tests.py` novamente para comparar pós-refactor

---

## Arquivos de Referência

| Arquivo | Conteúdo |
|---------|----------|
| `_baseline_tests.py` | Script de testes baseline (reutilizável pós-refactor) |
| `_baseline_results.json` | Resultados completos em JSON |
| `_repair_db.py` | Script de reparo do banco |
| `_migrate_periodos.py` | Migração das tabelas faltantes |
| `s2501.db.bak_20260306_151527` | Backup do banco corrompido |
