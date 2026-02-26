# Plano de Integração - API Pública Datajud (CNJ) → S-2500 Step 3

## 📋 Resumo Executivo

Integrar a **API Pública do Datajud (CNJ)** ao Step 3 do Wizard S-2500 para **auto-preencher** os campos do processo judicial (ufVara, codMunic, idVara) a partir do número do processo trabalhista (nrProcTrab).

**Por que Datajud e NÃO JusBrasil?**
- JusBrasil API (Digesto) = **PAGO** (~R$58,90/mês mínimo, enterprise sob consulta)
- Datajud CNJ = **100% GRATUITO**, API pública, sem cadastro

---

## 🔑 Dados da API

| Item | Valor |
|------|-------|
| **Base URL** | `https://api-publica.datajud.cnj.jus.br` |
| **Endpoint** | `/api_publica_trt{N}/_search` (N = região TRT) |
| **Método** | POST |
| **Auth Header** | `Authorization: APIKey cDZHYzlZa0JadVREZDJCendQbXY6SkJlTzNjLV9TRENyQk1RdnFKZGRQdw==` |
| **Content-Type** | `application/json` |
| **Documentação** | https://datajud-wiki.cnj.jus.br/api-publica/ |
| **Custo** | GRATUITO |
| **Cadastro** | NÃO necessário |
| **Rate Limit** | Não documentado (API pública) |

---

## 📐 Formato do Número CNJ

O número do processo judicial segue o padrão CNJ:
```
NNNNNNN-DD.AAAA.J.TT.OOOO
```

| Parte | Descrição | Uso no S-2500 |
|-------|-----------|---------------|
| NNNNNNN | Número sequencial | - |
| DD | Dígito verificador | - |
| AAAA | Ano do ajuizamento | - |
| **J** | **Justiça (5=Trabalho)** | Validação |
| **TT** | **Região do TRT (01-24)** | Determina endpoint + UF |
| **OOOO** | **Código da unidade (vara)** | → `idVara` |

---

## 🗺️ Mapeamento TRT → UF

| TRT | UF(s) | Endpoint |
|-----|-------|----------|
| 01 | RJ | api_publica_trt1 |
| 02 | SP (Capital/Grande SP) | api_publica_trt2 |
| 03 | MG | api_publica_trt3 |
| 04 | RS | api_publica_trt4 |
| 05 | BA | api_publica_trt5 |
| 06 | PE | api_publica_trt6 |
| 07 | CE | api_publica_trt7 |
| 08 | PA, AP | api_publica_trt8 |
| 09 | PR | api_publica_trt9 |
| 10 | DF, TO | api_publica_trt10 |
| 11 | AM, RR | api_publica_trt11 |
| 12 | SC | api_publica_trt12 |
| 13 | PB | api_publica_trt13 |
| 14 | RO, AC | api_publica_trt14 |
| 15 | SP (Interior/Campinas) | api_publica_trt15 |
| 16 | MA | api_publica_trt16 |
| 17 | ES | api_publica_trt17 |
| 18 | GO | api_publica_trt18 |
| 19 | AL | api_publica_trt19 |
| 20 | SE | api_publica_trt20 |
| 21 | RN | api_publica_trt21 |
| 22 | PI | api_publica_trt22 |
| 23 | MT | api_publica_trt23 |
| 24 | MS | api_publica_trt24 |

**Para TRTs multi-UF (8, 10, 11, 14):** A UF é derivada do `codigoMunicipioIBGE` retornado — os 2 primeiros dígitos do código IBGE do município identificam a UF.

---

## 🔄 Mapeamento API → S-2500

| Campo Datajud | Campo S-2500 | Lógica |
|---------------|-------------|--------|
| `orgaoJulgador.codigoMunicipioIBGE` | `codMunic` | Direto (7 dígitos IBGE) |
| `orgaoJulgador.codigoMunicipioIBGE` | `ufVara` | Primeiros 2 dígitos → tabela IBGE UF |
| `orgaoJulgador.codigo` | `idVara` | **OU** extrair OOOO do número CNJ |
| `orgaoJulgador.nome` | (exibir info) | Nome da vara/serventia |
| `classe.nome` | (exibir info) | Natureza da ação |
| `assuntos[].nome` | (exibir info) | Assuntos do processo |
| `dataAjuizamento` | (exibir info) | Data de ajuizamento |
| `grau` | (exibir info) | Instância (G1, G2) |
| `formato.nome` | (exibir info) | Físico ou Eletrônico |

