# 🔐 Resumo Hash - Registro INPI

**Data de Geração:** ___/___/2026  
**Arquivo Depositado:** sistema-esocial-s2500-s2501.zip

---

## 📋 Identificação do Programa de Computador

### Informações Básicas
```
Título do Programa: Sistema eSocial S-2500/S-2501

Versão: 1.0.0

Tipo: Sistema Web de Gestão de Eventos Trabalhistas

Data de Criação: ___/___/2026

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
- Python 3.11+
- HTML5
- CSS3
- SQL (MongoDB queries)
```

### Tecnologias Utilizadas
```
Frontend:
  - React 18.2.0
  - Material-UI (MUI) 5.x
  - Vite 5.x
  - Axios
  - React Router 6.x

Backend:
  - FastAPI 0.109+
  - PyMongo
  - Pydantic
  - python-jose
  - lxml
  - cryptography

Banco de Dados:
  - MongoDB 7.x

Testes:
  - Playwright
  - Pytest
```

### Arquitetura
```
Tipo: Aplicação Web (Client-Server)
Modelo: SPA (Single Page Application) + REST API
Interface: Web Browser (GUI)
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
2. Validação automática conforme XSD do eSocial (leiaute S-1.2)
3. Geração de XML compatível com layout oficial
4. Assinatura digital de XMLs (certificado A1 ICP-Brasil)
5. Envio ao WebService do eSocial
6. Tratamento de retornos (processado/rejeitado)

#### Módulo S-2501 (Tributos):
1. Importação automática de dados do S-2500 vinculado
2. Cadastro de bases de cálculo por competência
3. Cálculo automático de tributos (INSS, IRRF, FGTS)
4. Geração de XML S-2501
5. Validação de consistência com S-2500

#### Módulo Repositório:
1. Listagem de todos os XMLs gerados
2. Busca e filtros avançados (CPF, processo, período, status)
3. Download de XMLs (individual ou em lote)
4. Reenvio de XMLs rejeitados
5. Histórico de tentativas de envio

#### Módulo Certificado Digital:
1. Upload de certificado digital A1 (.pfx)
2. Armazenamento seguro com senha criptografada
3. Assinatura automática de XMLs
4. Validação de validade do certificado

### Diferenciais Técnicos
- Interface intuitiva com wizard passo-a-passo
- Validação em tempo real dos campos
- Cálculos automáticos de tributos trabalhistas
- Integração nativa com WebService do eSocial
- Arquitetura escalável (suporta múltiplos usuários)
- Testes automatizados E2E (Playwright)
- Documentação técnica completa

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
├── frontend/           (código-fonte React)
├── python-backend/     (código-fonte FastAPI)
├── e2e-tests/          (testes Playwright)
├── docs/               (documentação técnica)
├── scripts/            (scripts auxiliares)
├── README.md           (descrição geral)
├── package.json        (dependências frontend)
├── requirements.txt    (dependências backend)
└── docker-compose.yml  (configuração de containers)

Linhas de Código: ~26.000
Arquivos: ~270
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
do programa de computador, em sua versão 1.0.0, conforme descrito neste 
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

**Documento gerado em:** 12/02/2026  
**Para:** Registro de Programa de Computador - INPI  
**Versão do Template:** 1.0
