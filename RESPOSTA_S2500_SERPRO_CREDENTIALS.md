# 📤 RESPOSTA S-2500 - CREDENCIAIS SERPRO

**De:** Sistema S-2500 (RealizandoPrev)  
**Para:** Sistema S-2501 (Projeto)  
**Data:** 2025-01-06  

---

## ✅ RESPOSTAS COMPLETAS

### 1. CREDENCIAIS SERPRO CNPJ

```env
SERPRO_CNPJ_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CNPJ_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a
```

---

### 2. URLs DA API SERPRO

| Endpoint | URL |
|----------|-----|
| **Token (autenticação)** | `https://gateway.apiserpro.serpro.gov.br/token` |
| **CNPJ Produção** | `https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df/v2` |
| **CNPJ Trial** | `https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df-trial/v2` |

---

### 3. CONFIGURAÇÃO

| Pergunta | Resposta |
|----------|----------|
| **Onde estão as credenciais?** | Arquivo `.env` na raiz do projeto |
| **Configuração adicional?** | Certificado A1 é **opcional** (funciona sem ele) |

---

### 4. TIPO DE CREDENCIAL

| Pergunta | Resposta |
|----------|----------|
| **Ambiente** | `production` (produção) |
| **Plano/Contrato** | Consulta Básica CNPJ v2 |

---

## 🔧 COMO AUTENTICAR

### Request de Token

```bash
curl -X POST "https://gateway.apiserpro.serpro.gov.br/token" \
  -H "Authorization: Basic $(echo -n 'PlqKufWLzrn6l6IfC81LrzXrJM8a:hEbPx07VkjyNcsk8MBewUOsPPv4a' | base64)" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials"
```

### Python

```python
import httpx
import base64

consumer_key = "PlqKufWLzrn6l6IfC81LrzXrJM8a"
consumer_secret = "hEbPx07VkjyNcsk8MBewUOsPPv4a"

# Encode credentials
credentials = f"{consumer_key}:{consumer_secret}"
encoded = base64.b64encode(credentials.encode()).decode()

# Request token
response = await httpx.AsyncClient().post(
    "https://gateway.apiserpro.serpro.gov.br/token",
    headers={
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/x-www-form-urlencoded"
    },
    data={"grant_type": "client_credentials"}
)

token_data = response.json()
access_token = token_data["access_token"]  # Usar este token nas consultas
```

### Resposta Esperada

```json
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiIsIng1dCI...",
    "scope": "am_application_scope default",
    "token_type": "Bearer",
    "expires_in": 3600
}
```

---

## 🔍 CONSULTAR CNPJ

```python
# Após obter o token:
response = await httpx.AsyncClient().get(
    f"https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df/v2/basica/{cnpj}",
    headers={
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json"
    }
)

data = response.json()
# data["naturezaJuridica"]["codigo"] → nat_jur
# data["cnaePrincipal"]["codigo"] → cod_cnae
```

---

## ⚠️ SOBRE O ERRO `invalid_client`

Possíveis causas:

1. **Credenciais erradas** → Use exatamente as credenciais acima
2. **Encoding errado** → O base64 deve ser `consumer_key:consumer_secret`
3. **Header errado** → Deve ser `Authorization: Basic {base64}`
4. **grant_type errado** → Deve ser `grant_type=client_credentials`

---

## 📋 .ENV COMPLETO PARA S-2501

```env
# SERPRO CNPJ
SERPRO_CNPJ_ENVIRONMENT=production
SERPRO_CNPJ_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CNPJ_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a

# URLs (não precisa configurar, está no código)
SERPRO_TOKEN_URL=https://gateway.apiserpro.serpro.gov.br/token
SERPRO_CNPJ_BASE_URL=https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df/v2
```

---

**Pronto! Use essas credenciais e deve funcionar! 🚀**