### Tabela IBGE UF (primeiros 2 dígitos do código município)

| Código | UF | Código | UF | Código | UF |
|--------|-----|--------|-----|--------|-----|
| 11 | RO | 21 | MA | 33 | RJ |
| 12 | AC | 22 | PI | 35 | SP |
| 13 | AM | 23 | CE | 41 | PR |
| 14 | RR | 24 | RN | 42 | SC |
| 15 | PA | 25 | PB | 43 | RS |
| 16 | AP | 26 | PE | 50 | MS |
| 17 | TO | 27 | AL | 51 | MT |
| 29 | BA | 28 | SE | 52 | GO |
| 31 | MG | 32 | ES | 53 | DF |

---

## 🏗️ Arquitetura da Implementação

### Fluxo do Usuário
```
1. Usuário seleciona "Origem = 1 (Processo Judicial)"
2. Usuário digita o número do processo (nrProcTrab)
3. Quando completa 20 dígitos → botão "🔍 Consultar Processo" aparece
4. Clique no botão → chamada ao backend
5. Backend faz proxy para API Datajud
6. Resposta preenche automaticamente: ufVara, codMunic, idVara
7. Card de informações extras é exibido (nome da vara, assuntos, etc.)
```

### Componentes a Criar/Modificar

#### Backend (FastAPI)
```
python-backend/
├── main.py                    # Nova rota: POST /api/datajud/consulta-processo
└── datajud_service.py         # NOVO: Service para consulta Datajud
```

#### Frontend (React)
```
frontend/src/components/wizard/
├── Step3ProcessInfo.js        # MODIFICAR: adicionar botão consulta + auto-fill
└── ProcessoConsultaCard.js    # NOVO: Card com dados do processo consultado
```

---

## 📝 Fases de Implementação

### Fase 1: Backend - Rota Proxy Datajud
**Arquivo:** `python-backend/datajud_service.py`

1. Criar service que:
   - Recebe número do processo (20 dígitos)
   - Parseia formato CNJ → extrai J, TT, OOOO
   - Valida que J=5 (Justiça do Trabalho)
   - Monta endpoint: `api_publica_trt{TT}`
   - Faz POST para Datajud com query match
   - Parseia resposta → retorna dados mapeados

2. **Rota FastAPI:** `POST /api/datajud/consulta-processo`
   - Input: `{ "nrProcTrab": "NNNNNNN-DD.AAAA.J.TT.OOOO" }`
   - Output:
     ```json
     {
       "success": true,
       "dados": {
         "ufVara": "SP",
         "codMunic": "3550308",
         "idVara": "0046",
         "nomeVara": "46ª Vara do Trabalho de São Paulo",
         "classeProcessual": "AÇÃO TRABALHISTA - RITO ORDINÁRIO",
         "assuntos": ["Rescisão Indireta", "FGTS"],
         "dataAjuizamento": "2024-03-15",
         "grau": "G1",
         "formato": "Eletrônico",
         "tribunal": "TRT2"
       }
     }
     ```

### Fase 2: Frontend - Integração no Step 3
**Arquivo:** `frontend/src/components/wizard/Step3ProcessInfo.js`

1. Adicionar botão "🔍 Consultar Processo" ao lado do campo nrProcTrab
2. Quando o número tem 20 dígitos e origem=1 → habilitar botão
3. Ao clicar → loading spinner → chamada ao backend
4. Auto-preencher ufVara, codMunic, idVara
5. Exibir card informativo com dados extras do processo

### Fase 3: Card de Dados do Processo
**Arquivo:** `frontend/src/components/wizard/ProcessoConsultaCard.js`

Card com info visual mostrando:
- ✅ Nome da Vara  
- ✅ Classe Processual
- ✅ Assuntos
- ✅ Data de Ajuizamento
- ✅ Grau/Instância
- ✅ Formato (Eletrônico/Físico)

