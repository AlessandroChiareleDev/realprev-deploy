# 03 — Status Atual do Sistema

> **Atualizado em**: 19/02/2026  
> **Branch**: `feature/mongodb-to-sqlite`  
> **Máquina de referência**: Xande (NITRO)

---

## ✅ O que FUNCIONA (testado 19/02/2026)

| Funcionalidade | Status | Observação |
|----------------|:------:|------------|
| Backend inicia (FastAPI) | ✅ | Porta 8001 |
| Frontend inicia (React) | ✅ | Porta 3000+ |
| Login/Auth | ✅ | JWT, roles (admin/user/operador/consulta) |
| Cadastro de Empresas | ✅ | CRUD + consulta SERPRO CNPJ |
| Cadastro de Funcionários | ✅ | CRUD + consulta SERPRO CPF + CAEPF |
| Wizard S-2500 (8 steps) | ✅ | Preenchimento completo do processo trabalhista |
| Gerar XML S-2500 | ✅ | Geração do XML conforme XSD eSocial |
| Assinar XML S-2500 | ✅ | Via certificado A1 (.pfx) |
| Enviar S-2500 ao eSocial | ✅ | Produção Restrita |
| Repositório S-2500 | ✅ | Listagem de drafts (corrigido 19/02) |
| S-2501 — Cálculos tributários | ✅ | Preview + cálculo + códigos receita |
| Gerar/Assinar/Enviar XML S-2501 | ✅ | Fluxo completo |
| Repositório S-2501 | ✅ | Listagem de envios |
| Scheduler automático (S-5501) | ✅ | Baixa retornos automaticamente |
| Certificados digitais | ✅ | Upload, validação, procurações |
| Cache SERPRO | ✅ | CNPJ, CPF, Simples, CAEPF |
| Tabelas de referência | ✅ | CNAE, FPAS, tabCRPrev, etc. |
| Correção monetária (SELIC) | ✅ | Manual + automática |
| Logs de auditoria | ✅ | user_logs |

---

## 🔧 Correções aplicadas em 19/02/2026

| Problema | Correção |
|----------|----------|
| UNIQUE constraint em `ide_trabs.cpfTrab` | Removido índice UNIQUE antigo que estava no .db mas não no modelo |
| `s2500_drafts` com IDs NULL | Recriada tabela com `AUTOINCREMENT`, migrados 5 registros |
| `.pyc` no repositório Git | Removidos do tracking, atualizado `.gitignore` |

---

## 📊 Banco de Dados — Números

| Dado | Valor |
|------|-------|
| Engine | SQLite 3 |
| Arquivo | `python-backend/s2501.db` |
| Tabelas | 38 |
| Tabelas de referência (seed) | 8 |
| Registros de referência | 2.961 |
| Tamanho do DB (máquina Xande) | ~1.3 MB |

---

## 🔑 Credenciais (Ambiente de Desenvolvimento)

| Usuário | Senha | Role | Criado por |
|---------|-------|------|------------|
| `Lobo` | `senha123` | admin | seed_database.py |
| `Xande` | *(perguntar)* | admin | manual |
| `teste_s2500` | *(perguntar)* | user | manual |

---

## 🌐 APIs Externas

| API | Uso | Precisa de credencial? |
|-----|-----|:----------------------:|
| SERPRO CNPJ/CPF | Consultar dados de empresa/pessoa | ✅ Chave em `.env` |
| SERPRO Simples Nacional | Verificar optante Simples/MEI | ✅ Chave em `.env` |
| SERPRO CAEPF | Verificar inscrição rural/doméstica | ✅ Chave em `.env` |
| eSocial WebService | Enviar/consultar eventos | ✅ Certificado A1 (.pfx) |
| IBGE | Buscar municípios | ❌ API pública |

> **Nota**: As APIs SERPRO funcionam com cache. Se não tiver credencial, o sistema usa dados em cache previamente consultados.

---

## 📋 Tarefas Pendentes

> Anotem aqui o que precisa ser feito. O Copilot vai ler e sugerir implementação.

- [ ] *(adicione tarefas aqui)*

---

*Última atualização: 19/02/2026 — Copilot (Opus)*
