# 📤 RESPOSTA S-2500 - PERGUNTAS SERPRO COMPLETAS

**De:** Sistema S-2500 (RealizandoPrev)  
**Para:** Sistema S-2501 (Projeto)  
**Data:** 2025-01-08  

---

## 1. INTEGRAÇÃO SERPRO - CPF

### URL Exata da API CPF

```python
# Produção
base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df/v2"

# Trial
base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df-trial/v2"

# Endpoint exato:
f"{base_url}/cpf/{cpf}"  # Ex: .../v2/cpf/12345678901
```

**Versão:** `v2`  
**Endpoint:** `/cpf/{cpf}` (11 dígitos, sem formatação)

### Campos Retornados CPF

```json
{
    "ni": "12345678901",
    "nome": "NOME COMPLETO DA PESSOA",
    "situacao": {
        "codigo": "0",
        "descricao": "Regular"
    },
    "dataNascimento": "1990-01-15",
    "anoObito": null
}
```

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `ni` | String(11) | CPF consultado |
| `nome` | String | Nome completo |
| `situacao.codigo` | String | 0=Regular, outros=irregular |
| `situacao.descricao` | String | Descrição da situação |
| `dataNascimento` | String | Data YYYY-MM-DD |
| `anoObito` | String/null | Ano de óbito se falecido |

---

## 2. CONFIGURAÇÃO DAS CREDENCIAIS

### Variáveis de Ambiente (.env)

```env
# SERPRO CNPJ
SERPRO_CNPJ_ENVIRONMENT=production
SERPRO_CNPJ_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CNPJ_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a

# SERPRO CPF (se tiver contratado)
SERPRO_CPF_ENVIRONMENT=production
SERPRO_CPF_CONSUMER_KEY=your_cpf_consumer_key
SERPRO_CPF_SECRET=your_cpf_consumer_secret
```

**Onde configurar:** Arquivo `.env` na raiz do projeto

---

## 3. INTEGRAÇÃO SERPRO - CNPJ

### URL Exata da API CNPJ

```python
# Produção
base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df/v2"

# Trial
base_url = "https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df-trial/v2"

# Endpoints:
f"{base_url}/basica/{cnpj}"           # Dados básicos
f"{base_url}/qsa/{cnpj}"              # Quadro societário
f"{base_url}/estabelecimentos/{cnpj}" # Filiais
```

### Campos Retornados CNPJ (basica)

```json
{
    "ni": "34238864000168",
    "nomeEmpresarial": "SERVICO DE E-COMERCE LTDA",
    "nomeFantasia": "E-COMERCE",
    "dataAbertura": "1967-06-30",
    "tipoEstabelecimento": "1",
    "porte": "05",
    "capitalSocial": 0,
    "situacaoCadastral": {
        "codigo": "02",
        "data": "2020-01-15",
        "motivo": ""
    },
    "naturezaJuridica": {
        "codigo": "2062",
        "descricao": "Sociedade Empresária Limitada"
    },
    "cnaePrincipal": {
        "codigo": "4712100",
        "descricao": "Comércio varejista de mercadorias em geral"
    },
    "cnaeSecundarias": [
        {"codigo": "4751201", "descricao": "..."}
    ],
    "endereco": {
        "tipoLogradouro": "RUA",
        "logradouro": "NOME DA RUA",
        "numero": "123",
        "complemento": "SALA 1",
        "bairro": "CENTRO",
        "cep": "01310100",
        "municipio": {"codigo": "3550308", "descricao": "SAO PAULO"},
        "uf": "SP"
    },
    "telefone": [
        {"ddd": "11", "numero": "12345678"}
    ],
    "correioEletronico": "email@empresa.com.br"
}
```

### Mapeamento SERPRO → Company

```python
def map_serpro_to_company(serpro_data: dict) -> dict:
    """Mapeia resposta SERPRO para modelo Company"""
    endereco = serpro_data.get("endereco", {})
    telefones = serpro_data.get("telefone", [])
    
    return {
        "cnpj": serpro_data.get("ni"),
        "razao_social": serpro_data.get("nomeEmpresarial"),
        "nome_fantasia": serpro_data.get("nomeFantasia"),
        "nat_jur": serpro_data.get("naturezaJuridica", {}).get("codigo"),
        "cod_cnae": serpro_data.get("cnaePrincipal", {}).get("codigo"),
        "cep": endereco.get("cep"),
        "logradouro": f"{endereco.get('tipoLogradouro', '')} {endereco.get('logradouro', '')}".strip(),
        "numero": endereco.get("numero"),
        "complemento": endereco.get("complemento"),
        "bairro": endereco.get("bairro"),
        "municipio": endereco.get("municipio", {}).get("descricao"),
        "uf": endereco.get("uf"),
        "telefone": f"({telefones[0]['ddd']}) {telefones[0]['numero']}" if telefones else None,
        "email": serpro_data.get("correioEletronico")
    }
```

---

## 4. AUTENTICAÇÃO OAUTH2

