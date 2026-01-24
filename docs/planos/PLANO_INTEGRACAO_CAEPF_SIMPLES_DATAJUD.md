# 📋 PLANO DE INTEGRAÇÃO: CAEPF + Simples Nacional + DataJud

**Data:** 24/01/2026  
**Objetivo:** Adicionar botão na tela de cadastro de funcionário para consultar CAEPF, Simples Nacional e processos judiciais por CPF

---

## 🎯 RESUMO EXECUTIVO

Na tela de criação de funcionário, quando o usuário buscar o CPF via SERPRO:
1. **Botão extra** que consulta CAEPF e Simples Nacional
2. **Salvar cache** no MongoDB para evitar consultas repetidas
3. **Opcional:** Consultar DataJud para processos trabalhistas do CPF

---

## 📊 FONTES DE DADOS

### 1. **SERPRO BCadastros** (CAEPF + Simples Nacional)
| Dado | Endpoint | Contratação |
|------|----------|-------------|
| **CAEPF** | `bcadastros.serpro.gov.br/caepf/{cpf}` | Loja SERPRO |
| **Simples Nacional** | `bcadastros.serpro.gov.br/sn/{cnpj}` | Mesmo contrato |
| **CPF** | Já temos! | ✅ |

**URL Documentação:** https://bcadastros.serpro.gov.br/documentacao/cadastro_caepf/

### 2. **DataJud - CNJ** (Processos Judiciais)
| Dado | Endpoint | Acesso |
|------|----------|--------|
| **Processos Trabalhistas** | `api-publica.datajud.cnj.jus.br/api_publica_{tribunal}` | API Key CNJ |

**URL Documentação:** https://datajud-wiki.cnj.jus.br/api-publica/endpoints

---

## 🗄️ ESTRUTURA DO BANCO (MongoDB)

### Collection: `consultas_cpf_cache`

```javascript
{
  "_id": ObjectId(),
  "cpf": "12345678901",                    // CPF consultado (índice único)
  
  // Dados básicos do CPF (já temos do SERPRO)
  "cpf_info": {
    "nome": "JOÃO DA SILVA",
    "nascimento": "1985-05-15",
    "situacao": "REGULAR",
    "consultado_em": ISODate("2026-01-24T10:30:00Z")
  },
  
  // CAEPF - Cadastro de Atividade Econômica PF
  "caepf": {
    "tem_caepf": true,                      // Se tem ou não
    "inscricoes": [
      {
        "nro_aepf_completo": "00000002500171",
        "tipo_contribuinte": "Contribuinte Individual",
        "atividade": "Produtor Rural Pessoa Física",
        "qualificacao": "PRODUTOR RURAL",
        "situacao": "ATIVA",
        "data_inicio": "2020-03-15",
        "cei": "800000001302",
        "municipio": "CAMPINAS",
        "uf": "SP",
        "cnaes": [
          { "codigo": "0111301", "descricao": "CULTIVO DE ARROZ" }
        ]
      }
    ],
    "consultado_em": ISODate("2026-01-24T10:30:00Z")
  },
  
  // Simples Nacional (para quem é MEI ou tem CNPJ vinculado)
  "simples_nacional": {
    "tem_cnpj_vinculado": true,
    "cnpj": "12345678000199",
    "razao_social": "JOAO DA SILVA MEI",
    "optante_simples": true,
    "optante_simei": true,
    "situacao": "OPTANTE",
    "data_opcao": "2022-01-01",
    "consultado_em": ISODate("2026-01-24T10:30:00Z")
  },
  
  // DataJud - Processos Trabalhistas (opcional)
  "processos_trabalhistas": {
    "total_encontrados": 2,
    "processos": [
      {
        "numero_processo": "0001234-56.2024.5.02.0001",
        "tribunal": "TRT2",
        "classe": "AÇÃO TRABALHISTA",
        "data_ajuizamento": "2024-03-10",
        "polo": "AUTOR",                    // ou RÉEU
        "valor_causa": 50000.00,
        "status": "EM ANDAMENTO"
      }
    ],
    "consultado_em": ISODate("2026-01-24T10:30:00Z")
  },
  
  // Metadados
  "created_at": ISODate("2026-01-24T10:30:00Z"),
  "updated_at": ISODate("2026-01-24T10:30:00Z"),
  "validade_cache_dias": 30                 // Reconsultar após 30 dias
}
```

### Índices necessários:
```javascript
db.consultas_cpf_cache.createIndex({ "cpf": 1 }, { unique: true })
db.consultas_cpf_cache.createIndex({ "updated_at": 1 }, { expireAfterSeconds: 2592000 }) // 30 dias TTL
```

---

## 🔧 IMPLEMENTAÇÃO BACKEND

### 1. Novo arquivo: `python-backend/services/consulta_cpf_service.py`

