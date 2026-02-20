# Documentação Completa de Endpoints - FastAPI Backend eSocial

> **Gerado em**: 2025  
> **Arquivo principal**: `python-backend/main.py` (7995 linhas)  
> **Routers**: `routes/consulta_extra.py`, `routes_correcao.py`, `routers/relatorios.py`  
> **Total de endpoints**: ~105 endpoints

---

## Índice

1. [Sistema / Health Check](#1-sistema--health-check)
2. [Configuração](#2-configuração)
3. [Autenticação e Usuários](#3-autenticação-e-usuários)
4. [Tabelas de Referência (Lookup)](#4-tabelas-de-referência-lookup)
5. [Trabalhadores / Workers](#5-trabalhadores--workers)
6. [Empresas / Companies](#6-empresas--companies)
7. [Funcionários / Employees](#7-funcionários--employees)
8. [Processos](#8-processos)
9. [S-2501 CRUD (EvtContProc)](#9-s-2501-crud-evtcontproc)
10. [Cálculos S-2501](#10-cálculos-s-2501)
11. [IdeEvento](#11-ideevento)
12. [Repositório WebService (ReposWebService)](#12-repositório-webservice-reposwebservice)
13. [Geração XML eSocial](#13-geração-xml-esocial)
14. [Certificados Digitais](#14-certificados-digitais)
15. [Assinatura e Envio eSocial](#15-assinatura-e-envio-esocial)
16. [Retorno eSocial](#16-retorno-esocial)
17. [S-5501 (Retorno Tributos)](#17-s-5501-retorno-tributos)
18. [Schedulers (Agendadores)](#18-schedulers-agendadores)
19. [S-2500 Drafts](#19-s-2500-drafts)
20. [S-2500 Cache](#20-s-2500-cache)
21. [SERPRO (CPF/CNPJ)](#21-serpro-cpfcnpj)
22. [IBGE (Municípios)](#22-ibge-municípios)
23. [User Logs](#23-user-logs)
24. [Tabelas CNAE](#24-tabelas-cnae)
25. [Tabelas FPAS](#25-tabelas-fpas)
26. [Parcelamento IRRF](#26-parcelamento-irrf)
27. [Router: Consulta Extra (CAEPF/Simples)](#27-router-consulta-extra-caepfsimples)
28. [Router: Correção Monetária](#28-router-correção-monetária)
29. [Router: Relatórios](#29-router-relatórios)

---

## 1. Sistema / Health Check

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 1 | `GET` | `/status` | `status()` | None | — | `{"status": "ok", "version": "..."}` | — | Health check do servidor |

---

## 2. Configuração

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 2 | `GET` | `/api/config/ambiente` | `get_config_ambiente()` | `get_current_user` | — | `{"ambiente": str, "ambiente_label": str, "url": str}` | — | Retorna config do ambiente eSocial (homologação/produção) |

---

## 3. Autenticação e Usuários

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 3 | `POST` | `/token` | `login_for_access_token()` | None | `OAuth2PasswordRequestForm` (username, password) | `{"access_token": str, "token_type": "bearer", "role": str}` | `User`, `UserLog` | Login - gera JWT token |
| 4 | `POST` | `/register` | `register()` | None | `{"username": str, "password": str}` | `{"message": str}` | `User` | Registrar novo usuário |
| 5 | `PUT` | `/users/me/password` | `change_password()` | `get_current_user` | `{"current_password": str, "new_password": str}` | `{"message": str}` | `User`, `UserLog` | Alterar senha própria |
| 6 | `GET` | `/users/me/` | `read_users_me()` | `get_current_user` | — | `{"id": int, "username": str, "role": str}` | `User` | Dados do usuário logado |
| 7 | `GET` | `/users/` | `list_users()` | `admin` role | — | `[{"id", "username", "role", "is_active"}]` | `User` | Listar todos os usuários |
| 8 | `POST` | `/users` | `create_user()` | `admin` role | `{"username": str, "password": str, "role": str}` | `{"message": str, "user_id": int}` | `User`, `UserLog` | Criar novo usuário (admin) |
| 9 | `PUT` | `/users/{user_id}` | `update_user()` | `admin` role | `{"username"?, "password"?, "role"?, "is_active"?}` | `{"message": str}` | `User`, `UserLog` | Atualizar usuário (admin) |
| 10 | `DELETE` | `/users/{user_id}` | `delete_user()` | `admin` role | — | `{"message": str}` | `User`, `UserLog` | Excluir usuário (admin) |

---

## 4. Tabelas de Referência (Lookup)

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 11 | `GET` | `/tabcrprev/` | `listar_tabcrprev()` | `get_current_user` | — | `[{"codIncCP": str, "descricao": str}]` | `tabCRPrev` | Listar códigos de receita previdenciária |
| 12 | `GET` | `/tipodepen/` | `listar_tipodepen()` | `get_current_user` | — | `[{"tpDep": str, "descricao": str}]` | `TipoDepen` | Listar tipos de dependente |
| 13 | `GET` | `/api/fae/` | `listar_fae()` | `get_current_user` | — | `[{"codFAE": str, "descricao": str}]` | `Fae` | Listar códigos FAE (Fator Acidentário de Estimulação) |
| 14 | `GET` | `/workers/` | `listar_workers()` | `get_current_user` | — | `[{"id", "cpfTrab", "nmTrab", ...}]` | `IdeTrab` | Listar todos os trabalhadores cadastrados |

---

## 5. Trabalhadores / Workers

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 15 | `GET` | `/api/workers` | `get_workers()` | `get_current_user` | Query: `search?`, `skip?`, `limit?` | `{"total": int, "workers": [...]}` | `IdeTrab` | Listar trabalhadores com filtros e paginação |

---

## 6. Empresas / Companies

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 16 | `GET` | `/api/companies` | `get_companies()` | `get_current_user` | Query: `search?`, `skip?`, `limit?` | `{"total": int, "companies": [...]}` | `IdeEmpregador` | Listar empresas cadastradas |
| 17 | `POST` | `/api/companies` | `create_company()` | `get_current_user` | `{"tplnsc": int, "nrinsc": str, "nome"?: str}` | `{"id": int, "message": str}` | `IdeEmpregador` | Criar empresa |
| 18 | `PUT` | `/api/companies/{company_id}` | `update_company()` | `get_current_user` | `{"tplnsc"?, "nrinsc"?, "nome"?}` | `{"message": str}` | `IdeEmpregador` | Atualizar empresa |
| 19 | `DELETE` | `/api/companies/{company_id}` | `delete_company()` | `get_current_user` | — | `{"message": str}` | `IdeEmpregador` | Excluir empresa |
| 20 | `GET` | `/api/companies/{company_id}` | `get_company()` | `get_current_user` | — | `{"id", "tplnsc", "nrinsc", "nome"}` | `IdeEmpregador` | Buscar empresa por ID |

---

## 7. Funcionários / Employees

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 21 | `GET` | `/api/employees` | `get_employees()` | `get_current_user` | Query: `company_id?`, `search?`, `skip?`, `limit?` | `{"total": int, "employees": [...]}` | `IdeTrab` | Listar funcionários |
| 22 | `POST` | `/api/employees` | `create_employee()` | `get_current_user` | `{"cpfTrab", "nmTrab", "dtNascto", ...}` | `{"id": int, "message": str}` | `IdeTrab` | Criar funcionário |
| 23 | `PUT` | `/api/employees/{employee_id}` | `update_employee()` | `get_current_user` | `{"cpfTrab"?, "nmTrab"?, ...}` | `{"message": str}` | `IdeTrab` | Atualizar funcionário |
| 24 | `DELETE` | `/api/employees/{employee_id}` | `delete_employee()` | `get_current_user` | — | `{"message": str}` | `IdeTrab` | Excluir funcionário |
| 25 | `GET` | `/api/employees/{employee_id}` | `get_employee()` | `get_current_user` | — | `{employee object}` | `IdeTrab` | Buscar funcionário por ID |

---

## 8. Processos

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 26 | `GET` | `/api/processes` | `get_processes()` | `get_current_user` | Query: `search?`, `skip?`, `limit?` | `{"total": int, "processes": [...]}` | `IdeProc`, `IdeTrab`, `EvtContProc` | Listar processos trabalhistas |
| 27 | `GET` | `/api/processes/cpf/{cpf}` | `get_processes_by_cpf()` | `get_current_user` | — | `{"total": int, "processes": [...]}` | `IdeProc`, `IdeTrab`, `EvtContProc` | Processos por CPF do trabalhador |

---

## 9. S-2501 CRUD (EvtContProc)

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 28 | `POST` | `/evtcontproc/` | `criar_evtcontproc()` | `get_current_user` | Body extenso com dados do processo trabalhista | `{"id": int, "message": str}` | `EvtContProc`, `IdeTrab`, `IdeEmpregador`, `IdeProc`, `IdeEvento`, `CalcTrib`, `InfoCRContrib`, `InfoCRIRRF`, `InfoIR`, `InfoRRA`, `DespProcJud`, `IdeAdv`, `DedDepen`, `PenAlim`, `InfoProcRet`, `InfoValores`, `DedSusp`, `BenefPen`, `InfoIRComplem`, `InfoDep`, `RendIsen0561`, `AjusteGilrat` | Criar evento S-2501 completo com todos os sub-registros |
| 29 | `GET` | `/evtcontproc/{cpf_trab}` | `consultar_evtcontproc()` | `get_current_user` | — | Objeto completo do evento com todas relações | Mesmos acima (leitura) | Consultar evento S-2501 por CPF do trabalhador |
| 30 | `DELETE` | `/calculation/{cpf}` | `delete_calculation()` | `get_current_user` | — | `{"message": str}` | `EvtContProc`, `IdeTrab` e cascata | Excluir cálculo e registros relacionados por CPF |

---

## 10. Cálculos S-2501

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 31 | `POST` | `/calculate-preview/{cpf}` | `calculate_preview()` | `get_current_user` | Body com dados de cálculo | Preview dos cálculos tributários | `IdeTrab`, `CalcTrib`, `InfoCRContrib`, `InfoCRIRRF` | Pré-visualização do cálculo sem salvar |
| 32 | `POST` | `/calculate-preview-export/{cpf}` | `calculate_preview_export()` | `get_current_user` | Body com dados de cálculo | PDF/Excel do preview | `IdeTrab`, `CalcTrib` | Exportar preview do cálculo |
| 33 | `POST` | `/calculate/{cpf}` | `calculate_and_save()` | `get_current_user` | Body com dados de cálculo | `{"success": true, "results": [...]}` | `IdeTrab`, `CalcTrib`, `InfoCRContrib`, `InfoCRIRRF`, `ResultCalc` | Calcular e salvar tributos S-2501 |

---

## 11. IdeEvento

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 34 | `PUT` | `/ideevento/{cpf}` | `atualizar_ideevento()` | `get_current_user` | `{"indRetif"?, "nrRecibo"?, "tpAmb"?, "procEmi"?, "verProc"?}` | `{"message": str}` | `IdeEvento`, `IdeTrab` | Atualizar dados do IdeEvento por CPF |

---

## 12. Repositório WebService (ReposWebService)

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 35 | `POST` | `/repos-webservice/` | `criar_repos_webservice()` | `get_current_user` | `{"cpf": str, "tipo"?: str, "cnpjEmpr"?: str}` | `{"id": int, "message": str}` | `ReposWebService`, `IdeTrab` | Criar registro de envio WebService |
| 36 | `GET` | `/repos-webservice/` | `listar_repos_webservice()` | `get_current_user` | Query: `skip?`, `limit?` | `[{ReposWebService objects}]` | `ReposWebService` | Listar todos os registros de envio |
| 37 | `GET` | `/repos-webservice/{cpf}` | `consultar_repos_webservice()` | `get_current_user` | — | `{ReposWebService object}` | `ReposWebService` | Consultar registro por CPF |
| 38 | `PUT` | `/repos-webservice/{id}` | `atualizar_repos_webservice()` | `get_current_user` | `{campos para atualizar}` | `{"message": str}` | `ReposWebService` | Atualizar registro WebService |
| 39 | `DELETE` | `/repos-webservice/{id}` | `excluir_repos_webservice()` | `get_current_user` | — | `{"message": str}` | `ReposWebService` | Excluir registro WebService |

---

## 13. Geração XML eSocial

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 40 | `POST` | `/api/esocial/s2501/generate` | `generate_s2501_xml()` | `get_current_user` | `{"cpf": str, "cnpjEmpr"?: str}` | `{"success": true, "record_id": int, "xml_path": str}` | `ReposWebService`, `IdeTrab`, `EvtContProc`, `IdeEvento`, `IdeEmpregador`, `IdeProc`, `CalcTrib`, `InfoCRContrib`, `InfoCRIRRF`, `InfoIR`, `InfoRRA`, `DespProcJud`, `IdeAdv`, `DedDepen`, `PenAlim`, `InfoProcRet`, `InfoValores`, `DedSusp`, `BenefPen`, `InfoIRComplem`, `InfoDep`, `RendIsen0561`, `ParcelamentoCRIRRF`, `ParcelamentoIR` | Gerar XML S-2501 (Informações de Tributos) |
| 41 | `POST` | `/api/esocial/s3500/generate` | `generate_s3500_xml()` | `get_current_user` | `{"record_id": int}` | `{"success": true, "xml_path": str}` | `ReposWebService` | Gerar XML S-3500 (Exclusão de evento) |
| 42 | `POST` | `/api/esocial/s2555/generate` | `generate_s2555_xml()` | `get_current_user` | `{"record_id": int}` | `{"success": true, "xml_path": str}` | `ReposWebService` | Gerar XML S-2555 (Retificação simplificada) |
| 43 | `GET` | `/api/esocial/download/{record_id}` | `download_xml()` | `get_current_user` | — | `FileResponse` (XML) | `ReposWebService` | Download do XML gerado |
| 44 | `GET` | `/api/esocial/preview/{record_id}` | `preview_xml()` | `get_current_user` | — | `{"xml_content": str, "xml_path": str}` | `ReposWebService` | Visualizar conteúdo XML |

---

## 14. Certificados Digitais

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 45 | `POST` | `/api/certificado/upload` | `upload_certificado()` | `get_current_user` | `Form: file (UploadFile .pfx), senha (str)` | `{"success": true, "certificado_id": int, "cnpj": str, "titular": str, "validade": str}` | `Certificado` | Upload de certificado A1 (.pfx) |
| 46 | `GET` | `/api/certificado/ativo` | `get_certificado_ativo()` | `get_current_user` | — | `{"id", "cnpj", "titular", "validade", "ativo", ...}` ou 404 | `Certificado` | Obter certificado ativo atual |
| 47 | `DELETE` | `/api/certificado/{certificado_id}` | `delete_certificado()` | `get_current_user` | — | `{"message": str}` | `Certificado` | Excluir certificado por ID |
| 48 | `GET` | `/api/certificado/info-completa` | `get_certificado_info_completa()` | `get_current_user` | — | `{"certificado": {...}, "procuracoes": [...], "empresas_vinculadas": [...]}` | `Certificado`, `ProcuracaoEletronica`, `IdeEmpregador` | Info completa do certificado com procurações |

---

## 15. Assinatura e Envio eSocial

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 49 | `POST` | `/api/esocial/assinar/{record_id}` | `assinar_xml()` | `get_current_user` | — | `{"success": true, "xml_assinado_path": str}` | `ReposWebService`, `Certificado` | Assinar XML com certificado digital A1 |
| 50 | `GET` | `/api/esocial/verificar-assinatura/{record_id}` | `verificar_assinatura()` | `get_current_user` | — | `{"assinado": bool, "detalhes": {...}}` | `ReposWebService` | Verificar se XML está assinado |
| 51 | `POST` | `/api/esocial/enviar/{record_id}` | `enviar_esocial()` | `get_current_user` | Query: `ambiente?` | `{"success": true, "protocolo": str, "dh_recepcao": str, ...}` | `ReposWebService`, `Certificado`, `IdeEmpregador` | Enviar XML assinado para WebService eSocial |
| 52 | `GET` | `/api/esocial/consultar/{record_id}` | `consultar_esocial()` | `get_current_user` | Query: `senha_certificado`, `ambiente?` | `{"success": true, "codigo_resposta": str, "recibos": [...], ...}` | `ReposWebService`, `Certificado`, `IdeEmpregador` | Consultar protocolo de lote enviado |

---

## 16. Retorno eSocial

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 53 | `GET` | `/api/esocial/retorno/{record_id}` | `visualizar_retorno()` | `get_current_user` | — | `{"retorno_data": {...}, "xml_content": str}` | `ReposWebService` | Visualizar XML de retorno do eSocial |
| 54 | `GET` | `/api/esocial/retorno/download/{record_id}` | `download_retorno()` | `get_current_user` | — | `FileResponse` (XML) | `ReposWebService` | Download do XML de retorno |

---

## 17. S-5501 (Retorno Tributos)

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 55 | `POST` | `/api/esocial/s5501/processar/{record_id}` | `processar_retorno_s5501()` | `get_current_user` | — | `{"success": true, "retorno_id": int, "dados": {...}}` | `ReposWebService`, `RetornoS5501`, `RetornoS5501Tributo`, `RetornoS5501Contrib`, `RetornoS5501IRRF` | Processar XML de retorno S-5501 e extrair dados |
| 56 | `POST` | `/api/esocial/s5501/baixar-automatico/{record_id}` | `baixar_automatico_s5501()` | `get_current_user` | — | `{"success": true, "message": str}` | `ReposWebService`, `Certificado`, `RetornoS5501` + sub-tabelas | Consultar eSocial + processar retorno S-5501 automaticamente |
| 57 | `GET` | `/api/esocial/s5501/visualizar/{record_id}` | `visualizar_retorno_s5501()` | `get_current_user` | — | `{"success": true, "dados": {...}, "tributos": [...]}` | `RetornoS5501`, `RetornoS5501Tributo`, `RetornoS5501Contrib`, `RetornoS5501IRRF` | Visualizar dados processados do S-5501 |
| 58 | `GET` | `/api/esocial/s5501/download/{record_id}` | `download_retorno_s5501_xml()` | `get_current_user` | — | `FileResponse` (XML) | `RetornoS5501` | Download do XML de retorno S-5501 |

---

## 18. Schedulers (Agendadores)

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 59 | `GET` | `/api/esocial/s5501/scheduler/status` | `get_s5501_scheduler_status()` | `get_current_user` | — | `{"running": bool, "last_run": str, ...}` | — | Status do scheduler de S-5501 |
| 60 | `GET` | `/api/esocial/s5501/scheduler/logs` | `get_s5501_scheduler_logs()` | `get_current_user` | Query: `limit?` | `{"logs": [...]}` | — | Logs do scheduler S-5501 |
| 61 | `GET` | `/api/esocial/s5501/scheduler/log-tecnico` | `get_s5501_log_tecnico()` | `get_current_user` | — | `{"log_content": str}` | — | Log técnico detalhado do scheduler S-5501 |
| 62 | `GET` | `/api/esocial/s2500/scheduler/status` | `get_s2500_scheduler_status()` | `get_current_user` | — | `{"running": bool, "last_run": str, ...}` | — | Status do scheduler de retornos S-2500 |
| 63 | `GET` | `/api/esocial/s2500/scheduler/logs` | `get_s2500_scheduler_logs()` | `get_current_user` | Query: `limit?` | `{"logs": [...]}` | — | Logs do scheduler S-2500 |
| 64 | `GET` | `/api/esocial/s2500/scheduler/log-tecnico` | `get_s2500_log_tecnico()` | `get_current_user` | — | `{"log_content": str}` | — | Log técnico detalhado do scheduler S-2500 |

---

## 19. S-2500 Drafts

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 65 | `GET` | `/api/s2500/drafts` | `listar_s2500_drafts()` | `get_current_user` | Query: `search?`, `status?`, `skip?`, `limit?` | `{"total": int, "drafts": [...]}` | `S2500Draft` | Listar rascunhos S-2500 |
| 66 | `POST` | `/api/s2500/draft` | `salvar_s2500_draft()` | `get_current_user` | Body JSON com dados completos do Wizard S-2500 (8 steps) | `{"id": int, "message": str}` | `S2500Draft` | Criar/atualizar rascunho S-2500 |
| 67 | `GET` | `/api/s2500/draft/{draft_id}` | `get_s2500_draft()` | `get_current_user` | — | `{draft completo com todos os dados}` | `S2500Draft` | Buscar rascunho por ID |
| 68 | `GET` | `/api/s2500/draft/by-cpf/{cpf}` | `get_s2500_draft_by_cpf()` | `get_current_user` | — | `{draft completo}` | `S2500Draft` | Buscar rascunho por CPF do trabalhador |
| 69 | `DELETE` | `/api/s2500/draft/{draft_id}` | `delete_s2500_draft()` | `get_current_user` | — | `{"message": str}` | `S2500Draft` | Excluir rascunho por ID |
| 70 | `POST` | `/api/s2500/reset-status/{draft_id}` | `reset_s2500_status()` | `get_current_user` | — | `{"message": str}` | `S2500Draft` | Resetar status do draft para permitir re-envio |
| 71 | `POST` | `/api/s2500/generate/{draft_id}` | `generate_s2500_xml()` | `get_current_user` | — | `{"success": true, "xml_path": str}` | `S2500Draft` | Gerar XML S-2500 a partir do rascunho |
| 72 | `POST` | `/api/s2500/sign/{draft_id}` | `sign_s2500_xml()` | `get_current_user` | — | `{"success": true, "xml_assinado_path": str}` | `S2500Draft`, `Certificado` | Assinar XML S-2500 com certificado |
| 73 | `POST` | `/api/s2500/send/{draft_id}` | `send_s2500_xml()` | `get_current_user` | Query: `ambiente?` | `{"success": true, "protocolo": str, ...}` | `S2500Draft`, `Certificado`, `IdeEmpregador` | Enviar XML S-2500 para o eSocial |
| 74 | `GET` | `/api/s2500/consultar/{draft_id}` | `consultar_s2500()` | `get_current_user` | — | `{"success": true, "status": str, ...}` | `S2500Draft`, `Certificado` | Consultar protocolo de envio S-2500 |
| 75 | `POST` | `/api/s2500/baixar-retorno/{draft_id}` | `baixar_retorno_s2500()` | `get_current_user` | — | `{"success": true, "retorno": {...}}` | `S2500Draft`, `Certificado` | Baixar retorno eSocial do S-2500 |

---

## 20. S-2500 Cache

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 76 | `GET` | `/api/s2500/cache/{cpf}` | `get_s2500_cache()` | `get_current_user` | — | `{"cached_data": {...}}` ou 404 | `S2500WorkerCache` | Buscar cache de dados do trabalhador para S-2500 |
| 77 | `GET` | `/api/s2500/cache` | `list_s2500_caches()` | `get_current_user` | — | `[{cache objects}]` | `S2500WorkerCache` | Listar todos os caches S-2500 |
| 78 | `DELETE` | `/api/s2500/cache/{cpf}` | `delete_s2500_cache()` | `get_current_user` | — | `{"message": str}` | `S2500WorkerCache` | Limpar cache de um trabalhador |

---

## 21. SERPRO (CPF/CNPJ)

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 79 | `GET` | `/api/serpro/cpf/{cpf}` | `consultar_cpf_serpro()` | `get_current_user` | — | `{"cpf": str, "nome": str, "situacao": str, ...}` | `SerproCacheCPF` | Consultar CPF na API SERPRO (com cache SQLite) |
| 80 | `GET` | `/api/serpro/cnpj/{cnpj}` | `consultar_cnpj_serpro()` | `get_current_user` | — | `{"cnpj": str, "razao_social": str, ...}` | `SerproCacheCNPJ` | Consultar CNPJ na API SERPRO (com cache) |
| 81 | `GET` | `/api/serpro/simples/{cnpj}` | `consultar_simples_serpro()` | `get_current_user` | — | `{"cnpj": str, "simples": bool, ...}` | `SerproCacheSimples` | Consultar Simples Nacional via SERPRO |
| 82 | `GET` | `/api/serpro/caepf/{cpf}` | `consultar_caepf_serpro()` | `get_current_user` | — | `{"cpf": str, "caepf": [...]}` | `SerproCacheCAEPF` | Consultar CAEPF via SERPRO |
| 83 | `POST` | `/api/companies/from-serpro/{cnpj}` | `create_company_from_serpro()` | `get_current_user` | — | `{"id": int, "message": str, "company": {...}}` | `IdeEmpregador`, `SerproCacheCNPJ` | Criar empresa a partir de dados SERPRO |

---

## 22. IBGE (Municípios)

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 84 | `GET` | `/api/ibge/municipios` | `listar_municipios()` | `get_current_user` | Query: `uf?`, `search?` | `[{"codigo": str, "nome": str, "uf": str}]` | — (arquivo JSON/CSV) | Listar municípios IBGE com filtros |
| 85 | `GET` | `/api/ibge/municipio/{codigo}` | `get_municipio()` | `get_current_user` | — | `{"codigo": str, "nome": str, "uf": str}` | — (arquivo JSON/CSV) | Buscar município por código IBGE |

---

## 23. User Logs

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 86 | `GET` | `/user-logs/` | `get_user_logs()` | `admin` role | Query: `username?`, `start_date?`, `end_date?`, `skip?`, `limit?` | `{"total": int, "logs": [{id, username, timestamp, action, description}]}` | `UserLog` | Consultar logs de usuários com filtros |
| 87 | `DELETE` | `/user-logs/` | `delete_user_logs()` | `admin` role | Query: `start_date?`, `end_date?` | `{"message": str, "deleted_count": int}` | `UserLog` | Limpar logs por período (preserva permanentes) |
| 88 | `POST` | `/user-logs/manual-entry` | `create_manual_entry_log()` | `get_current_user` | `{"cpf_trabalhador"?: str, "description"?: str}` | `{"message": str, "log_id": int}` | `UserLog` | Criar log permanente de lançamento manual |

---

## 24. Tabelas CNAE

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 89 | `GET` | `/tabelas/cnae/opcoes/{codcnae}` | `listar_opcoes_cnae()` | `get_current_user` | — | `{"codcnae": str, "total": int, "opcoes": [{codfpas, rat, cod_terc, tipo}]}` | `Cnae` | Listar opções FPAS para um código CNAE |
| 90 | `GET` | `/tabelas/cnae/` | `listar_cnae()` | `get_current_user` | Query: `codcnae?`, `codfpas?`, `skip?`, `limit?` | `{"total": int, "registros": [...]}` | `Cnae` | Listar tabela CNAE com filtros |
| 91 | `GET` | `/tabelas/cnae/historico/{codcnae}` | `historico_cnae()` | `get_current_user` | — | `{"total": int, "registros": [...]}` | `Cnae` | Histórico/detalhes de um CNAE específico |
| 92 | `POST` | `/tabelas/cnae/` | `criar_cnae()` | `admin` role | `{"codcnae": str, "codfpas": str, "cod_terc": str, "rat"?, "descr_ativ"?, ...}` | `{"message": str, "success": true}` | `Cnae`, `UserLog` | Criar registro CNAE (com log permanente) |
| 93 | `PUT` | `/tabelas/cnae/{codcnae}/{codfpas}/{cod_terc}` | `alterar_cnae()` | `admin` role | `{"cnae_org"?, "rat"?, "descr_ativ"?, "op_simples"?, "mei"?, "tipo"?}` | `{"message": str, "success": true}` | `Cnae`, `UserLog` | Alterar CNAE (com log permanente) |

---

## 25. Tabelas FPAS

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 94 | `GET` | `/tabelas/fpas/` | `listar_fpas()` | `get_current_user` | Query: `codfpas?`, `tipo_contribuicao?`, `skip?`, `limit?` | `{"total": int, "registros": [{id, codfpas, tipo_contribuicao, percentual, cod_receita, ...}]}` | `Fpas` | Listar tabela FPAS com filtros |
| 95 | `GET` | `/tabelas/fpas/historico/{id}` | `historico_fpas()` | `get_current_user` | — | `{registro FPAS completo}` | `Fpas` | Detalhes de um registro FPAS |
| 96 | `POST` | `/tabelas/fpas/` | `criar_fpas()` | `admin` role | `{"codfpas": str, "tipo_contribuicao": str, "percentual": float, "cod_receita": str, ...}` | `{"message": str, "success": true, "id": int}` | `Fpas`, `UserLog` | Criar registro FPAS (com log permanente) |
| 97 | `PUT` | `/tabelas/fpas/{id}` | `alterar_fpas()` | `admin` role | `{"codfpas"?, "tipo_contribuicao"?, "percentual"?, "cod_receita"?, "cod_terc"?, "ini_per"?, "fim_per"?, "coop"?, "ccp"?, "agro"?}` | `{"message": str, "success": true}` | `Fpas`, `UserLog` | Alterar FPAS (com log permanente) |

---

## 26. Parcelamento IRRF

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 98 | `POST` | `/api/parcelamento/calcular` | `calcular_parcelamento_irrf()` | `get_current_user` | `ParcelamentoIRRFRequest` (cpfTrab, tipo_parcelamento: "art916"\|"judicial", num_parcelas?) | `ParcelamentoIRRFResponse` (grupos com parcelas detalhadas, totais) | `IdeTrab`, `EvtContProc`, `InfoCRIRRF`, `InfoIR` | Calcular parcelamento IRRF (Art. 916 CTN ou Judicial) - busca dados do banco |
| 99 | `POST` | `/api/parcelamento/calcular-preview` | `calcular_parcelamento_irrf_preview()` | `get_current_user` | `ParcelamentoPreviewRequest` (tipo_parcelamento, per_apur_pgto, grupos com infoCRIRRF e infoIR) | `{grupos, total_geral}` | — (sem acesso ao banco) | Preview do parcelamento com dados do formulário |
| 100 | `POST` | `/api/parcelamento/salvar` | `salvar_parcelamento_irrf()` | `get_current_user` | `SalvarParcelamentoRequest` (cpfTrab, tipo_parcelamento, grupos com parcelas) | `{"success": true, "total_grupos": int, "total_parcelas_cr": int, "total_parcelas_ir": int}` | `IdeTrab`, `InfoCRIRRF`, `InfoIR`, `ParcelamentoCRIRRF`, `ParcelamentoIR` | Salvar parcelamento calculado no banco |
| 101 | `GET` | `/api/parcelamento/{cpf_trab}/detalhes` | `consultar_parcelamento_detalhes()` | `get_current_user` | — | `{"has_parcelamento": bool, "grupos": [{tpCR, parcelas: [...]}]}` | `IdeTrab`, `ParcelamentoCRIRRF`, `ParcelamentoIR` | Consultar parcelas salvas de um trabalhador |
| 102 | `DELETE` | `/api/parcelamento/{cpf_trab}` | `excluir_parcelamento_irrf()` | `get_current_user` | — | `{"message": str, "success": true}` | `IdeTrab` | Remover configuração de parcelamento |

> **Nota**: Existe função `consultar_parcelamento_irrf()` no código (verifica se trabalhador tem parcelamento), porém **não possui decorator `@app.get`** — não é um endpoint registrado (possível código morto ou esquecido).

---

## 27. Router: Consulta Extra (CAEPF/Simples)

**Prefix**: `/api/consulta-extra` | **Tags**: `["Consultas Extras (CAEPF/Simples)"]` | **File**: `routes/consulta_extra.py`

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 103 | `GET` | `/api/consulta-extra/{cpf}` | `consultar_cpf_completo()` | `get_current_user` | — | `{"cpf_data": {...}, "caepf_data": {...}, "simples_data": {...}}` | `SerproCacheCPF`, `SerproCacheCAEPF`, `SerproCacheSimples` | Consulta completa CPF + CAEPF + Simples Nacional |
| 104 | `GET` | `/api/consulta-extra/{cpf}/caepf` | `consultar_caepf()` | `get_current_user` | — | `{"caepf": [...]}` | `SerproCacheCAEPF` | Consultar apenas CAEPF do CPF |
| 105 | `GET` | `/api/consulta-extra/{cpf}/simples` | `consultar_simples()` | `get_current_user` | — | `{"simples": {...}}` | `SerproCacheSimples` | Consultar apenas Simples Nacional por CPF→CNPJ |
| 106 | `DELETE` | `/api/consulta-extra/{cpf}/cache` | `limpar_cache()` | `get_current_user` | — | `{"message": str, "deleted": int}` | `SerproCacheCPF`, `SerproCacheCAEPF`, `SerproCacheSimples` | Limpar cache SERPRO de um CPF |
| 107 | `GET` | `/api/consulta-extra/util/cpf-to-cnpj/{cpf}` | `cpf_to_cnpj()` | `get_current_user` | — | `{"cpf": str, "cnpjs": [...]}` | `SerproCacheCAEPF` | Converter CPF para CNPJs associados |

---

## 28. Router: Correção Monetária

**Prefix**: `/api/correcoes` | **Tags**: `["Correção Monetária"]` | **File**: `routes_correcao.py`

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 108 | `POST` | `/api/correcoes/manual/calcular` | `calcular_correcao_preview()` | `get_current_user` | `{"valor": float, "data_vencimento": str, "data_pagamento": str}` | `{"valor_original": float, "selic_acumulada": float, "multa": float, "valor_corrigido": float}` | — | Preview de correção monetária (SELIC + multa) |
| 109 | `POST` | `/api/correcoes/manual` | `salvar_correcao_manual()` | `get_current_user` | `{"calc_trib_id": int, "valor": float, "data_vencimento": str, "data_pagamento": str}` | `{"id": int, "message": str}` | `CalcTrib` (custom table) | Salvar correção monetária manual |
| 110 | `GET` | `/api/correcoes/manual/{calc_trib_id}` | `consultar_correcao_manual()` | `get_current_user` | — | `{dados da correção}` | `CalcTrib` | Consultar correção manual por CalcTrib ID |
| 111 | `GET` | `/api/correcoes/processo/{evt_cont_proc_id}` | `listar_correcoes_processo()` | `get_current_user` | — | `{"total": int, "correcoes": [...]}` | `EvtContProc`, `CalcTrib` | Listar todas as correções de um processo |
| 112 | `GET` | `/api/correcoes/processo/{evt_cont_proc_id}/resumo` | `resumo_correcoes_processo()` | `get_current_user` | — | `{"total_original": float, "total_corrigido": float, ...}` | `EvtContProc`, `CalcTrib` | Resumo financeiro das correções de um processo |
| 113 | `PUT` | `/api/correcoes/manual/{calc_trib_id}/recalcular` | `recalcular_correcao()` | `get_current_user` | `{"data_pagamento"?: str}` | `{dados recalculados}` | `CalcTrib` | Recalcular uma correção específica |
| 114 | `DELETE` | `/api/correcoes/processo/{evt_cont_proc_id}` | `excluir_correcoes_processo()` | `get_current_user` | — | `{"message": str, "deleted": int}` | `CalcTrib` | Excluir todas as correções de um processo |
| 115 | `PUT` | `/api/correcoes/processo/{evt_cont_proc_id}/recalcular-todas` | `recalcular_todas_processo()` | `get_current_user` | `{"data_pagamento"?: str}` | `{"message": str, "recalculadas": int}` | `CalcTrib` | Recalcular todas as correções de um processo |
| 116 | `POST` | `/api/correcoes/auto100` | `calcular_auto_100_porcento()` | `get_current_user` | `{"evt_cont_proc_id": int, "data_pagamento": str}` | `{"message": str, "total_correcoes": int}` | `EvtContProc`, `CalcTrib`, `InfoCRContrib` | Cálculo automático 100% (aplica correção a todos os tributos) |
| 117 | `GET` | `/api/correcoes/auto100/{evt_cont_proc_id}` | `consultar_auto100()` | `get_current_user` | — | `{"correcoes": [...]}` | `CalcTrib` | Consultar correções geradas por auto100 |
| 118 | `DELETE` | `/api/correcoes/auto100/{evt_cont_proc_id}` | `excluir_auto100()` | `get_current_user` | — | `{"message": str, "deleted": int}` | `CalcTrib` | Excluir correções auto100 |
| 119 | `POST` | `/api/correcoes/autoparc` | `calcular_auto_parcelamento()` | `get_current_user` | `{dados de parcelamento com correção}` | `{"message": str, "parcelas": [...]}` | `CalcTrib` | Cálculo automático com parcelamento |
| 120 | `GET` | `/api/correcoes/autoparc/{parcela}/{mesano_pagto}/{cpf}/{proceso}/{periodo}` | `consultar_autoparc()` | `get_current_user` | — | `{dados do parcelamento}` | `CalcTrib` | Consultar parcelamento automático |
| 121 | `DELETE` | `/api/correcoes/autoparc/{parcela}/{mesano_pagto}/{cpf}/{proceso}/{periodo}` | `excluir_autoparc()` | `get_current_user` | — | `{"message": str}` | `CalcTrib` | Excluir parcelamento automático |

---

## 29. Router: Relatórios

**Prefix**: `/api/relatorios` | **Tags**: `["Relatórios"]` | **File**: `routers/relatorios.py`

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 122 | `GET` | `/api/relatorios/buscar` | `buscar_processo()` | `get_current_user` | Query: `cpf?`, `nrProcTrab?` | `{"processos": [...]}` | `EvtContProc`, `IdeTrab`, `IdeProc` | Buscar processos para relatório |
| 123 | `GET` | `/api/relatorios/listar` | `listar_processos()` | `get_current_user` | Query: `skip?`, `limit?` | `{"total": int, "processos": [...]}` | `EvtContProc`, `IdeTrab`, `IdeProc` | Listar processos disponíveis para relatório |
| 124 | `GET` | `/api/relatorios/resumo/{evt_cont_proc_id}/pdf` | `gerar_resumo_pdf()` | `get_current_user` | — | `StreamingResponse` (PDF) | `EvtContProc`, `IdeTrab`, `IdeProc`, `CalcTrib`, `InfoCRContrib`, `InfoCRIRRF` | Gerar relatório PDF do processo |
| 125 | `GET` | `/api/relatorios/resumo/{evt_cont_proc_id}/excel` | `gerar_resumo_excel()` | `get_current_user` | — | `StreamingResponse` (XLSX) | Mesmos acima | Gerar relatório Excel do processo |
| 126 | `GET` | `/api/relatorios/resumo/{evt_cont_proc_id}/csv` | `gerar_resumo_csv()` | `get_current_user` | — | `StreamingResponse` (CSV) | Mesmos acima | Gerar relatório CSV do processo |
| 127 | `GET` | `/api/relatorios/resumo/{evt_cont_proc_id}/dctfweb` | `gerar_dctfweb()` | `get_current_user` | — | `StreamingResponse` (Excel) | `EvtContProc`, `CalcTrib`, `InfoCRContrib` | Gerar planilha DCTFWeb para importação |

---

## Procurações Eletrônicas

| # | Method | Path | Function | Auth | Request | Response | DB Models | Description |
|---|--------|------|----------|------|---------|----------|-----------|-------------|
| 128 | `POST` | `/api/certificado/sincronizar-procuracoes` | `sincronizar_procuracoes()` | `get_current_user` | — | `{"message": str, "procuracoes_encontradas": int}` | `Certificado`, `ProcuracaoEletronica` | Sincronizar procurações do certificado digital com eSocial |
| 129 | `POST` | `/api/certificado/procuracoes/manual` | `adicionar_procuracao_manual()` | `get_current_user` | `{"cnpj": str, "razao_social"?: str, ...}` | `{"id": int, "message": str}` | `ProcuracaoEletronica`, `Certificado` | Adicionar procuração manual |
| 130 | `GET` | `/api/certificado/procuracoes` | `listar_procuracoes()` | `get_current_user` | — | `[{procuração objects}]` | `ProcuracaoEletronica` | Listar todas as procurações |
| 131 | `DELETE` | `/api/certificado/procuracoes/{procuracao_id}` | `excluir_procuracao()` | `get_current_user` | — | `{"message": str}` | `ProcuracaoEletronica` | Excluir procuração |

---

## Resumo Estatístico

| Categoria | Qtd Endpoints |
|-----------|---------------|
| Sistema / Config | 2 |
| Auth / Usuários | 8 |
| Tabelas Referência | 4 |
| Workers / Companies / Employees | 11 |
| Processos | 2 |
| S-2501 CRUD + Cálculos | 6 |
| IdeEvento | 1 |
| ReposWebService | 5 |
| XML eSocial (gerar/download/preview) | 5 |
| Certificados + Procurações | 8 |
| Assinatura / Envio / Consulta | 4 |
| Retorno eSocial | 2 |
| S-5501 | 4 |
| Schedulers | 6 |
| S-2500 Drafts | 11 |
| S-2500 Cache | 3 |
| SERPRO | 5 |
| IBGE | 2 |
| User Logs | 3 |
| CNAE | 5 |
| FPAS | 4 |
| Parcelamento IRRF | 5 |
| Router: Consulta Extra | 5 |
| Router: Correção Monetária | 14 |
| Router: Relatórios | 6 |
| **TOTAL** | **~131** |

---

## Modelos de Banco de Dados Utilizados

### SQLite Principal (`esocial.db`)
- `User` - Usuários do sistema  
- `UserLog` - Logs de auditoria  
- `IdeEmpregador` - Dados do empregador (CNPJ)  
- `IdeTrab` - Dados do trabalhador (CPF)  
- `IdeProc` - Dados do processo trabalhista  
- `IdeEvento` - Metadados do evento eSocial  
- `EvtContProc` - Evento S-2501 principal  
- `CalcTrib` - Cálculos tributários  
- `InfoCRContrib` - Códigos de receita contribuição  
- `InfoCRIRRF` - Códigos de receita IRRF  
- `InfoIR` - Imposto de Renda detalhado  
- `InfoRRA` - Rendimentos Recebidos Acumuladamente  
- `DespProcJud` - Despesas processuais judiciais  
- `IdeAdv` - Advogados  
- `DedDepen` - Dedução por dependentes  
- `PenAlim` - Pensão alimentícia  
- `InfoProcRet` - Informações processos retidos  
- `InfoValores` - Valores detalhados  
- `DedSusp` - Deduções com suspensão  
- `BenefPen` - Beneficiários de pensão  
- `InfoIRComplem` - IR complementar  
- `InfoDep` - Dependentes IR  
- `RendIsen0561` - Rendimentos isentos  
- `AjusteGilrat` - Ajuste GILRAT  
- `ResultCalc` - Resultados de cálculo  
- `ReposWebService` - Repositório de envios ao eSocial  
- `Certificado` - Certificados digitais A1  
- `ProcuracaoEletronica` - Procurações eletrônicas  
- `S2500Draft` - Rascunhos S-2500  
- `S2500WorkerCache` - Cache de dados dos trabalhadores S-2500  
- `Cnae` - Tabela CNAE  
- `Fpas` - Tabela FPAS  
- `tabCRPrev` - Códigos de Receita Previdenciária  
- `TipoDepen` - Tipos de Dependente  
- `Fae` - FAE  
- `ParcelamentoCRIRRF` - Parcelas IRRF (info_crirfs_p)  
- `ParcelamentoIR` - Parcelas IR (info_irs_p)  
- `parcelamento` - Parcelamento genérico  

### Cache SERPRO
- `SerproCacheCPF` - Cache de consultas CPF  
- `SerproCacheCNPJ` - Cache de consultas CNPJ  
- `SerproCacheSimples` - Cache Simples Nacional  
- `SerproCacheCAEPF` - Cache CAEPF  

### S-5501 Retorno
- `RetornoS5501` - Retorno principal S-5501  
- `RetornoS5501Tributo` - Tributos do retorno  
- `RetornoS5501Contrib` - Contribuições do retorno  
- `RetornoS5501IRRF` - IRRF do retorno  

---

## Autenticação

- **JWT Bearer Token** via `OAuth2PasswordBearer(tokenUrl="token")`
- **Roles**: `admin`, `user`
- Maioria dos endpoints usa `get_current_user` (qualquer usuário autenticado)
- Endpoints administrativos usam `get_current_user_with_role([models.RoleEnum.admin])`
- Endpoints `POST /token` e `POST /register` não requerem autenticação

---

## Nota sobre Código Morto

A função `consultar_parcelamento_irrf()` (por volta da linha 7840 de main.py) não possui decorator `@app.get(...)` e portanto **não é registrada como endpoint**. Possivelmente deveria ser `GET /api/parcelamento/{cpf_trab}`.
