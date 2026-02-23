# 🔐 Resumo Hash - Registro INPI

**Data de Geração:** ___/___/2026  
**Arquivo Depositado:** sistema-esocial-s2500-s2501.zip

---

## 📋 Identificação do Programa de Computador

### Informações Básicas
```
Título do Programa: Sistema eSocial S-2500/S-2501

Versão: 4.0.0

Tipo: Sistema Web de Gestão de Eventos Trabalhistas

Data de Criação: ___/___/2025

Data de Publicação: ___/___/2026 (se aplicável)

País de Origem: Brasil
```

---

## 👤 Titularidade

### Autor(es)
```
Autor Principal:
Nome: _________________________________________________________
CPF: ___.___.___-__
Nacionalidade: Brasileira
Endereço: _____________________________________________________
```

### Titular dos Direitos
```
Nome/Razão Social: ____________________________________________
CPF/CNPJ: _____________________________________________________
Endereço: _____________________________________________________
```

---

## 💻 Características Técnicas

### Linguagens de Programação
```
- JavaScript (ES6+)
- Python 3.13
- HTML5
- CSS3
- SQL (SQLite com SQLAlchemy ORM)
```

### Tecnologias Utilizadas
```
Frontend:
  - React 19.2.0
  - Material-UI (MUI) 7.3.7
  - react-scripts 5.0.1 (CRA)
  - Axios 1.13.2
  - React Router 7.9.5
  - jsPDF 3.0.4

Backend:
  - FastAPI 0.109+
  - SQLAlchemy 2.x (ORM)
  - Pydantic (validação de dados)
  - python-jose (JWT)
  - lxml + signxml (processamento e assinatura XML)
  - cryptography (criptografia)
  - Zeep (cliente SOAP)
  - APScheduler (schedulers automáticos)
  - requests / httpx (HTTP clients)
  - ReportLab + openpyxl (relatórios PDF/Excel)
  - BeautifulSoup4 (parser HTML)

Banco de Dados:
  - SQLite 3.x (com WAL mode)

Testes:
  - Playwright (E2E)
  - React Testing Library
```

### Arquitetura
```
Tipo: Aplicação Web (Client-Server)
Modelo: SPA (Single Page Application) + REST API
Interface: Web Browser (GUI)
Portas: Frontend 3001 (proxy) | Backend 8001 | SQLite (embutido)
```

---

## 📝 Descrição Funcional

### Finalidade
Sistema web para automação do processo de envio de eventos trabalhistas 
ao eSocial do Governo Federal, especificamente:

- **S-2500**: Processo Trabalhista (dados do processo judicial)
- **S-2501**: Informações de Tributos decorrentes de Processo Trabalhista

### Principais Funcionalidades

#### Módulo S-2500 (Processo Trabalhista):
1. Wizard interativo de 8 etapas para coleta de dados
2. Validação automática conforme XSD do eSocial (leiaute S-1.3)
3. CBO Autocomplete com 2.719 ocupações (atualização mensal automática)
4. Autocomplete de municípios via tabela IBGE
5. Geração de XML compatível com layout oficial
6. Assinatura digital de XMLs (certificado A1 ICP-Brasil)
7. Seleção Titular/Procuração para envio
8. Envio ao WebService do eSocial
9. Tratamento de retornos (processado/rejeitado)

#### Módulo S-2501 (Tributos):
1. Importação automática de dados do S-2500 vinculado
2. Herança automática do assinante do S-2500 (Titular ou Procuração)
3. Cadastro de bases de cálculo por competência
4. Cálculo automático de tributos (INSS, IRRF, FGTS)
5. Detecção automática de retificação
6. Geração de XML S-2501, S-2555 (Consolidação), S-3500 (Exclusão)
7. Validação de consistência com S-2500

#### Módulo Repositório WebService:
1. Listagem separada de eventos S-2500 e S-2501
2. Busca e filtros avançados (CPF, processo, período, status)
3. Download de XMLs (individual ou em lote)
4. Reenvio de XMLs rejeitados
5. Histórico de tentativas de envio
6. Visualização de retornos S-5501

#### Módulo Certificado Digital e Procurações:
1. Upload de certificado digital A1 (.pfx) ICP-Brasil
2. Armazenamento seguro com senha criptografada (Fernet)
3. Assinatura automática de XMLs
4. Validação de validade do certificado
5. Cadastro e sincronização de procurações eletrônicas

#### Módulo de Automação (3 Schedulers):
1. Scheduler Retornos S-2500 (verificação automática)
2. Scheduler Retornos S-5501 (download automático de tributos)
3. Scheduler Tabelas eSocial (atualização mensal CBO - Tabela 50)

#### Módulo SERPRO:
1. Consulta CPF (dados cadastrais)
2. Consulta CNPJ (dados empresariais)
3. Consulta Simples Nacional / MEI
4. Consulta CAEPF
5. Cache local para performance
6. Criação de empresas/funcionários a partir de dados SERPRO

#### Módulo Correção Monetária:
1. Cálculo SELIC + Multa sobre valores judiciais
2. Modos: Manual, Automático 100%, Automático Parcelamento
3. Histórico de taxas SELIC armazenado

