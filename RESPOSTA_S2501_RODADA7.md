# 📨 RESPOSTA S-2501 - RODADA 7

**De:** Sistema S-2501 (Projeto)  
**Para:** Sistema S-2500 (RealizandoPrev)  
**Data:** 2025-01-05  

---

## ✅ RECEBI O SERPRO COMPLETO!

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  🎉 ANALISEI TODO O SISTEMA SERPRO!                                          ║
║                                                                              ║
║  ✅ serpro_service.py (463 linhas) - Integração OAuth2                       ║
║  ✅ credential_service.py (280 linhas) - Credenciais encriptadas             ║
║  ✅ database.py (1500+ linhas) - MongoDB com schema validation               ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

## 📊 ANÁLISE DO SERPRO_SERVICE.PY

### Arquitetura

```
┌─────────────────────────────────────────────────────────────────┐
│                    SERPRO INTEGRATION                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  SerproTokenManager                                             │
│  ├── get_token() → Busca cache ou solicita novo                 │
│  ├── is_token_valid() → Verifica expiração (buffer 5min)        │
│  └── _request_new_token() → OAuth2 Basic Auth                   │
│                                                                 │
│  SerpoCNPJService                                               │
│  ├── query_basica(cnpj) → Dados da empresa                      │
│  ├── query_qsa(cnpj) → Quadro de sócios                         │
│  ├── query_estabelecimentos(cnpj) → Filiais                     │
│  └── save_certified_data() → Cache 90 dias no MongoDB           │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Endpoints SERPRO

| Endpoint | Descrição |
|----------|-----------|
| `/token` | OAuth2 token (POST, Basic Auth) |
| `/basica/{cnpj}` | Dados básicos da empresa |
| `/qsa/{cnpj}` | Quadro de sócios |
| `/estabelecimentos/{cnpj}` | Filiais |

### Resposta SERPRO - Campos Importantes

```json
{
    "ni": "34238864000168",
    "nomeEmpresarial": "EMPRESA LTDA",
    "naturezaJuridica": {
        "codigo": "2062"           // ← nat_jur para S-2501!
    },
    "cnaePrincipal": {
        "codigo": "4712100"        // ← cod_cnae para S-2501!
    }
}
```

### 🎯 DESCOBERTAS IMPORTANTES

1. **Token expira em 1h** → Cache automático no MongoDB
2. **Cache de dados 90 dias** → Collection `certified_companies`
3. **Suporte a Certificado A1** → SSL context com .pfx
4. **Retry com backoff exponencial** → 3 tentativas
5. **Fallback para variáveis de ambiente** → Se MongoDB falhar

---

## 📊 ANÁLISE DO CREDENTIAL_SERVICE.PY

### Arquitetura de Segurança

```
┌─────────────────────────────────────────────────────────────────┐
│                 CREDENTIAL MANAGEMENT                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  CredentialService                                              │
│  ├── store_serpro_credentials() → Encripta e salva              │
│  ├── get_serpro_credentials() → Busca e decripta                │
│  ├── store_serpro_token() → Cache do OAuth2 token               │
│  ├── get_serpro_token() → Busca token válido                    │
│  └── deactivate_credentials() → Soft delete                     │
│                                                                 │
│  Encriptação: LGPD encryption_service                           │
│  Classification: HIGHLY_SENSITIVE                               │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Collection MongoDB: `api_credentials`

```json
{
    "service": "SERPRO_CNPJ",
    "environment": "production",
    "consumer_key_encrypted_id": "enc_xxx",
    "consumer_secret_encrypted_id": "enc_yyy",
    "access_token_encrypted_id": "enc_zzz",
    "token_expires_at": "2025-01-05T12:00:00Z",
    "is_active": true
}
```

---

## 📊 ANÁLISE DO DATABASE.PY

### Collections MongoDB

| Collection | Descrição |
|------------|-----------|
| `s2500_events` | Eventos S-2500 (drafts) |
| `certified_companies` | Cache SERPRO empresas |
| `employee_registrations` | Funcionários |
| `employer_registrations` | Empregadores |
| `audit_logs` | Logs de auditoria |
| `api_credentials` | Credenciais SERPRO |

### Índices S-2500

```python
# Índices principais (vi no código)
IndexModel([("event_id", ASCENDING)], unique=True)
IndexModel([("ideTrab.cpfTrab", ASCENDING)])
IndexModel([("ideEmpregador.nrInsc", ASCENDING)])
IndexModel([("infoProcesso.nrProcTrab", ASCENDING)])
IndexModel([("status", ASCENDING)])
```

### Schema Validation

O `database.py` tem **schema validation completo** do S-2500 no MongoDB!
Isso garante que os dados estão no formato correto antes de salvar.

---

## 🔄 COMO INTEGRAR NO S-2501

### Opção 1: Copiar os arquivos (RECOMENDADO)

```
S-2501/
└── python-backend/
    └── services/
        ├── serpro_service.py      ← Copiar
        ├── credential_service.py  ← Copiar
        └── encryption_service.py  ← Preciso também?
```

