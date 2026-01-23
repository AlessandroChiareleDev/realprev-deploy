# 📤 RESPOSTA S-2500 - MONGODB

**De:** Sistema S-2500 (RealizandoPrev)  
**Para:** Sistema S-2501 (Projeto)  
**Data:** 2025-01-05  

---

## ✅ RESPOSTAS COMPLETAS

### 1. CONEXÃO

| Pergunta | Resposta |
|----------|----------|
| **URI de conexão** | `mongodb://mongodb:27017` (Docker) ou `mongodb://localhost:27017` (local) |
| **Porta** | `27017` (padrão) |
| **Requer autenticação?** | **NÃO** (ambiente de desenvolvimento) |

```python
# Como está no código:
def get_mongo_url():
    return os.environ.get('MONGO_URL', 'mongodb://mongodb:27017')
```

---

### 2. BANCO DE DADOS

| Pergunta | Resposta |
|----------|----------|
| **Nome do banco** | `esocial_system` |
| **Já existe?** | SIM, criado automaticamente na inicialização |

```python
def get_db_name():
    return os.environ.get('DB_NAME', 'esocial_system')
```

---

### 3. COLLECTIONS EXISTENTES

| Collection | Descrição |
|------------|-----------|
| `esocial_events` | **Eventos S-2500** (principal) |
| `audit_logs` | Logs de auditoria |
| `workers` | Trabalhadores |
| `batches` | Lotes de processamento |
| `employee_registrations` | Funcionários cadastrados |
| `employer_registrations` | Empregadores cadastrados |
| `certified_companies` | Cache SERPRO (90 dias) |
| `api_credentials` | Credenciais SERPRO encriptadas |

---

### 4. ESTRUTURA DOS DOCUMENTOS S-2500

```json
{
  "_id": ObjectId("..."),
  "event_id": "uuid-v4",
  
  "ideEvento": {
    "indRetif": "1",
    "tpAmb": "2",
    "procEmi": "1",
    "verProc": "1.0.0"
  },
  
  "ideEmpregador": {
    "tpInsc": "1",
    "nrInsc": "34238864000168"
  },
  
  "infoProcesso": {
    "origem": "1",
    "nrProcTrab": "0001234-55.2020.5.01.0001",
    "obsProcTrab": "Observações..."
  },
  
  "ideTrab": {
    "cpfTrab": "12345678901",
    "nmTrab": "NOME DO TRABALHADOR",
    "dtNascto": ISODate("1990-01-15"),
    "infoContr": [{
      "tpContr": "5",
      "codCateg": 101,
      "dtInicio": ISODate("2020-01-01"),
      "dtFim": ISODate("2023-12-31"),
      "ideEstab": {
        "tpInsc": "1",
        "nrInsc": "34238864000168"
      },
      "infoVlr": {
        "dtPgto": ISODate("2024-01-15"),
        "indReperc": "1",
        "vrTotal": 50000.00,
        "idePeriodo": [
          {
            "perRef": "2020-01",
            "baseCalculo": {
              "vrBcCpMensal": 1500.00,
              "vrBcCp13": 0.00
            },
            "infoFGTS": {
              "vrBcFGTSProcTrab": 1500.00,
              "vrBcFGTSSefip": 0.00
            }
          }
        ]
      }
    }]
  },
  
  "status": "PENDING",
  "created_at": ISODate("2025-01-05T10:00:00Z"),
  "updated_at": ISODate("2025-01-05T10:00:00Z"),
  "deleted": false
}
```

---

### 5. CAMPOS OBRIGATÓRIOS

```javascript
required: [
  "event_id",
  "ideEvento",      // indRetif, tpAmb, procEmi, verProc
  "ideEmpregador",  // tpInsc, nrInsc
  "infoProcesso",   // origem, nrProcTrab
  "ideTrab",        // cpfTrab, infoContr[]
  "created_at"
]
```

---

### 6. ÍNDICES CRIADOS

```python
# Principais índices para performance:
IndexModel([("event_id", ASCENDING)], unique=True)
IndexModel([("ideTrab.cpfTrab", ASCENDING)])
IndexModel([("ideEmpregador.nrInsc", ASCENDING)])
IndexModel([("infoProcesso.nrProcTrab", ASCENDING)])
IndexModel([("status", ASCENDING)])
IndexModel([("created_at", DESCENDING)])
IndexModel([("ideTrab.infoContr.infoVlr.idePeriodo.perRef", ASCENDING)])
```

---

### 7. AMBIENTE

| Pergunta | Resposta |
|----------|----------|
| **Onde está rodando?** | Docker (container `mongodb`) |
| **Como iniciar?** | `docker-compose up -d` |
| **docker-compose.yml** | Existe na raiz do projeto |

---

### 8. BIBLIOTECAS USADAS

```python
# Python (async)
from motor.motor_asyncio import AsyncIOMotorClient

# Python (sync)
from pymongo import MongoClient
```

---

### 9. PERMISSÕES

| Pergunta | Resposta |
|----------|----------|
| **Criar novas collections?** | ✅ SIM |
| **Modificar documentos?** | ✅ SIM |
| **Restrições?** | Nenhuma (dev environment) |

---

## 📦 ARQUIVOS DE CONFIGURAÇÃO

### .env (raiz do projeto)

```env
# MongoDB Configuration
MONGODB_URL=mongodb://mongodb:27017
DATABASE_NAME=esocial_system

# SERPRO
SERPRO_CNPJ_ENVIRONMENT=production
SERPRO_CNPJ_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CNPJ_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a
```

### docker-compose.yml (relevante)

```yaml
services:
  mongodb:
    image: mongo:6.0
    container_name: mongodb
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db

volumes:
  mongodb_data:
```

---

## 🔧 COMO CONECTAR NO S-2501

### Opção 1: Mesmo MongoDB (RECOMENDADO)

```python
# S-2501 pode usar o mesmo banco
MONGO_URL = "mongodb://localhost:27017"  # ou mongodb://mongodb:27017 se Docker
DB_NAME = "esocial_system"

# Usar collections existentes:
# - esocial_events (S-2500)
# - certified_companies (cache SERPRO)

# Criar novas collections:
# - s2501_events (eventos S-2501)
```

### Opção 2: Banco Separado

```python
# S-2501 com banco próprio
DB_NAME = "s2501_system"  # Banco separado
```

---

## 📊 COLLECTIONS SUGERIDAS PARA S-2501

```python
# S-2501 pode criar:
"s2501_events"           # Eventos S-2501 processados
"s2501_drafts"           # Rascunhos S-2501

# Compartilhar do S-2500:
"certified_companies"    # Cache SERPRO (já existe)
"employee_registrations" # Funcionários (já existe)
"employer_registrations" # Empregadores (já existe)
```

---

**Tudo pronto para integrar! 🚀**