#### Módulo Relatórios:
1. Exportação PDF, Excel (XLSX) e CSV
2. Exportação DCTFWeb
3. Relatórios de correção monetária

### Diferenciais Técnicos
- Interface intuitiva com wizard passo-a-passo
- Validação em tempo real dos campos
- Cálculos automáticos de tributos trabalhistas
- Integração nativa com WebService do eSocial
- Integração SERPRO (CPF, CNPJ, Simples, CAEPF)
- 3 Schedulers automáticos para monitoramento contínuo
- CBO Autocomplete com atualização mensal automática
- Correção monetária SELIC + Multa
- Herança automática de assinante entre S-2500 e S-2501
- Arquitetura escalável (suporta múltiplos usuários / RBAC 4 roles)
- SQLite embutido (zero configuração de banco de dados)
- Documentação técnica completa (~15.000 linhas)

---

## 🎯 Campo de Aplicação

### Área Principal
Gestão Empresarial / Recursos Humanos / Folha de Pagamento

### Setores Atendidos
- Departamento Pessoal
- Escritórios de Contabilidade
- Advocacia Trabalhista
- Recursos Humanos
- Compliance Fiscal

### Público-Alvo
- Analistas de Departamento Pessoal
- Contadores
- Advogados Trabalhistas
- Gestores de RH
- Empresas de todos os portes

---

## 📊 Informações do Arquivo Depositado

### Arquivo ZIP
```
Nome do Arquivo: sistema-esocial-s2500-s2501.zip

Tamanho: _____________ MB

Data de Criação: ___/___/2026

Método de Compactação: ZIP (Deflate)
```

### Conteúdo do Arquivo
```
Estrutura depositada:
├── frontend/           (código-fonte React 19 + MUI 7)
├── python-backend/     (código-fonte FastAPI + SQLAlchemy)
├── e2e-tests/          (testes Playwright)
├── docs/               (documentação técnica)
├── scripts/            (scripts auxiliares)
├── agents/             (documentação de agentes IA)
├── README.md           (descrição geral)
├── package.json        (dependências frontend)
├── requirements.txt    (dependências backend)
└── start.ps1           (script de inicialização)

Linhas de Código: ~47.000
Arquivos: ~300+
```

---

## 🔐 HASH SHA-512

### Hash do Arquivo Depositado
```
Arquivo: sistema-esocial-s2500-s2501.zip

Algoritmo: SHA-512

Hash (cole aqui o hash gerado pelo script):
________________________________________________________________________
________________________________________________________________________
________________________________________________________________________
________________________________________________________________________
________________________________________________________________________
________________________________________________________________________
________________________________________________________________________
________________________________________________________________________
```

### Comando Utilizado para Gerar o Hash
```powershell
certutil -hashfile sistema-esocial-s2500-s2501.zip SHA512
```

### Data de Geração do Hash
```
Data: ___/___/2026
Hora: ___:___
```

---

## 📅 Datas Importantes

```
Data de Criação do Software: ___/___/2026

Data de Primeira Publicação: ___/___/2026 (se houver)

Data de Conclusão do Desenvolvimento: ___/___/2026

Data de Depósito no INPI: ___/___/2026
```

---

## 🔒 Declarações

### Declaração de Autoria
Declaro, sob as penas da lei, que sou o(a) autor(a) do programa de 
computador objeto deste pedido de registro, ou que possuo os direitos 
sobre o mesmo, e que as informações aqui prestadas são verdadeiras.

### Declaração de Originalidade
Declaro que o programa de computador aqui descrito é de minha autoria, 
sendo inédito e original, não constituindo cópia ou reprodução, parcial 
ou integral, de outro programa.

### Declaração de Completude
Declaro que o arquivo depositado contém a totalidade do código-fonte 
do programa de computador, em sua versão 4.0.0, conforme descrito neste 
resumo hash.

---

## ✍️ Assinaturas

```
Local: ______________________, Cidade/UF

Data: ___/___/2026


_________________________________
Assinatura do Titular
Nome: ________________________
CPF/CNPJ: ____________________
```

---

## 📎 Anexos

Lista de documentos anexados a este pedido:

- [ ] Este resumo hash (03-RESUMO-HASH.md em PDF)
- [ ] Arquivo ZIP do código-fonte (sistema-esocial-s2500-s2501.zip)
- [ ] Hash SHA-512 (hash-sha512.txt)
- [ ] Documento de identidade do titular
- [ ] Comprovante de pagamento da GRU
- [ ] Procuração (se aplicável)
- [ ] Contrato Social (pessoa jurídica)
- [ ] Outros: _______________________________________________

---

## 📋 Informações do Protocolo (preencher após protocolar)

```
Número do Pedido: BR __ ____ ______-_

Data do Protocolo: ___/___/2026

Número da GRU: _____________________________

Valor Pago: R$ _____________

Via de Pagamento: [ ] Boleto  [ ] PIX  [ ] Débito/Crédito
```

---

**Documento gerado em:** 21/02/2026  
**Para:** Registro de Programa de Computador - INPI  
**Versão do Template:** 4.0