---

## ⚙️ Detalhes Técnicos

### Request para Datajud
```python
import requests

DATAJUD_API_KEY = "cDZHYzlZa0JadVREZDJCendQbXY6SkJlTzNjLV9TRENyQk1RdnFKZGRQdw=="
DATAJUD_BASE_URL = "https://api-publica.datajud.cnj.jus.br"

def consultar_processo(numero_processo: str):
    # Remove formatação: "0000832-35.2018.5.02.0036" → "00008323520185020036"
    numero_limpo = numero_processo.replace("-", "").replace(".", "")
    
    # Extrai campos do CNJ
    justica = numero_limpo[13]      # J (5=Trabalho)
    trt_regiao = numero_limpo[14:16] # TT (01-24)
    vara = numero_limpo[16:20]       # OOOO
    
    if justica != "5":
        raise ValueError("Processo não é da Justiça do Trabalho")
    
    endpoint = f"{DATAJUD_BASE_URL}/api_publica_trt{int(trt_regiao)}/_search"
    
    headers = {
        "Authorization": f"APIKey {DATAJUD_API_KEY}",
        "Content-Type": "application/json"
    }
    
    body = {
        "query": {
            "match": {
                "numeroProcesso": numero_limpo
            }
        }
    }
    
    response = requests.post(endpoint, headers=headers, json=body, timeout=30)
    response.raise_for_status()
    
    data = response.json()
    hits = data.get("hits", {}).get("hits", [])
    
    if not hits:
        return None
    
    processo = hits[0]["_source"]
    return {
        "ufVara": ibge_to_uf(processo["orgaoJulgador"]["codigoMunicipioIBGE"]),
        "codMunic": str(processo["orgaoJulgador"]["codigoMunicipioIBGE"]),
        "idVara": vara.lstrip("0") or "0",
        "nomeVara": processo["orgaoJulgador"]["nome"],
        "classeProcessual": processo.get("classe", {}).get("nome", ""),
        "assuntos": [a["nome"] for a in processo.get("assuntos", [])],
        "dataAjuizamento": processo.get("dataAjuizamento", ""),
        "grau": processo.get("grau", ""),
        "formato": processo.get("formato", {}).get("nome", ""),
        "tribunal": processo.get("tribunal", "")
    }
```

### Tabela IBGE → UF (Python)
```python
IBGE_UF = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA",
    "16": "AP", "17": "TO", "21": "MA", "22": "PI", "23": "CE",
    "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE",
    "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
    "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT",
    "52": "GO", "53": "DF"
}

def ibge_to_uf(codigo_ibge):
    """Extrai UF dos 2 primeiros dígitos do código IBGE do município"""
    codigo_str = str(codigo_ibge)
    return IBGE_UF.get(codigo_str[:2], "")
```

---

## ✅ Checklist de Implementação

- [ ] Criar `datajud_service.py` no backend
- [ ] Adicionar rota `POST /api/datajud/consulta-processo` em `main.py`
- [ ] Testar chamada à API Datajud com processo real
- [ ] Modificar `Step3ProcessInfo.js` - botão de consulta
- [ ] Criar `ProcessoConsultaCard.js` - card informativo
- [ ] Auto-preenchimento dos 3 campos (ufVara, codMunic, idVara)
- [ ] Loading state + tratamento de erros
- [ ] Testar com processos trabalhistas reais
- [ ] Commit e push na branch

---

## 🚨 Considerações

1. **A chave API é PÚBLICA** - não precisa estar no .env, mas pode ser configurável
2. **A chave pode mudar** - CNJ pode alterar a qualquer momento, sempre verificar em https://datajud-wiki.cnj.jus.br/api-publica/acesso
3. **Processos sigilosos** não são retornados
4. **Não há rate limit documentado**, mas usar com moderação
5. **codMunic do IBGE** tem 7 dígitos no Datajud - verificar se é o mesmo formato do eSocial (sim, é!)
6. **idVara** no S-2500 aceita 1-4 dígitos - o OOOO do CNJ é exatamente isso

---

*Documento criado em 25/02/2026*
*Projeto eSocial S-2500/S-2501*
