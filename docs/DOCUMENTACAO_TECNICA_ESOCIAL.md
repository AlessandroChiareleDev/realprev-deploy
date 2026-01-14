# 📚 Documentação Técnica - Sistema eSocial S-2501

> **Sistema de Gestão de Tributos Decorrentes de Processo Trabalhista**  
> Versão: 2.0 | Data: Junho 2025

---

## 📋 Índice

1. [Visão Geral](#1-visão-geral)
2. [Arquitetura do Sistema](#2-arquitetura-do-sistema)
3. [Estrutura de Pastas](#3-estrutura-de-pastas)
4. [Backend (Python/FastAPI)](#4-backend-pythonfastapi)
5. [Banco de Dados](#5-banco-de-dados)
6. [Módulo de Cálculos](#6-módulo-de-cálculos)
7. [Geração de XML eSocial](#7-geração-de-xml-esocial)
8. [Comunicação com WebService eSocial](#8-comunicação-com-webservice-esocial)
9. [Scheduler Automático S-5501](#9-scheduler-automático-s-5501)
10. [Frontend (React)](#10-frontend-react)
11. [API Endpoints](#11-api-endpoints)
12. [Fluxos de Trabalho](#12-fluxos-de-trabalho)
13. [Configurações e Ambientes](#13-configurações-e-ambientes)
14. [Segurança](#14-segurança)
15. [Tabelas de Suporte](#15-tabelas-de-suporte)
16. [Troubleshooting](#16-troubleshooting)

---

## 1. Visão Geral

### 1.1 Objetivo
Sistema completo para gerenciamento de tributos decorrentes de processos trabalhistas, integrando com o eSocial através dos eventos:
- **S-2501**: Informações de Tributos Decorrentes de Processo Trabalhista
- **S-2555**: Solicitação de Consolidação das Informações
- **S-3500**: Exclusão de Eventos
- **S-5501**: Retorno de Tributos (resposta do governo)

### 1.2 Tecnologias Utilizadas

| Componente | Tecnologia | Versão |
|------------|-----------|--------|
| Backend | Python + FastAPI | 3.13+ |
| Banco de Dados | SQLite | 3.x |
| ORM | SQLAlchemy | 2.x |
| Frontend | React | 18.x |
| Autenticação | JWT + bcrypt | - |
| Scheduler | APScheduler | 3.x |
| XML | lxml | 5.x |
| SOAP Client | Zeep | 4.x |
| Criptografia | Fernet (cryptography) | - |

### 1.3 Funcionalidades Principais

- ✅ Cadastro de empregadores e trabalhadores
- ✅ Cálculo automático de contribuições previdenciárias
- ✅ Cálculo de IRRF com parcelamento (Art. 916 CPC e Judicial)
- ✅ Geração de XML S-2501, S-2555, S-3500
- ✅ Assinatura digital de XMLs com certificado A1
- ✅ Envio automático para WebService eSocial
- ✅ Download automático de retornos S-5501
- ✅ Gestão de certificados digitais
- ✅ Auditoria de ações (logs de usuário)
- ✅ Controle de acesso por perfis (RBAC)

---

## 2. Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React)                         │
│                    http://localhost:3000                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/REST (axios)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     BACKEND (FastAPI)                            │
│                    http://localhost:8001                         │
│  ┌──────────────┬──────────────┬──────────────┬───────────────┐ │
│  │   Auth       │  Endpoints   │  Scheduler   │  XML Gen      │ │
│  │   (JWT)      │  (CRUD)      │  (S-5501)    │  (lxml)       │ │
│  └──────────────┴──────────────┴──────────────┴───────────────┘ │
└─────────────────────────────────────────────────────────────────┘
         │                    │                         │
         ▼                    ▼                         ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────┐
│   SQLite DB     │  │  Certificados   │  │  WebService eSocial │
│   s2501.db      │  │     (.pfx)      │  │   (SOAP/HTTPS)      │
└─────────────────┘  └─────────────────┘  └─────────────────────┘
```

---

## 3. Estrutura de Pastas

```
Projeto/
├── docs/                          # Documentação do projeto
│   ├── readme/                    # READMEs diversos
│   ├── planos/                    # Planos de implementação
│   ├── layouts/                   # Layouts de eventos eSocial
│   └── investigacoes/             # Logs de investigação
│
├── frontend/                      # Aplicação React
│   ├── src/
│   │   ├── App.js                 # Componente principal
│   │   ├── MainForm.js            # Formulário principal (~4000 linhas)
│   │   ├── Login.js               # Tela de login
│   │   ├── Register.js            # Tela de registro
│   │   └── components/
│   │       ├── AdminUsers.js      # Gestão de usuários
│   │       ├── AuditLogs.js       # Logs de auditoria
│   │       ├── CertificadoManager.js  # Gestão de certificados
│   │       ├── ChangePassword.js  # Troca de senha
│   │       ├── ReposWebService.js # Repositório WebService
│   │       └── Settings.js        # Configurações
│   └── package.json
│
├── python-backend/                # API FastAPI
│   ├── main.py                    # Endpoints principais (~3900 linhas)
│   ├── models.py                  # Modelos SQLAlchemy (~800 linhas)
│   ├── schemas.py                 # Schemas Pydantic
│   ├── database.py                # Configuração do banco
│   ├── config.py                  # Configurações centralizadas
│   ├── calculation_logic.py       # Cálculos previdenciários (~666 linhas)
│   ├── calculation_imposto.py     # Cálculos IRRF parcelamento
│   ├── scheduler_s5501.py         # Robô automático S-5501 (~469 linhas)
│   ├── s2501.db                   # Banco de dados SQLite
│   │
│   ├── esocial/                   # Módulo eSocial
│   │   ├── xml_generator.py       # Gerador XML S-2501 (~1028 linhas)
│   │   ├── s2555_generator.py     # Gerador XML S-2555
│   │   ├── xml_signer.py          # Assinatura digital
│   │   ├── xml_validator.py       # Validação de XMLs
│   │   ├── esocial_client.py      # Cliente SOAP (~817 linhas)
│   │   ├── certificate_manager.py # Gestão de certificados (~184 linhas)
│   │   ├── s5501_parser.py        # Parser de retorno S-5501
│   │   └── comparador_dados.py    # Comparação de dados
│   │
│   ├── _debug_xml/                # XMLs de debug (temporários)
│   ├── _testes/                   # Scripts de teste
│   ├── _scripts_migracao/         # Scripts de migração de banco
│   ├── _xml_exemplos/             # XMLs de exemplo
│   └── imports/                   # Scripts de importação de dados
│
└── .venv/                         # Ambiente virtual Python
```

---

## 4. Backend (Python/FastAPI)

### 4.1 Arquivo Principal: `main.py`

O arquivo `main.py` contém aproximadamente **3.900 linhas** com todos os endpoints da API.

#### 4.1.1 Inicialização

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .scheduler_s5501 import iniciar_scheduler

app = FastAPI()

# CORS para permitir acesso do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Iniciar scheduler automático S-5501
@app.on_event("startup")
def startup_event():
    iniciar_scheduler()
```

#### 4.1.2 Autenticação JWT

```python
# Configuração
SECRET_KEY = "sua_chave_secreta"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 horas

# Funções principais
def create_access_token(data: dict, expires_delta: timedelta = None)
def verify_token(token: str)
def get_current_user(token: str = Depends(oauth2_scheme))
```

### 4.2 Arquivo de Modelos: `models.py`

Contém **42 tabelas** definidas com SQLAlchemy. Principais grupos:

#### Tabelas Principais
| Tabela | Descrição |
|--------|-----------|
| `users` | Usuários do sistema |
| `ide_empregadors` | Dados do empregador |
| `evt_cont_procs` | Eventos de processo trabalhista |
| `ide_trabs` | Dados do trabalhador |
| `calc_tribs` | Cálculos tributários por período |
| `info_cr_contribs` | Contribuições previdenciárias |
| `info_crirfs` | Informações de IRRF |
| `info_irs` | Detalhes do Imposto de Renda |

#### Tabelas de Parcelamento
| Tabela | Descrição |
|--------|-----------|
| `parcelamento` | Parcelamento previdenciário (base-0) |
| `info_crirfs_p` | Parcelamento IRRF - Contribuições |
| `info_irs_p` | Parcelamento IRRF - Rendimentos |

#### Tabelas de Suporte
| Tabela | Descrição |
|--------|-----------|
| `cnae` | Códigos CNAE (1473 registros) |
| `fpas` | Códigos FPAS e contribuições |
| `fae` | Fator de Acidente de Trabalho (4 registros) |
| `tipo_depen` | Tipos de dependentes (11 registros) |
| `tabCRPrev` | Códigos de Receita Previdenciária |

#### Tabelas WebService
| Tabela | Descrição |
|--------|-----------|
| `repos_web_service` | Repositório de envios |
| `certificados` | Certificados digitais |
| `retorno_s5501` | Retornos do eSocial |
| `retorno_s5501_tributos` | Tributos do retorno |
| `retorno_s5501_contrib` | Contribuições do retorno |
| `retorno_s5501_irrf` | IRRF do retorno |

### 4.3 Arquivo de Configuração: `config.py`

```python
# Ambientes disponíveis
ESOCIAL_AMBIENTE = os.getenv('ESOCIAL_AMBIENTE', 'producao_restrita')
# Opções: 'homologacao', 'producao_restrita', 'producao'

# Tipo de ambiente para XMLs
ESOCIAL_TP_AMB = "1" if ESOCIAL_AMBIENTE == 'producao' else "2"

# URLs WebService
ESOCIAL_URLS = {
    'producao': {...},
    'producao_restrita': {...},
    'homologacao': {...}
}

# Scheduler
SCHEDULER_INTERVAL_MINUTES = 15  # Verificação a cada 15 minutos
SCHEDULER_ALERT_DAYS = 3         # Alertar após 3 dias sem retorno
```

### 4.4 Arquivo de Banco: `database.py`

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_PATH = os.path.join(BASE_DIR, "s2501.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False, "timeout": 60}
)

# WAL mode para melhor concorrência
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

---

## 5. Banco de Dados

### 5.1 Diagrama de Relacionamentos Principais

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  ide_empregadors │────▶│   evt_cont_procs │────▶│     ide_trabs    │
│  (Empregador)    │     │   (Evento)       │     │   (Trabalhador)  │
└──────────────────┘     └──────────────────┘     └────────┬─────────┘
                                                           │
         ┌─────────────────────────────────────────────────┼─────────────────┐
         │                         │                       │                 │
         ▼                         ▼                       ▼                 ▼
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐    ┌────────────┐
│   calc_tribs     │     │   info_crirfs    │     │  info_ir_complems│    │ parcelamento│
│ (Cálc. Período)  │     │     (IRRF)       │     │  (IR Complem)    │    │ (Parcelas)  │
└────────┬─────────┘     └────────┬─────────┘     └──────────────────┘    └────────────┘
         │                        │
         ▼                        ▼
┌──────────────────┐     ┌──────────────────┐
│ info_cr_contribs │     │    info_irs      │
│ (Contribuições)  │     │ (Rendimentos IR) │
└──────────────────┘     └──────────────────┘
```

### 5.2 Tabela de Contagem de Registros

| Tabela | Registros |
|--------|-----------|
| cnae | 1473 |
| tipo_depen | 11 |
| repos_web_service | 9 |
| fae | 4 |
| parcelamento | 14 |
| info_crirfs_p | 14 |
| info_irs_p | 14 |

### 5.3 Relacionamentos por CPF

O campo `cpfTrab` é a chave principal para relacionar:
- `ide_trabs.cpfTrab` → `parcelamento.cpf`
- `ide_trabs.cpfTrab` → `ResultCalc.cpf`
- `ide_trabs.cpfTrab` → `repos_web_service.cpfTrab`
- `ide_trabs.cpfTrab` → `ajuste_gilrat.cpffuncionario`

---

## 6. Módulo de Cálculos

### 6.1 Cálculos Previdenciários (`calculation_logic.py`)

#### 6.1.1 Função Principal: `calculate_preview()`

Calcula contribuições sem salvar no banco:

```python
def calculate_preview(data, params, db):
    """
    Entrada:
    - data: Dados do formulário (S2501Create)
    - params: Parâmetros de cálculo
    - db: Sessão do banco
    
    Processamento:
    1. Busca CNAE do empregador → obtém codfpas e RAT
    2. Busca FAE → obtém alíquota adicional
    3. Para cada período (perRef):
       - Calcula INSS: base × alíquota
       - Calcula GILRAT: base × (RAT × ajuste + FAE)
       - Calcula contribuições de terceiros (SENAI, SESI, etc.)
    
    Retorno:
    - result_calcs: Lista de cálculos por período
    - parcelamentos: Lista de parcelas (se aplicável)
    """
```

#### 6.1.2 Função de Persistência: `calculate_and_store()`

Calcula e salva no banco:

```python
def calculate_and_store(cpf, db, has_installment, installment_type, num_installments, per_apur_pgto):
    """
    1. Busca dados do trabalhador pelo CPF
    2. Executa mesmos cálculos do preview
    3. Salva em ResultCalc (consolidado)
    4. Se parcelamento: salva em parcelamento (parcelas)
    """
```

#### 6.1.3 Contribuições Calculadas

| Contribuição | Descrição | Código Receita |
|--------------|-----------|----------------|
| INSS Mensal | Contribuição do segurado | 108201 |
| INSS 13º | Contribuição 13º salário | 108201 |
| GILRAT | Grau de Incidência de Incapacidade | Variável |
| Contrib. Patronal | 20% sobre remuneração | 108201 |
| Salário-Educação | 2,5% | 115201 |
| INCRA | 0,2% | - |
| SENAI/SENAC | 1,0% | - |
| SESI/SESC | 1,5% | - |
| SEBRAE | 0,6% | - |
| SEST/SENAT | Transporte | - |

#### 6.1.4 Parcelamento Previdenciário

**Art. 916 CPC (parcela base-0):**
- Parcela 0: 30% do valor total
- Parcelas 1-6: 70% dividido em até 6 parcelas

**Judicial:**
- Divisão igual pelo número de parcelas definido

### 6.2 Cálculos IRRF (`calculation_imposto.py`)

#### 6.2.1 Função: `calcular_parcelas()` (Art. 916 CPC)

```python
def calcular_parcelas(valor_total) -> list:
    """
    Distribuição Art. 916 CPC:
    - Primeira parcela: 30% do valor
    - Parcelas 2-6: Restante dividido igualmente
    - Última parcela: Ajuste de arredondamento
    
    Retorno: Lista de 7 valores decimais
    """
    primeira = round(valor_total * 0.30, 2)
    restantes = round((valor_total - primeira) / 6, 2)
    parcelas = [primeira] + [restantes] * 5
    ultima = round(valor_total - sum(parcelas), 2)
    parcelas.append(ultima)
    return parcelas
```

#### 6.2.2 Função: `calcular_parcelas_judicial()`

```python
def calcular_parcelas_judicial(valor_total, num_parcelas: int) -> list:
    """
    Divisão igual pelo número de parcelas.
    Última parcela ajusta arredondamento.
    """
    valor_parcela = round(valor_total / num_parcelas, 2)
    parcelas = [valor_parcela] * (num_parcelas - 1)
    ultima = round(valor_total - sum(parcelas), 2)
    parcelas.append(ultima)
    return parcelas
```

#### 6.2.3 Campos Parcelados (IRRF)

| Campo | Descrição |
|-------|-----------|
| vrRendTrib | Rendimento Tributável |
| vrRendTrib13 | Rendimento Tributável 13º |
| vrRendMoleGrave | Rendimento Moléstia Grave |
| vrRendMoleGrave13 | Rendimento Moléstia Grave 13º |
| vrRendIsen65 | Rendimento Isento +65 anos |
| vrJurosMora | Juros de Mora |
| vrJurosMora13 | Juros de Mora 13º |
| vrPrevOficial | Previdência Oficial |
| vrPrevOficial13 | Previdência Oficial 13º |
| vrCR | Valor da Contribuição |
| vrCR13 | Valor da Contribuição 13º |

---

## 7. Geração de XML eSocial

### 7.1 S-2501: Informações de Tributos (`xml_generator.py`)

#### 7.1.1 Estrutura do XML S-2501

```xml
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtContProc/v_S_01_03_00">
  <evtContProc Id="ID1123456780001232024060100001">
    <ideEvento>
      <indRetif>1</indRetif>
      <tpAmb>2</tpAmb>
      <procEmi>1</procEmi>
      <verProc>1.0</verProc>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>1</tpInsc>
      <nrInsc>12345678</nrInsc>
    </ideEmpregador>
    <ideProc>
      <nrProcTrab>0000123-45.2020.5.02.0001</nrProcTrab>
      <perApurPgto>2024-06</perApurPgto>
      <obs>Art. 916 CPC - Parcela 1/7</obs>
    </ideProc>
    <ideTrab cpfTrab="12345678901">
      <calcTrib perRef="2020-01">
        <vrBcCpMensal>5000.00</vrBcCpMensal>
        <infoCRContrib tpCR="108201" vrCR="400.00"/>
      </calcTrib>
      <infoCRIRRF tpCR="058806" vrCR="150.00">
        <infoIR vrRendTrib="3000.00"/>
      </infoCRIRRF>
    </ideTrab>
  </evtContProc>
</eSocial>
```

#### 7.1.2 Funções do Gerador

| Função | Descrição |
|--------|-----------|
| `generate_s2501_xml()` | Função principal de geração |
| `format_cpf()` | Remove formatação do CPF |
| `format_cnpj()` | Remove formatação do CNPJ |
| `format_cnpj_raiz()` | Extrai 8 primeiros dígitos |
| `format_decimal()` | Formata decimais (2 casas) |
| `format_periodo()` | Converte MM/YYYY → YYYY-MM |
| `format_tpcr_s2501()` | Formata código de receita (6 dígitos) |
| `_add_info_rra()` | Adiciona seção infoRRA |
| `_add_ded_depen()` | Adiciona seção dedDepen |
| `_add_pen_alim()` | Adiciona seção penAlim |
| `_add_info_proc_ret()` | Adiciona seção infoProcRet |

#### 7.1.3 Geração com Parcelamento

Quando há parcelamento, o XML inclui:

```python
# Campo obs com informação da parcela
if parcelamento:
    if tipo == 'art916':
        obs = f"Art. 916 CPC - Parcela {nro_parcela}/{total_parcelas}"
    else:
        obs = f"Judicial - Parcela {nro_parcela}/{total_parcelas}"

# Valores de calcTrib usando basecal/basecaldec da tabela parcelamento
```

### 7.2 S-2555: Consulta de Consolidação (`s2555_generator.py`)

```python
class S2555Generator:
    """Gera XML para solicitar consolidação de informações"""
    
    def gerar_xml(self, dados: dict) -> str:
        """
        Dados necessários:
        - cpf_trab: CPF do trabalhador
        - processo: Número do processo
        - per_apur_pgto: Período de apuração (AAAA-MM)
        - tp_insc: Tipo de inscrição (1=CNPJ, 2=CPF)
        - nr_insc: Número de inscrição
        - tp_amb: Tipo de ambiente (1=Prod, 2=Homolog)
        """
```

### 7.3 S-3500: Exclusão de Eventos

Gerado para excluir eventos enviados anteriormente, utilizando o número de recibo.

---

## 8. Comunicação com WebService eSocial

### 8.1 Cliente SOAP (`esocial_client.py`)

#### 8.1.1 URLs dos WebServices

```python
URLS = {
    'producao': {
        'envio': 'https://webservices.esocial.gov.br/.../WsEnviarLoteEventos.svc',
        'consulta': 'https://webservices.esocial.gov.br/.../WsConsultarLoteEventos.svc'
    },
    'producao_restrita': {
        'envio': 'https://webservices.producaorestrita.esocial.gov.br/.../WsEnviarLoteEventos.svc',
        'consulta': 'https://webservices.producaorestrita.esocial.gov.br/.../WsConsultarLoteEventos.svc'
    }
}
```

#### 8.1.2 Fluxo de Envio

```
1. Carregar certificado .pfx
2. Extrair chave privada e certificado
3. Criar arquivos temporários PEM
4. Configurar sessão HTTP com certificado
5. Criar cliente SOAP (zeep)
6. Enviar lote de eventos
7. Receber protocolo de envio
8. Consultar retorno com protocolo
```

### 8.2 Gestão de Certificados (`certificate_manager.py`)

#### 8.2.1 Funcionalidades

| Método | Descrição |
|--------|-----------|
| `encrypt_password()` | Criptografa senha do certificado |
| `decrypt_password()` | Descriptografa senha armazenada |
| `validate_pfx()` | Valida certificado e extrai informações |

#### 8.2.2 Informações Extraídas do Certificado

- CNPJ do titular
- Nome do titular
- Autoridade emissora
- Número de série
- Data de validade
- Status (válido/vencido)

### 8.3 Assinatura Digital (`xml_signer.py`)

Assina XMLs com certificado A1 conforme padrões do eSocial.

---

## 9. Scheduler Automático S-5501

### 9.1 Configuração (`scheduler_s5501.py`)

```python
from apscheduler.schedulers.background import BackgroundScheduler

# Executa a cada 15 minutos
scheduler = BackgroundScheduler()
scheduler.add_job(
    verificar_e_baixar_s5501_pendentes,
    'interval',
    minutes=SCHEDULER_INTERVAL_MINUTES,  # 15
    id='s5501_checker'
)
```

### 9.2 Fluxo de Verificação

```
1. Buscar registros com protocolo mas sem S-5501
   (repos_web_service.status = 'S' e sem retorno_s5501)

2. Para cada registro pendente:
   a. Buscar certificado ativo
   b. Descriptografar senha
   c. Consultar eSocial com protocolo
   d. Se retorno disponível:
      - Parsear XML S-5501
      - Salvar dados em retorno_s5501
      - Atualizar status do registro

3. Gerar log de execução (s5501_scheduler_resumo.json)
```

### 9.3 Logs do Scheduler

#### Arquivo de Log: `s5501_scheduler.log`
```
2025-06-15 10:00:00 - S5501Scheduler - INFO - 🔄 Iniciando verificação de S-5501 pendentes...
2025-06-15 10:00:01 - S5501Scheduler - INFO - ✅ Nenhum registro pendente encontrado
```

#### Resumo JSON: `s5501_scheduler_resumo.json`
```json
[
  {
    "timestamp": "2025-06-15 10:00:00",
    "total_pendentes": 0,
    "processos": []
  }
]
```

### 9.4 Endpoints do Scheduler

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/api/esocial/s5501/scheduler/status` | GET | Status do scheduler |
| `/api/esocial/s5501/scheduler/logs` | GET | Últimos logs de execução |
| `/api/esocial/s5501/scheduler/log-tecnico` | GET | Log técnico detalhado |

---

## 10. Frontend (React)

### 10.1 Estrutura de Componentes

```
src/
├── App.js                 # Roteamento principal
├── MainForm.js            # Formulário principal (~4000 linhas)
├── Login.js               # Tela de autenticação
├── Register.js            # Registro de usuários
└── components/
    ├── AdminUsers.js      # CRUD de usuários (admin)
    ├── AuditLogs.js       # Visualização de logs
    ├── CertificadoManager.js  # Upload/gestão de certificados
    ├── ChangePassword.js  # Alteração de senha
    ├── ReposWebService.js # Lista de envios ao eSocial
    └── Settings.js        # Configurações do sistema
```

### 10.2 MainForm.js - Componente Principal

#### 10.2.1 Estados Principais

```javascript
const [formData, setFormData] = useState({
  ideEmpregador: { ... },
  evtContProc: { ... },
  ideTrab: { ... },
  calculoTributos: [],
  infoCRIRRF: [],
  infoIRComplem: { ... }
});

const [workers, setWorkers] = useState([]);
const [selectedCpf, setSelectedCpf] = useState(null);
const [calculationResult, setCalculationResult] = useState(null);
```

#### 10.2.2 Funções de Formatação

| Função | Descrição |
|--------|-----------|
| `toCurrency()` | Formata número para moeda brasileira |
| `toMonthYearString()` | Converte data para MM/YYYY |
| `toDateString()` | Converte data para DD/MM/YYYY |
| `formatCPF()` | Formata CPF com pontuação |
| `validateCPF()` | Valida dígitos verificadores |
| `validateCNPJ()` | Valida dígitos verificadores |

#### 10.2.3 Seções do Formulário

1. **Dados do Empregador** - CNPJ, CNAE, FAE, Natureza Jurídica
2. **Dados do Processo** - Número, tipo, período
3. **Dados do Trabalhador** - CPF, observações
4. **Cálculo de Tributos** - Períodos, bases de cálculo
5. **IRRF** - Rendimentos, deduções, RRA
6. **Dependentes** - Dados para dedução
7. **Parcelamento** - Configuração de parcelas

### 10.3 Componente ReposWebService.js

Exibe lista de eventos enviados ao eSocial com:
- Status de envio (S = Sucesso, R = Rejeitado)
- Protocolo de envio
- Data de envio/recepção
- Ocorrências (erros)
- Ações: Visualizar XML, Download, Baixar S-5501

### 10.4 Componente CertificadoManager.js

- Upload de certificado .pfx
- Validação de senha
- Exibição de informações do certificado
- Indicador de validade
- Ativação/desativação

---

## 11. API Endpoints

### 11.1 Autenticação

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `POST /token` | POST | Login - retorna JWT |
| `POST /register` | POST | Registro de usuário |
| `PUT /users/me/password` | PUT | Alterar senha |
| `GET /users/me/` | GET | Dados do usuário logado |

### 11.2 Usuários (Admin)

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `GET /users/` | GET | Listar usuários |
| `POST /users` | POST | Criar usuário |
| `PUT /users/{id}` | PUT | Atualizar usuário |
| `DELETE /users/{id}` | DELETE | Excluir usuário |

### 11.3 Tabelas de Suporte

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `GET /tabcrprev/` | GET | Códigos de receita |
| `GET /tipodepen/` | GET | Tipos de dependentes |
| `GET /api/fae/` | GET | Alíquotas FAE |
| `GET /api/config/ambiente` | GET | Configuração atual |

### 11.4 Trabalhadores e Processos

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `GET /workers/` | GET | Listar trabalhadores |
| `POST /evtcontproc/` | POST | Criar evento de processo |
| `GET /evtcontproc/{cpf}` | GET | Buscar por CPF |
| `PUT /ideevento/{cpf}` | PUT | Atualizar evento |
| `GET /api/workers` | GET | Lista resumida |
| `GET /api/processes` | GET | Lista de processos |
| `GET /api/processes/cpf/{cpf}` | GET | Processos por CPF |

### 11.5 Cálculos

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `POST /calculate-preview/{cpf}` | POST | Prévia de cálculo |
| `POST /calculate/{cpf}` | POST | Calcular e salvar |
| `DELETE /calculation/{cpf}` | DELETE | Excluir cálculos |

### 11.6 Repositório WebService

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `GET /repos-webservice/` | GET | Listar todos |
| `GET /repos-webservice/{cpf}` | GET | Filtrar por CPF |
| `POST /repos-webservice/` | POST | Criar registro |
| `PUT /repos-webservice/{id}` | PUT | Atualizar |
| `DELETE /repos-webservice/{id}` | DELETE | Excluir |

### 11.7 Geração de XML

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `POST /api/esocial/s2501/generate` | POST | Gerar XML S-2501 |
| `POST /api/esocial/s2555/generate` | POST | Gerar XML S-2555 |
| `POST /api/esocial/s3500/generate` | POST | Gerar XML S-3500 |
| `GET /api/esocial/download/{id}` | GET | Download do XML |
| `GET /api/esocial/preview/{id}` | GET | Visualizar XML |

### 11.8 Certificados

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `POST /api/certificado/upload` | POST | Upload de certificado |
| `GET /api/certificado/ativo` | GET | Certificado ativo |
| `DELETE /api/certificado/{id}` | DELETE | Excluir certificado |

### 11.9 Envio e Consulta eSocial

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `POST /api/esocial/assinar/{id}` | POST | Assinar XML |
| `GET /api/esocial/verificar-assinatura/{id}` | GET | Verificar assinatura |
| `POST /api/esocial/enviar/{id}` | POST | Enviar ao eSocial |
| `GET /api/esocial/consultar/{id}` | GET | Consultar protocolo |
| `GET /api/esocial/retorno/{id}` | GET | Obter retorno |
| `GET /api/esocial/retorno/download/{id}` | GET | Download retorno |

### 11.10 S-5501 (Retorno)

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `POST /api/esocial/s5501/processar/{id}` | POST | Processar retorno |
| `POST /api/esocial/s5501/baixar-automatico/{id}` | POST | Baixar S-5501 |
| `GET /api/esocial/s5501/visualizar/{id}` | GET | Visualizar dados |
| `GET /api/esocial/s5501/download/{id}` | GET | Download XML |

### 11.11 Parcelamento IRRF

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `POST /api/parcelamento/calcular` | POST | Calcular parcelas |
| `POST /api/parcelamento/salvar` | POST | Salvar parcelamento |
| `GET /api/parcelamento/{cpf}/detalhes` | GET | Detalhes por CPF |
| `DELETE /api/parcelamento/{cpf}` | DELETE | Excluir parcelamento |

### 11.12 Logs de Auditoria

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `GET /user-logs/` | GET | Listar logs |
| `DELETE /user-logs/` | DELETE | Limpar logs |
| `POST /user-logs/manual-entry` | POST | Adicionar entrada manual |

---

## 12. Fluxos de Trabalho

### 12.1 Fluxo Completo: Cadastro → Cálculo → Envio

```
┌──────────────────────────────────────────────────────────────────────────┐
│                           FLUXO COMPLETO                                 │
└──────────────────────────────────────────────────────────────────────────┘

1. CADASTRO
   ├── Cadastrar empregador (CNPJ, CNAE, FAE)
   ├── Cadastrar processo trabalhista
   └── Cadastrar trabalhador (CPF)

2. LANÇAMENTO
   ├── Adicionar períodos de cálculo
   ├── Informar bases de cálculo (vrBcCpMensal, vrBcCp13)
   ├── Informar INSS retido (se houver)
   └── Informar dados de IRRF

3. CÁLCULO
   ├── Executar "Prévia de Cálculo"
   │   └── Visualizar contribuições calculadas
   ├── Confirmar valores
   └── Salvar cálculo (botão "Calcular")

4. PARCELAMENTO (opcional)
   ├── Escolher tipo: Art. 916 CPC ou Judicial
   ├── Definir número de parcelas
   ├── Calcular distribuição
   └── Salvar parcelamento

5. GERAÇÃO XML
   ├── Gerar XML S-2501
   ├── Visualizar XML gerado
   └── Salvar no repositório

6. ASSINATURA
   ├── Carregar certificado digital
   ├── Assinar XML
   └── Verificar assinatura

7. ENVIO
   ├── Enviar ao WebService eSocial
   ├── Receber protocolo
   └── Aguardar processamento

8. RETORNO (Automático via Scheduler)
   ├── Scheduler verifica a cada 15 minutos
   ├── Consulta protocolo no eSocial
   ├── Baixa XML S-5501
   └── Processa e armazena retorno

9. CONSULTA
   ├── Visualizar retorno S-5501
   ├── Verificar contribuições consolidadas
   └── Download de comprovantes
```

### 12.2 Fluxo de Parcelamento Art. 916 CPC

```
Valor Total: R$ 10.000,00

Distribuição:
├── Parcela 0 (entrada): R$ 3.000,00 (30%)
├── Parcela 1: R$ 1.166,67 (11,67%)
├── Parcela 2: R$ 1.166,67 (11,67%)
├── Parcela 3: R$ 1.166,67 (11,67%)
├── Parcela 4: R$ 1.166,67 (11,67%)
├── Parcela 5: R$ 1.166,67 (11,67%)
└── Parcela 6: R$ 1.166,65 (11,65% - ajuste arredondamento)

Total: R$ 10.000,00 ✓

Obs no XML: "Art. 916 CPC - Parcela X/7"
```

### 12.3 Fluxo de Parcelamento Judicial

```
Valor Total: R$ 10.000,00
Número de Parcelas: 12

Distribuição:
├── Parcela 1-11: R$ 833,33 cada
└── Parcela 12: R$ 833,37 (ajuste arredondamento)

Total: R$ 10.000,00 ✓

Obs no XML: "Judicial - Parcela X/12"
```

---

## 13. Configurações e Ambientes

### 13.1 Variáveis de Ambiente

| Variável | Descrição | Valor Padrão |
|----------|-----------|--------------|
| `ESOCIAL_AMBIENTE` | Ambiente eSocial | `producao_restrita` |
| `DATABASE_URL` | URL do banco de dados | `sqlite:///./esocial.db` |
| `SECRET_KEY` | Chave de criptografia | (definir em produção) |
| `JWT_SECRET_KEY` | Chave JWT | (definir em produção) |
| `SCHEDULER_INTERVAL_MINUTES` | Intervalo do scheduler | `15` |
| `SCHEDULER_ALERT_DAYS` | Dias para alerta | `3` |
| `LOG_LEVEL` | Nível de log | `INFO` |

### 13.2 Comandos de Inicialização

#### Backend
```bash
cd python-backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

#### Frontend
```bash
cd frontend
npm start
```

### 13.3 Alterando Ambiente eSocial

```bash
# Windows
set ESOCIAL_AMBIENTE=producao

# Linux/Mac
export ESOCIAL_AMBIENTE=producao

# Valores: homologacao, producao_restrita, producao
```

---

## 14. Segurança

### 14.1 Autenticação

- **JWT (JSON Web Token)** com expiração de 24 horas
- **bcrypt** para hash de senhas
- **OAuth2PasswordBearer** do FastAPI

### 14.2 Criptografia de Certificados

```python
from cryptography.fernet import Fernet

# Senha do certificado é criptografada antes de salvar
encrypted = Fernet(KEY).encrypt(password.encode())

# Descriptografada apenas quando necessário
decrypted = Fernet(KEY).decrypt(encrypted)
```

### 14.3 Controle de Acesso (RBAC)

| Role | Permissões |
|------|------------|
| `admin` | Acesso total, gestão de usuários |
| `operador` | CRUD de dados, envio ao eSocial |
| `consulta` | Apenas visualização |
| `user` | Acesso básico |

### 14.4 Logs de Auditoria

Todas as ações importantes são registradas em `user_logs`:
- Login/logout
- Alterações de dados
- Envios ao eSocial
- Upload de certificados

---

## 15. Tabelas de Suporte

### 15.1 Códigos de Receita (tabCRPrev)

| Código | Descrição |
|--------|-----------|
| 108201 | CP Segurado - Competência Corrente |
| 108251 | CP Segurado - 13º Salário |
| 115201 | Terceiros - Competência Corrente |
| 058806 | IRRF - Rendimentos Tributáveis |
| 188951 | CP Empregador - Competência Corrente |

### 15.2 Tipos de Dependentes (tipo_depen)

| Código | Descrição |
|--------|-----------|
| 01 | Cônjuge |
| 02 | Companheiro(a) |
| 03 | Filho(a) ou enteado(a) |
| 04 | Filho(a) ou enteado(a) universitário |
| 05 | Irmão(ã), neto(a) ou bisneto(a) |
| ... | ... |

### 15.3 FAE - Fator Acidentário (fae)

| ID | Alíquota | Descrição |
|----|----------|-----------|
| 01 | 0.0000 | Sem FAE adicional |
| 02 | 0.0100 | FAE 1% |
| 03 | 0.0200 | FAE 2% |
| 04 | 0.0300 | FAE 3% |

---

## 16. Troubleshooting

### 16.1 Problemas Comuns

#### Backend não inicia
```bash
# Verificar se porta 8001 está em uso
netstat -an | findstr 8001

# Verificar dependências
pip install -r requirements.txt

# Verificar banco de dados
python -c "from database import engine; print(engine.url)"
```

#### Scheduler não executa
```bash
# Verificar logs
cat s5501_scheduler.log

# Verificar status via API
curl http://localhost:8001/api/esocial/s5501/scheduler/status
```

#### Erro de certificado
```bash
# Verificar certificado ativo
curl http://localhost:8001/api/certificado/ativo

# Verificar validade
# O certificado pode estar vencido
```

#### Tabelas de suporte vazias
```bash
# Executar scripts de importação
cd python-backend/imports
python import_cnae.py
python import_fpas.py
python import_fae.py
```

### 16.2 Logs Importantes

| Arquivo | Conteúdo |
|---------|----------|
| `s5501_scheduler.log` | Execuções do scheduler |
| `s5501_scheduler_resumo.json` | Resumo das verificações |
| `debug_esocial_response_*.xml` | Respostas do eSocial |

### 16.3 Comandos Úteis

```bash
# Verificar banco de dados
sqlite3 python-backend/s2501.db ".tables"

# Contar registros
sqlite3 python-backend/s2501.db "SELECT COUNT(*) FROM repos_web_service"

# Verificar logs de usuário
sqlite3 python-backend/s2501.db "SELECT * FROM user_logs ORDER BY id DESC LIMIT 10"
```

---

## 📝 Histórico de Versões

| Versão | Data | Alterações |
|--------|------|------------|
| 2.1 | Jan/2026 | Correção visualização parcelamento IRRF, limpeza ide_eventos órfãos |
| 2.0 | Jun/2025 | Parcelamento IRRF, reorganização de pastas |
| 1.5 | Mai/2025 | Scheduler S-5501 automático |
| 1.0 | Abr/2025 | Versão inicial com S-2501, S-2555, S-3500 |

### Detalhes v2.1 (Jan/2026):
- **Frontend**: Carregamento automático de parcelamento IRRF ao consultar registro
- **Backend**: Limpeza automática de registros órfãos em `ide_eventos` e `ide_procs` durante exclusão
- **Banco**: Limpeza de 2 registros órfãos existentes em `ide_eventos`

---

## 📞 Contato

Para dúvidas ou sugestões sobre esta documentação, consulte os arquivos README na pasta `docs/readme/`.

---

*Documentação atualizada em Janeiro de 2026*