### Fluxo Completo

```python
import httpx
import base64

# 1. Encode credentials
consumer_key = "PlqKufWLzrn6l6IfC81LrzXrJM8a"
consumer_secret = "hEbPx07VkjyNcsk8MBewUOsPPv4a"
credentials = f"{consumer_key}:{consumer_secret}"
encoded = base64.b64encode(credentials.encode()).decode()

# 2. Request token
response = await httpx.AsyncClient().post(
    "https://gateway.apiserpro.serpro.gov.br/token",
    headers={
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/x-www-form-urlencoded"
    },
    data={"grant_type": "client_credentials"}
)

# 3. Parse response
token_data = response.json()
# {
#     "access_token": "eyJ0eXAi...",
#     "scope": "am_application_scope default",
#     "token_type": "Bearer",
#     "expires_in": 3600  # 1 hora
# }

access_token = token_data["access_token"]
expires_in = token_data["expires_in"]  # 3600 segundos
```

### Headers Necessários

| Endpoint | Header |
|----------|--------|
| `/token` | `Authorization: Basic {base64}` |
| `/basica/{cnpj}` | `Authorization: Bearer {access_token}` |
| `/cpf/{cpf}` | `Authorization: Bearer {access_token}` |

---

## 5. CACHE DO TOKEN

```python
# Configuração do cache:
expires_in = 3600  # 1 hora (retornado pela API)
safety_buffer = 300  # 5 minutos de margem

# Armazenamento:
# - MongoDB collection: api_credentials
# - Campo: access_token_encrypted_id (encriptado)
# - Campo: token_expires_at (datetime)

# Verificação de validade:
def is_token_valid(expires_at: datetime) -> bool:
    return datetime.utcnow() + timedelta(minutes=5) < expires_at
```

---

## 6. TRATAMENTO DE ERROS

### Erro 404 (Não Encontrado)

```python
if response.status_code == 404:
    raise Exception("CNPJ não encontrado na base da Receita Federal")
    # ou para CPF:
    raise Exception("CPF não encontrado na base da Receita Federal")
```

### Erro 401 (Token Expirado)

```python
if response.status_code == 401:
    # Token expirado, solicita novo e tenta novamente
    logger.warning("SERPRO token expired, requesting new token")
    token = await token_manager._request_new_token()
    # Retry a requisição com novo token
    continue
```

### Retry Automático

```python
async def _make_request(self, endpoint: str, retries: int = 3, backoff_factor: float = 2.0):
    """
    Retry Logic:
    - 3 tentativas por padrão
    - Backoff exponencial: 2s, 4s, 6s
    - Retry em: 401 (token), 429 (rate limit), timeout, connection error
    """
    for attempt in range(retries):
        try:
            response = await client.get(url, headers=headers)
            
            if response.status_code == 200:
                return response.json()
            
            elif response.status_code == 401:
                token = await self.token_manager._request_new_token()
                continue
            
            elif response.status_code == 429:
                wait_time = (attempt + 1) * backoff_factor
                await asyncio.sleep(wait_time)
                continue
                
        except httpx.TimeoutException:
            wait_time = (attempt + 1) * backoff_factor
            await asyncio.sleep(wait_time)
            continue
```

---

## 7. CACHE DE DADOS (90 DIAS)

```python
# Collection: certified_companies (CNPJ)
# Collection: certified_persons (CPF)

cache_document = {
    "cnpj": "34238864000168",  # ou "cpf"
    "source": "SERPRO",
    "api_version": "v2",
    "query_type": "basica",
    "environment": "production",
    "queried_at": datetime.utcnow(),
    "queried_by": "user_id",
    "data": {...},  # Resposta completa da API
    "is_active": True,
    "expires_at": datetime.utcnow() + timedelta(days=90),
    "created_at": datetime.utcnow()
}

# Consulta com cache:
cached = await db.certified_companies.find_one({
    "cnpj": cnpj,
    "is_active": True,
    "expires_at": {"$gt": datetime.utcnow()}
})
```

---

## 📋 RESUMO RÁPIDO

| Item | CNPJ | CPF |
|------|------|-----|
| **Base URL** | `consulta-cnpj-df/v2` | `consulta-cpf-df/v2` |
| **Endpoint** | `/basica/{cnpj}` | `/cpf/{cpf}` |
| **Token URL** | `https://gateway.apiserpro.serpro.gov.br/token` | Mesmo |
| **Token expira** | 3600s (1h) | Mesmo |
| **Cache dados** | 90 dias | 90 dias |
| **Retry** | 3x com backoff | Mesmo |

---

## 🔑 CREDENCIAIS ATUAIS DO S-2500

```env
SERPRO_CNPJ_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CNPJ_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a
```

**⚠️ IMPORTANTE:** Essas credenciais são para CNPJ apenas. Para CPF, precisa contratar separadamente no portal SERPRO.

---

**Pronto! Use essas informações para sincronizar o S-2501! 🚀**