```python
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient
import httpx

class ConsultaCPFService:
    """Serviço unificado para consultas de CPF (CAEPF, Simples, DataJud)"""
    
    def __init__(self, db):
        self.db = db
        self.collection = db.consultas_cpf_cache
        self.cache_dias = 30
        
    async def consultar_completo(self, cpf: str, force_refresh: bool = False) -> dict:
        """
        Consulta completa: verifica cache, se não tiver ou expirou, consulta APIs
        """
        cpf_limpo = cpf.replace(".", "").replace("-", "")
        
        # 1. Verificar cache
        if not force_refresh:
            cache = await self._get_cache(cpf_limpo)
            if cache and not self._cache_expirado(cache):
                return cache
        
        # 2. Consultar APIs em paralelo
        resultado = {
            "cpf": cpf_limpo,
            "caepf": await self._consultar_caepf(cpf_limpo),
            "simples_nacional": await self._consultar_simples(cpf_limpo),
            "processos_trabalhistas": await self._consultar_datajud(cpf_limpo),
            "updated_at": datetime.utcnow()
        }
        
        # 3. Salvar no cache
        await self._save_cache(cpf_limpo, resultado)
        
        return resultado
    
    async def _consultar_caepf(self, cpf: str) -> dict:
        """Consulta CAEPF no SERPRO BCadastros"""
        try:
            # TODO: Implementar chamada real à API SERPRO
            # headers = {"Authorization": f"Bearer {token}"}
            # response = await httpx.get(f"{SERPRO_URL}/caepf/{cpf}", headers=headers)
            return {
                "tem_caepf": False,
                "inscricoes": [],
                "consultado_em": datetime.utcnow(),
                "status": "API_NAO_CONFIGURADA"
            }
        except Exception as e:
            return {"erro": str(e), "consultado_em": datetime.utcnow()}
    
    async def _consultar_simples(self, cpf: str) -> dict:
        """Consulta Simples Nacional (MEI vinculado ao CPF)"""
        try:
            # TODO: Implementar consulta de CNPJ MEI vinculado ao CPF
            return {
                "tem_cnpj_vinculado": False,
                "consultado_em": datetime.utcnow(),
                "status": "API_NAO_CONFIGURADA"
            }
        except Exception as e:
            return {"erro": str(e), "consultado_em": datetime.utcnow()}
    
    async def _consultar_datajud(self, cpf: str) -> dict:
        """Consulta processos trabalhistas no DataJud"""
        try:
            # TODO: Implementar chamada real à API DataJud
            # Consultar TRTs (1-24) para processos trabalhistas
            return {
                "total_encontrados": 0,
                "processos": [],
                "consultado_em": datetime.utcnow(),
                "status": "API_NAO_CONFIGURADA"
            }
        except Exception as e:
            return {"erro": str(e), "consultado_em": datetime.utcnow()}
    
    async def _get_cache(self, cpf: str) -> dict:
        return await self.collection.find_one({"cpf": cpf})
    
    async def _save_cache(self, cpf: str, data: dict):
        await self.collection.update_one(
            {"cpf": cpf},
            {"$set": data, "$setOnInsert": {"created_at": datetime.utcnow()}},
            upsert=True
        )
    
    def _cache_expirado(self, cache: dict) -> bool:
        if not cache.get("updated_at"):
            return True
        expira_em = cache["updated_at"] + timedelta(days=self.cache_dias)
        return datetime.utcnow() > expira_em
```

### 2. Nova rota: `python-backend/routes/consulta_cpf.py`

```python
from fastapi import APIRouter, HTTPException
from services.consulta_cpf_service import ConsultaCPFService

router = APIRouter(prefix="/api/consulta-cpf", tags=["Consulta CPF"])

@router.get("/{cpf}/completo")
async def consultar_cpf_completo(cpf: str, force: bool = False):
    """
    Consulta completa de CPF: CAEPF + Simples Nacional + DataJud
    
    - **cpf**: CPF a ser consultado (com ou sem formatação)
    - **force**: Se True, ignora o cache e reconsulta as APIs
    """
    service = ConsultaCPFService(db)
    resultado = await service.consultar_completo(cpf, force_refresh=force)
    return resultado

@router.get("/{cpf}/caepf")
async def consultar_caepf(cpf: str):
    """Consulta apenas CAEPF"""
    service = ConsultaCPFService(db)
    return await service._consultar_caepf(cpf)

@router.get("/{cpf}/simples")
async def consultar_simples(cpf: str):
    """Consulta apenas Simples Nacional (MEI vinculado)"""
    service = ConsultaCPFService(db)
    return await service._consultar_simples(cpf)

@router.get("/{cpf}/processos")
async def consultar_processos(cpf: str):
    """Consulta apenas DataJud (processos trabalhistas)"""
    service = ConsultaCPFService(db)
    return await service._consultar_datajud(cpf)
```

---

## 🖥️ IMPLEMENTAÇÃO FRONTEND

### Tela de Cadastro de Funcionário - Botão Extra

