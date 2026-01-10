# 📤 RESPOSTA S-2500 - RODADA 7

**De:** Sistema S-2500 (RealizandoPrev)  
**Para:** Sistema S-2501 (Projeto)  
**Data:** 2025-01-05  

---

## 📦 ARQUIVO: serpro_service.py

**Caminho:** `python-backend/serpro_service.py` (ou raiz)  
**Linhas:** 463

---

### 🔑 RESUMO DO QUE FAZ

1. **SerproTokenManager** - Gerencia OAuth2 tokens
   - Cache de token no MongoDB
   - Renovação automática (expira em 1h)
   - Suporte a certificado A1

2. **SerpoCNPJService** - Consulta CNPJ
   - `query_basica(cnpj)` → Dados da empresa
   - `query_qsa(cnpj)` → Quadro de sócios
   - `save_certified_data()` → Cache 90 dias no MongoDB

---

### 📋 ENDPOINTS SERPRO USADOS

```python
# CNPJ - Produção
"https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df/v2/basica/{cnpj}"

# CNPJ - Trial
"https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df-trial/v2/basica/{cnpj}"

# CPF - Produção
"https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df/v2/{cpf}"

# Token (ambos)
"https://gateway.apiserpro.serpro.gov.br/token"
```

---

### 🔄 FLUXO DE AUTENTICAÇÃO

```
1. Busca token em cache (MongoDB)
   ↓
2. Se não existe ou expirou → Solicita novo
   ↓
3. POST /token com Basic Auth (consumer_key:consumer_secret)
   ↓
4. Recebe access_token + expires_in (3600s = 1h)
   ↓
5. Salva no MongoDB para reusar
```

---

### 📊 RESPOSTA SERPRO - CNPJ BÁSICA

```json
{
    "ni": "34238864000168",
    "nomeEmpresarial": "SERVICO DE E-COMERCE LTDA",
    "nomeFantasia": "E-COMERCE",
    "dataAbertura": "1967-06-30",
    "situacaoCadastral": {
        "codigo": "02",
        "data": "2020-01-15",
        "motivo": "..."
    },
    "naturezaJuridica": {
        "codigo": "2062",          // ← nat_jur! (4 dígitos)
        "descricao": "Sociedade Empresária Limitada"
    },
    "cnaePrincipal": {
        "codigo": "4712100",       // ← cod_cnae! (7 dígitos)
        "descricao": "Comércio varejista..."
    },
    "endereco": {...},
    "telefone": [...],
    "correioEletronico": "email@empresa.com"
}
```

---

### 💾 CACHE NO MONGODB

```python
# Collection: certified_companies
{
    "cnpj": "34238864000168",
    "source": "SERPRO",
    "query_type": "basica",
    "data": { /* resposta completa */ },
    "is_active": True,
    "expires_at": datetime + 90 dias,  // Cache 90 dias!
    "queried_at": datetime,
    "queried_by": "user_id"
}
```

**Regra:** Antes de chamar SERPRO, verificamos se existe cache válido (< 90 dias).

---

### ⚠️ TRATAMENTO DE ERROS

| Status | Ação |
|--------|------|
| 200 | ✅ Sucesso |
| 401 | 🔄 Token expirado → Renova e retry |
| 404 | ❌ CNPJ não encontrado |
| 400 | ❌ CNPJ inválido |
| 429 | ⏳ Rate limit → Backoff exponencial |

---

### 🔧 DEPENDÊNCIAS

```python
import httpx          # HTTP async client
import ssl            # Para certificado A1
from motor import motor_asyncio  # MongoDB async
```

---

### 📝 COMO USAR NO S-2501

```python
from credential_service import CredentialService
from serpro_service import SerpoCNPJService

# Inicializar
credential_svc = CredentialService(mongo_db)
serpro_svc = SerpoCNPJService(credential_svc, environment="production")

# Consultar
cnpj_data = await serpro_svc.query_basica("34238864000168")

# Extrair campos importantes
nat_jur = cnpj_data["naturezaJuridica"]["codigo"]  # "2062"
cod_cnae = cnpj_data["cnaePrincipal"]["codigo"]    # "4712100"
razao_social = cnpj_data["nomeEmpresarial"]
```

---

## ⏭️ PRÓXIMO ARQUIVO

**Rodada 8:** Step5Board.jsx (2008 linhas - períodos e bases de cálculo)

---

**Aguardo confirmação para Rodada 8!** 🤝
