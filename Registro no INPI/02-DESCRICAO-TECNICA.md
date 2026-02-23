# 💻 Descrição Técnica do Software

**Título do Programa:** Sistema eSocial S-2500/S-2501  
**Versão:** 4.0.0  
**Data de Criação:** ___ / ___ / 2025 *(preencher com data do primeiro desenvolvimento)*  
**Data de Publicação:** ___ / ___ / 2026 *(se aplicável)*

---

## 📝 Descrição Resumida (máx. 500 caracteres)

```
Sistema web para processamento automatizado de eventos trabalhistas 
do eSocial (S-2500 - Processo Trabalhista e S-2501 - Informações de 
Tributos decorrentes de Processo Trabalhista). Inclui wizard interativo 
de 8 etapas, cálculo automático de tributos (INSS/IRRF/FGTS), geração 
e assinatura digital de XML, envio ao WebService do eSocial, integração 
SERPRO e schedulers automáticos de retornos e atualização de tabelas.
```

*(Caracteres: ~400 / 500)*

---

## 📋 Descrição Completa e Detalhada

### Finalidade do Software

O **Sistema eSocial S-2500/S-2501** foi desenvolvido para atender empresas, 
escritórios de contabilidade e departamentos de recursos humanos que precisam 
enviar informações sobre processos trabalhistas ao sistema eSocial do Governo 
Federal brasileiro.

O sistema automatiza todo o processo de:
- Coleta de dados de processos trabalhistas
- Validação das informações conforme legislação
- Cálculo de tributos (INSS, IRRF, FGTS)
- Geração de arquivos XML no formato oficial do eSocial
- Assinatura digital dos arquivos XML
- Envio aos servidores do eSocial
- Armazenamento e gestão de XMLs enviados

### Problemas que Resolve

1. **Complexidade do eSocial**: Simplifica o envio de eventos complexos (S-2500 e S-2501)
2. **Erros de Validação**: Reduz rejeições por validação incorreta de campos
3. **Cálculos Trabalhistas**: Automatiza cálculos de tributos sobre valores judiciais
4. **Conformidade Legal**: Garante aderência ao leiaute oficial do eSocial v S-1.3
5. **Rastreabilidade**: Mantém histórico completo de XMLs gerados e enviados
6. **Correção Monetária**: Cálculo automático SELIC + Multa sobre valores judiciais
7. **Automação**: Schedulers automáticos para retornos do eSocial e atualização de tabelas
8. **Integração Governamental**: Consulta SERPRO (CPF, CNPJ, Simples Nacional, CAEPF)

### Público-Alvo

- Analistas de Departamento Pessoal
- Contadores e Escritórios Contábeis
- Advogados Trabalhistas
- Gestores de RH
- Empresas de qualquer porte (MEI a Grandes Corporações)

---

## 🛠️ Características Técnicas

### Linguagens de Programação
```
Frontend:
  - JavaScript (ES6+)
  - JSX (React)
  - HTML5
  - CSS3

Backend:
  - Python 3.13
  - SQL (SQLite com SQLAlchemy ORM)
```

### Frameworks e Bibliotecas Principais
```
Frontend:
  - React 19.2.0
  - Material-UI (MUI) 7.3.7
  - React Router 7.9.5
  - Axios 1.13.2 (HTTP client)
  - jsPDF 3.0.4 (geração PDF)
  - react-scripts 5.0.1 (CRA build tool)

Backend:
  - FastAPI 0.109+
  - SQLAlchemy 2.x (ORM)
  - Pydantic (validação de dados)
  - python-jose (JWT)
  - lxml + signxml (processamento e assinatura XML)
  - cryptography (criptografia)
  - Zeep (cliente SOAP)
  - APScheduler (schedulers automáticos)
  - requests + httpx (HTTP clients)
  - ReportLab + openpyxl (relatórios PDF/Excel)
  - BeautifulSoup4 (parser HTML)

Testes:
  - Playwright (testes E2E)
  - React Testing Library
```

### Banco de Dados
```
- SQLite 3.x com WAL mode (Write-Ahead Logging)
- ORM: SQLAlchemy 2.x
- ~55 tabelas: drafts S-2500, cálculos S-2501, usuários, certificados, 
  cache SERPRO, procurações, correção monetária, parcelamentos
- Índices: cpf_trab, nr_proc_trab, status, company_id
- Arquivo: s2501.db (SQLite portabilidade total, sem serviço externo)
```