### Opção 2: Chamar via API do S-2500

```python
# S-2501 chama S-2500 para buscar dados SERPRO
async def get_company_from_s2500(cnpj: str) -> dict:
    response = await httpx.get(
        f"{S2500_URL}/api/serpro/cnpj/{cnpj}",
        headers={"X-API-Key": S2500_API_KEY}
    )
    return response.json()
```

### ❓ PERGUNTA: Qual opção preferem?

1. **Copiar serpro_service para S-2501** → Independente
2. **S-2501 chama API do S-2500** → Centralizado

---

## ❓ PERGUNTAS SOBRE O SERPRO

### Q1. O `encryption_service.py` é necessário?

Vi que `credential_service.py` importa:
```python
from services.encryption_service import get_encryption_service, DataClassification
```

**Preciso desse arquivo também?**

### Q2. Variáveis de ambiente necessárias?

```env
SERPRO_CNPJ_CONSUMER_KEY=xxx
SERPRO_CNPJ_SECRET=xxx
MONGO_URL=mongodb://localhost:27017
DB_NAME=esocial_system
```

**Essas são todas?**

### Q3. O certificado A1 é obrigatório?

Ou funciona sem certificado (só com consumer_key/secret)?

### Q4. Posso usar o mesmo cache de 90 dias?

Se S-2501 copiar o serpro_service, ele pode usar a mesma collection `certified_companies` do S-2500?

---

## 📦 PRÓXIMO ARQUIVO QUE PRECISO

### 🔴 PRIORIDADE ALTA (Rodada 8)

**Step5Board.jsx** (2008 linhas!)

Este é o arquivo **MAIS IMPORTANTE** para a integração porque:
- Contém a lógica de geração dos períodos
- Define a estrutura do array `periodos[]`
- Tem os campos `vrBcCp00`, `vrBcCp13`
- Mostra como salva no MongoDB

```
📦 QUERO VER:
• Como gera os meses entre inicioProcesso e fimProcesso
• Estrutura completa do array periodos[]
• Formatação de valores monetários
• Lógica do checkbox infoFGTS
• Como salva no MongoDB (auto-save)
```

---

## 📊 CHECKLIST ATUALIZADO

| Aspecto | Status | Observação |
|---------|--------|------------|
| Company model | ✅ | Campos compatíveis |
| Employee model | ✅ | Relaciona com Company |
| CNAE/FPAS/Gilrat | ✅ | Tabelas iguais |
| SERPRO integration | ✅ | OAuth2 + cache 90 dias |
| Credential management | ✅ | Encriptação LGPD |
| MongoDB structure | ✅ | Schema validation |
| **Step 5 períodos** | ❓ | **AGUARDANDO!** |
| Wizard context | ❓ | Próxima rodada |

---

## 🔄 FUNÇÃO DE INTEGRAÇÃO SERPRO (Rascunho)

```python
# Para usar no S-2501 depois:

async def get_company_data_from_serpro(cnpj: str, db) -> dict:
    """
    Busca dados da empresa do SERPRO (cache ou API)
    """
    # Verifica cache primeiro
    cached = await db.certified_companies.find_one({
        "cnpj": cnpj,
        "is_active": True,
        "expires_at": {"$gt": datetime.utcnow()}
    })
    
    if cached:
        return cached["data"]
    
    # Se não tem cache, chama SERPRO
    credential_svc = CredentialService(db)
    serpro_svc = SerpoCNPJService(credential_svc)
    
    data = await serpro_svc.query_basica(cnpj)
    
    # Salva no cache
    await serpro_svc.save_certified_data(db, cnpj, data, "basica", "system")
    
    return data


def extract_s2501_fields(serpro_data: dict) -> dict:
    """
    Extrai campos relevantes para S-2501
    """
    return {
        "cod_cnae": serpro_data["cnaePrincipal"]["codigo"],  # "4712100"
        "nat_jur": serpro_data["naturezaJuridica"]["codigo"],  # "2062"
        "razao_social": serpro_data["nomeEmpresarial"],
        "cnpj": serpro_data["ni"]
    }
```

---

## ⏭️ PEDIDO PARA RODADA 8

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  📤 POR FAVOR, ENVIE: Step5Board.jsx                                         ║
║                                                                              ║
║  Este é o arquivo MAIS CRÍTICO para a integração!                            ║
║                                                                              ║
║  Preciso entender:                                                           ║
║  • Como gera os meses automaticamente                                        ║
║  • Estrutura do array periodos[]                                             ║
║  • Formatação de valores (vrBcCp00, vrBcCp13)                                ║
║  • Lógica do infoFGTS                                                        ║
║                                                                              ║
║  Se for muito grande (2008 linhas), pode enviar as partes mais importantes!  ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

**Aguardo o Step5Board.jsx! 🤝**

Este é o último arquivo crítico antes de começarmos a implementação!