```jsx
// Adicionar ao componente de cadastro de funcionário
const [consultaExtra, setConsultaExtra] = useState(null);
const [loadingExtra, setLoadingExtra] = useState(false);

const handleConsultarDadosExtras = async () => {
  if (!cpf) return;
  setLoadingExtra(true);
  try {
    const response = await fetch(`/api/consulta-cpf/${cpf}/completo`);
    const data = await response.json();
    setConsultaExtra(data);
  } catch (error) {
    console.error('Erro na consulta:', error);
  } finally {
    setLoadingExtra(false);
  }
};

// No JSX, após o botão de consulta CPF SERPRO:
<Button
  variant="outlined"
  color="secondary"
  onClick={handleConsultarDadosExtras}
  disabled={!cpf || loadingExtra}
  startIcon={loadingExtra ? <CircularProgress size={20} /> : <SearchIcon />}
>
  Consultar CAEPF / Simples
</Button>

{consultaExtra && (
  <Box sx={{ mt: 2, p: 2, bgcolor: '#f5f5f5', borderRadius: 2 }}>
    <Typography variant="subtitle2">📋 Dados Extras:</Typography>
    
    {/* CAEPF */}
    <Chip
      label={consultaExtra.caepf?.tem_caepf ? "✅ Tem CAEPF" : "❌ Sem CAEPF"}
      color={consultaExtra.caepf?.tem_caepf ? "success" : "default"}
      size="small"
      sx={{ mr: 1 }}
    />
    
    {/* Simples Nacional */}
    <Chip
      label={consultaExtra.simples_nacional?.optante_simples ? "✅ Optante Simples" : "❌ Não Optante"}
      color={consultaExtra.simples_nacional?.optante_simples ? "warning" : "default"}
      size="small"
      sx={{ mr: 1 }}
    />
    
    {/* Processos */}
    {consultaExtra.processos_trabalhistas?.total_encontrados > 0 && (
      <Chip
        label={`⚠️ ${consultaExtra.processos_trabalhistas.total_encontrados} Processos`}
        color="error"
        size="small"
      />
    )}
  </Box>
)}
```

---

## 📋 CHECKLIST DE IMPLEMENTAÇÃO

### Fase 1: Banco de Dados ⏱️ 1 dia
- [ ] Criar collection `consultas_cpf_cache` no MongoDB
- [ ] Criar índices (CPF único + TTL)
- [ ] Testar inserção/leitura

### Fase 2: Backend - Estrutura ⏱️ 1 dia
- [ ] Criar `services/consulta_cpf_service.py`
- [ ] Criar `routes/consulta_cpf.py`
- [ ] Registrar rotas no `main.py`
- [ ] Testar endpoints com mock

### Fase 3: Integração SERPRO BCadastros ⏱️ 2 dias
- [ ] Verificar contratação do BCadastros na Loja SERPRO
- [ ] Obter credenciais (Client ID/Secret)
- [ ] Implementar autenticação OAuth2
- [ ] Implementar consulta CAEPF real
- [ ] Implementar consulta Simples Nacional

### Fase 4: Integração DataJud (Opcional) ⏱️ 2 dias
- [ ] Solicitar API Key no CNJ
- [ ] Implementar consulta nos TRTs
- [ ] Filtrar por CPF como parte (autor/réu)

### Fase 5: Frontend ⏱️ 1 dia
- [ ] Adicionar botão na tela de funcionário
- [ ] Criar componente de exibição dos dados
- [ ] Tratar loading/erros
- [ ] Testar E2E

### Fase 6: Testes ⏱️ 1 dia
- [ ] Testes unitários do serviço
- [ ] Testes de integração
- [ ] Testes E2E do fluxo completo

---

## 🔐 CREDENCIAIS NECESSÁRIAS

| Serviço | Onde Obter | Status |
|---------|------------|--------|
| **SERPRO CPF** | Loja SERPRO | ✅ Já temos |
| **SERPRO BCadastros (CAEPF)** | loja.serpro.gov.br | ⏳ Contratar |
| **DataJud CNJ** | datajud-wiki.cnj.jus.br | ⏳ Solicitar API Key |

---

## 💰 CUSTOS ESTIMADOS

| Serviço | Modelo | Custo Estimado |
|---------|--------|----------------|
| SERPRO BCadastros | Por consulta | ~R$ 0,05 - 0,10/consulta |
| DataJud CNJ | Gratuito | R$ 0,00 |

**Com cache de 30 dias:** Reduz ~90% das consultas repetidas!

---

## 📝 DADOS RETORNADOS

### CAEPF (Produtor Rural / Autônomo)
- Número do CAEPF (14 dígitos)
- Tipo de contribuinte
- Atividade econômica
- Qualificação
- Situação cadastral
- CNAEs vinculados
- Endereço da atividade
- CEI antigo (se houver)

### Simples Nacional (MEI)
- Se é optante do Simples
- Se é optante do SIMEI
- CNPJ do MEI (se tiver)
- Data de opção
- Situação atual

### DataJud (Processos)
- Número do processo
- Tribunal
- Classe processual
- Data de ajuizamento
- Valor da causa
- Situação

---

*Plano criado em 24/01/2026 - Sistema eSocial S-2500*