### Arquitetura
```
Tipo: Cliente-Servidor (Client-Server)
Padrão: SPA (Single Page Application) + REST API

┌───────────────────────────────┐
│  React 19 + MUI 7 Frontend │ ← navegador web (porta 3001)
│  (CRA / react-scripts)     │
└──────────────┬────────────────┘
               │ HTTP/REST (110+ endpoints)
               ▼
┌───────────────────────────────┐
│  FastAPI Backend           │ ← servidor Python (porta 8001)
│  (Uvicorn + 3 Schedulers)  │
└───────┬────────────┬───────────┘
        │            │
        ▼            ▼
┌─────────────┐  ┌────────────────────┐
│ SQLite DB   │  │ APIs Externas        │
│ (s2501.db)  │  │ • eSocial WebService │
│ ~55 tabelas │  │ • SERPRO CPF/CNPJ    │
└─────────────┘  │ • SERPRO Simples     │
                  │ • eSocial Tabelas    │
                  └────────────────────┘
```

### Tipo de Interface
```
- Web (navegador)
- Interface Gráfica (GUI)
- Design Responsivo (desktop, tablet, mobile)
- Interface de Linha de Comando (CLI) para scripts de manutenção
```

---

## 🎯 Funcionalidades Principais

### Módulo S-2500 (Processo Trabalhista)

#### Wizard de 8 Etapas:
1. **Informações do Evento** - Tipo de ambiente, retificação, versão do processo
2. **Dados do Empregador** - CNPJ/CPF, tipo de inscrição
3. **Dados do Processo** - Número do processo, vara, tribunal, data da sentença
4. **Dados do Trabalhador** - CPF, nome, data de nascimento
5. **Informações Contratuais** - Matrícula, categoria, CBO (autocomplete com 2.719 ocupações), admissão, rescisão
6. **Base de Tributos** - Períodos de cálculo com bases INSS/IRRF/FGTS
7. **Validação e Revisão** - Validação completa antes do envio
8. **Geração de XML** - Criação, assinatura digital, envio e consulta de retornos

#### Validações Automáticas:
- CPF válido (algoritmo de dígito verificador)
- CNPJ válido (auto-completar de 8 para 14 dígitos)
- Datas consistentes (admissão ≤ rescisão ≤ sentença)
- Campos obrigatórios conforme XSD eSocial S-1.3
- Formato de processo judicial (NNNNNNN-NN.NNNN.N.NN.NNNN)
- CBO conforme Tabela 50 do eSocial (atualização mensal automática)
- Autocomplete de municípios via tabela IBGE

### Módulo S-2501 (Tributos Decorrentes)

#### Funcionalidades:
- Importação automática de dados do S-2500 vinculado
- Herança automática do assinante do S-2500 (Titular ou Procuração)
- Cadastro de bases de cálculo por competência
- Cálculo automático de:
  - INSS (alíquotas progressivas, incluindo MEI 3%)
  - IRRF (tabela progressiva com parcelamento Art. 916 e judicial)
  - FGTS (8% ou 2% conforme categoria)
- Geração de XML S-2501 com detecção automática de retificação
- Validação de vínculo com S-2500 (exige status "Processado com Sucesso")
- Geração de XML S-2555 (Consolidação) e S-3500 (Exclusão)

### Módulo de Repositório WebService

#### Gestão de XMLs:
- Listagem de todos os eventos gerados (S-2500 e S-2501 separados)
- Busca por CPF, processo, período e status
- Filtros por status: draft, generated, signed, sent, processed, rejected
- Download de XMLs individuais ou em lote
- Reenvio de XMLs rejeitados
- Histórico de tentativas de envio
- Visualização de retornos S-5501

### Módulo de Certificado Digital e Procurações

#### Assinatura Digital:
- Upload de certificado A1 (.pfx) com ICP-Brasil
- Armazenamento seguro (senha criptografada com Fernet)
- Assinatura automática de XMLs
- Validação de validade do certificado

#### Procurações Eletrônicas:
- Cadastro manual de procurações
- Sincronização com sistema eSocial
- Seleção Titular/Procuração no envio S-2500

### Módulo de Automação (3 Schedulers)

- **Scheduler Retornos S-2500**: Verificação automática de retornos no eSocial
- **Scheduler Retornos S-5501**: Download automático de retornos de tributos
- **Scheduler Tabelas eSocial**: Atualização mensal de CBO (Tabela 50)

### Módulo de Correção Monetária

- Cálculo SELIC + Multa sobre valores judiciais
- Modos: Manual, Automático 100%, Automático Parcelamento
- Histórico de taxas SELIC armazenado

### Módulo SERPRO

