# 💻 Descrição Técnica do Software

**Título do Programa:** Sistema eSocial S-2500/S-2501  
**Versão:** 1.0.0  
**Data de Criação:** ___ / ___ / 2026 *(preencher com data do primeiro desenvolvimento)*  
**Data de Publicação:** ___ / ___ / 2026 *(se aplicável)*

---

## 📝 Descrição Resumida (máx. 500 caracteres)

```
Sistema web para processamento automatizado de eventos trabalhistas 
do eSocial (S-2500 - Processo Trabalhista e S-2501 - Informações de 
Tributos decorrentes de Processo Trabalhista). Permite coleta de dados 
via wizard interativo, validação conforme XSD oficial, geração de XML 
assinado digitalmente e envio ao WebService do eSocial do Governo Federal.
```

*(Caracteres: ~330 / 500)*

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
4. **Conformidade Legal**: Garante aderência ao leiaute oficial do eSocial v S-1.2
5. **Rastreabilidade**: Mantém histórico completo de XMLs gerados e enviados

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
  - Python 3.11+
  - SQL (queries do MongoDB)
```

### Frameworks e Bibliotecas Principais
```
Frontend:
  - React 18.2.0
  - Material-UI (MUI) 5.x
  - React Router 6.x
  - Axios (HTTP client)
  - Vite 5.x (build tool)

Backend:
  - FastAPI 0.109+
  - PyMongo (MongoDB driver)
  - Pydantic (validação de dados)
  - python-jose (JWT)
  - lxml (processamento XML)
  - cryptography (assinatura digital)

Testes:
  - Playwright (testes E2E)
  - Pytest (testes unitários backend)
  - React Testing Library
```

### Banco de Dados
```
- MongoDB 7.x (NoSQL)
- Coleções principais: s2500_events, s2501_events, users, certificates
- Índices: cpfTrab, nrProcTrab, status, createdAt
```

### Arquitetura
```
Tipo: Cliente-Servidor (Client-Server)
Padrão: SPA (Single Page Application) + REST API

┌─────────────────┐
│  React Frontend │ ← navegador web (porta 5173)
│   (Vite dev)    │
└────────┬────────┘
         │ HTTP/REST
         ▼
┌─────────────────┐
│  FastAPI Backend│ ← servidor Python (porta 8000)
│   (Uvicorn)     │
└────────┬────────┘
         │ MongoDB Driver
         ▼
┌─────────────────┐
│    MongoDB      │ ← banco de dados (porta 27017)
│   Database      │
└─────────────────┘
         │
         ▼
┌─────────────────┐
│   eSocial Web   │ ← integração externa
│    Services     │
└─────────────────┘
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
5. **Informações Contratuais** - Matrícula, categoria, admissão, rescisão
6. **Revisão de Dados** - Validação antes do envio
7. **Confirmação Final** - Última verificação
8. **Geração de XML** - Criação e assinatura do arquivo

#### Validações Automáticas:
- CPF válido (algoritmo de dígito verificador)
- CNPJ válido
- Datas consistentes (admissão < rescisão < sentença)
- Campos obrigatórios conforme tabela eSocial
- Formato de processo judicial (XXX.XXX-XX.XXXX.X.XX.XXXX)

### Módulo S-2501 (Tributos Decorrentes)

#### Funcionalidades:
- Importação automática de dados do S-2500 vinculado
- Cadastro de bases de cálculo por competência
- Cálculo automático de:
  - INSS (alíquotas progressivas)
  - IRRF (tabela progressiva)
  - FGTS (8% ou 2% conforme categoria)
- Geração de XML S-2501
- Validação de vínculo com S-2500

### Módulo de Repositório

#### Gestão de XMLs:
- Listagem de todos os eventos gerados
- Busca por CPF, processo, período
- Filtros por status: draft, generated, signed, sent, processed, rejected
- Download de XMLs individuais ou em lote
- Reenvio de XMLs rejeitados
- Histórico de tentativas de envio

### Módulo de Certificado Digital

#### Assinatura Digital:
- Upload de certificado A1 (.pfx)
- Armazenamento seguro (senha criptografada)
- Assinatura automática de XMLs
- Validação de validade do certificado
- Múltiplos certificados por empresa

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
- [ ] eSocial - Leiaute S-1.2 (Portaria MF nº 671/2021)
- [ ] LGPD - Lei Geral de Proteção de Dados (Lei nº 13.709/2018)
- [ ] ICP-Brasil - Assinatura Digital (MP nº 2.200-2/2001)
- [ ] CLT - Consolidação das Leis do Trabalho

---

## 📊 Dados e Estatísticas

### Tamanho Aproximado do Código
```
Linhas de Código (LOC):
  - Frontend (React): ~15.000 linhas
  - Backend (Python): ~8.000 linhas
  - Testes (Playwright/Pytest): ~3.000 linhas
  - Total: ~26.000 linhas

Arquivos:
  - JavaScript/JSX: ~120 arquivos
  - Python: ~45 arquivos
  - Markdown (docs): ~80 arquivos
  - JSON/Config: ~25 arquivos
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
- Sistema Operacional: Windows Server 2019+, Linux (Ubuntu 20.04+)
- Python: 3.11 ou superior
- MongoDB: 7.0 ou superior
- RAM: mínimo 4 GB
- Disco: mínimo 20 GB
- CPU: 2 cores ou mais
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
| 1.0.0 | ___/___/2026 | Versão inicial com S-2500 e S-2501 |
| 0.9.0 | ___/___/2026 | Beta com testes E2E completos |
| 0.5.0 | ___/___/2026 | Protótipo com wizard funcional |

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

**Data de Elaboração:** 12/02/2026  
**Revisão:** v1.0  
**Aprovado por:** _________________________