- Consulta CPF (dados cadastrais)
- Consulta CNPJ (dados empresariais)
- Consulta Simples Nacional / MEI
- Consulta CAEPF
- Cache local de consultas para performance
- Criação de empresas/funcionários a partir de dados SERPRO

### Módulo de Relatórios

- Exportação PDF, Excel (XLSX) e CSV
- Exportação DCTFWeb
- Relatórios de correção monetária

---

## 🔒 Segurança e Conformidade

### Medidas de Segurança:
- [ ] Autenticação JWT (JSON Web Tokens)
- [ ] Criptografia de senhas (bcrypt)
- [ ] HTTPS/TLS em produção
- [ ] Sanitização de inputs (proteção contra XSS/SQL Injection)
- [ ] CORS configurado
- [ ] Rate limiting em APIs críticas
- [ ] Logs de auditoria

### Conformidade Legal:
- [x] eSocial - Leiaute S-1.3 (versão mais recente)
- [ ] LGPD - Lei Geral de Proteção de Dados (Lei nº 13.709/2018)
- [x] ICP-Brasil - Assinatura Digital (MP nº 2.200-2/2001)
- [x] CLT - Consolidação das Leis do Trabalho

---

## 📊 Dados e Estatísticas

### Tamanho Aproximado do Código
```
Linhas de Código (LOC):
  - Frontend (React): ~20.000 linhas
  - Backend (Python): ~12.000 linhas
  - Documentação (.md): ~15.000 linhas 
  - Total: ~47.000 linhas

Arquivos:
  - JavaScript/JSX: ~35 arquivos
  - Python: ~25 arquivos
  - Markdown (docs): ~100 arquivos
  - JSON/Config: ~15 arquivos
```

### Requisitos de Sistema

#### Cliente (Frontend):
```
- Navegador: Chrome 90+, Firefox 88+, Edge 90+, Safari 14+
- Resolução: 1366x768 ou superior
- JavaScript habilitado
- Conexão com internet (mínimo 2 Mbps)
```

#### Servidor (Backend):
```
- Sistema Operacional: Windows 10/11/Server 2019+, Linux (Ubuntu 20.04+)
- Python: 3.13 ou superior
- SQLite: incluso (sem instalação adicional)
- RAM: mínimo 4 GB
- Disco: mínimo 5 GB
- CPU: 2 cores ou mais
- Certificado Digital A1 (.pfx) válido ICP-Brasil
```

---

## 🌐 Campo de Aplicação

**Categoria Principal:** Gestão Empresarial / Recursos Humanos

**Subcategorias:**
- Folha de Pagamento
- Departamento Pessoal
- Contabilidade Trabalhista
- Compliance Fiscal
- eSocial / SPED

**Setores Econômicos Atendidos:**
- Todos os setores (obrigatoriedade do eSocial é universal)

---

## 🔄 Histórico de Versões

| Versão | Data | Descrição |
|--------|------|-----------|
| 4.0.0 | 21/02/2026 | Herança assinante S-2501, CBO Autocomplete, Scheduler Tabelas |
| 3.7.0 | 03/02/2026 | Correções críticas S-2500 (namespace, CNPJ, tpTrib) |
| 3.5.0 | 31/01/2026 | Logging inteligente, scripts PowerShell, IA tools |
| 3.0.0 | 25/01/2026 | Migração para SQLite, S-2500 normalizado |
| 2.0.0 | Jun/2025 | Parcelamento IRRF, reorganização |
| 1.5.0 | Mai/2025 | Scheduler S-5501 automático |
| 1.0.0 | ___/___/2025 | Versão inicial com S-2500 e S-2501 |

---

## 📄 Licenciamento

**Tipo de Licença:** [ ] Proprietária  [ ] Open Source  [ ] Mista

**Restrições de Uso:**
```
[ ] Uso comercial restrito
[ ] Modificação não permitida
[ ] Redistribuição não permitida
[ ] Uso exclusivo do titular
[ ] Outro: ____________________________________________________
```

---

## 📞 Suporte e Manutenção

**Tipo de Suporte Oferecido:**
```
[ ] E-mail
[ ] Telefone
[ ] Chat online
[ ] Tickets / Help Desk
[ ] Documentação online
[ ] Vídeos tutoriais
```

**Atualizações:**
```
[ ] Atualizações automáticas
[ ] Atualizações manuais
[ ] Frequência: Trimestral / Semestral / Anual / Conforme necessário
```

---

**Data de Elaboração:** 21/02/2026  
**Revisão:** v4.0  
**Aprovado por:** _________________________
