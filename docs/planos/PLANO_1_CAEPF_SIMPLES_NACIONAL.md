# 📋 PLANO 1: Integração CAEPF + Simples Nacional

**Data:** 24/01/2026  
**Prioridade:** ALTA  
**Estimativa:** 4-5 dias  

---

## 🎯 OBJETIVO

Quando o usuário consultar um CPF no sistema (tela de funcionário), ter um botão que:
1. Consulta se o CPF tem **CAEPF** (produtor rural/autônomo)
2. Consulta se o CPF é **MEI** ou tem empresa no **Simples Nacional**
3. **Salva no banco** para não consultar novamente (cache 30 dias)

---

## 📊 APIs A UTILIZAR

### SERPRO BCadastros
**URL Base:** `https://gateway.apiserpro.serpro.gov.br`

| Endpoint | Descrição |
|----------|-----------|
| `/consulta-caepf/v1/caepf/{cpf}` | Lista CAEPF do CPF |
| `/consulta-sn/v1/simples/{cnpj}` | Situação Simples Nacional |

**Autenticação:** OAuth2 (mesmo padrão do CPF que já temos)

**Documentação:**
- https://servicos.serpro.gov.br/api-consulta-caepf/
- https://servicos.serpro.gov.br/api-consulta-simples/

---

## 🗄️ SCHEMA MONGODB

### Collection: `cpf_consultas_extras`

```javascript
{
  "_id": ObjectId(),
  "cpf": "12345678901",                    // Índice único
  
  // === CAEPF ===
  "caepf": {
    "consultado": true,
    "tem_inscricao": false,                // true se tem CAEPF ativo
    "inscricoes": [
      {
        "numero": "12345678901234",        // 14 dígitos
        "tipo": "PRODUTOR_RURAL",          // PRODUTOR_RURAL, SEG_ESPECIAL, AUTONOMO
        "situacao": "ATIVA",               // ATIVA, BAIXADA, SUSPENSA, NULA
        "data_inicio": "2020-01-15",
        "data_baixa": null,
        "atividade_principal": {
          "codigo": "0111301",
          "descricao": "Cultivo de arroz"
        },
        "endereco": {
          "municipio": "CAMPINAS",
          "uf": "SP"
        }
      }
    ],
    "data_consulta": ISODate("2026-01-24T10:30:00Z"),
    "erro": null                           // Mensagem de erro se falhou
  },
  
  // === SIMPLES NACIONAL ===
  "simples_nacional": {
    "consultado": true,
    "tem_cnpj_vinculado": true,            // Se encontrou CNPJ vinculado ao CPF
    "cnpj": "12345678000199",
    "razao_social": "JOAO DA SILVA 12345678901",
    "optante_simples": true,
    "optante_simei": true,                 // MEI
    "data_opcao_simples": "2022-01-01",
    "data_opcao_simei": "2022-01-01",
    "situacao_simples": "OPTANTE",         // OPTANTE, NAO_OPTANTE, EXCLUIDO
    "situacao_simei": "ENQUADRADO",        // ENQUADRADO, DESENQUADRADO
    "data_consulta": ISODate("2026-01-24T10:30:00Z"),
    "erro": null
  },
  
  // === METADADOS ===
  "created_at": ISODate("2026-01-24T10:30:00Z"),
  "updated_at": ISODate("2026-01-24T10:30:00Z"),
  "cache_valido_ate": ISODate("2026-02-23T10:30:00Z")  // +30 dias
}
```

---

## 🔧 IMPLEMENTAÇÃO BACKEND

### Arquivo 1: `python-backend/models/cpf_consulta_extra.py`

```python
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class AtividadeCAEPF(BaseModel):
    codigo: str
    descricao: str

class EnderecoCAEPF(BaseModel):
    municipio: str
    uf: str

class InscricaoCAEPF(BaseModel):
    numero: str
    tipo: str  # PRODUTOR_RURAL, SEG_ESPECIAL, AUTONOMO
    situacao: str  # ATIVA, BAIXADA, SUSPENSA, NULA
    data_inicio: Optional[str]
    data_baixa: Optional[str]
    atividade_principal: Optional[AtividadeCAEPF]
    endereco: Optional[EnderecoCAEPF]

class CAEPFInfo(BaseModel):
    consultado: bool = False
    tem_inscricao: bool = False
    inscricoes: List[InscricaoCAEPF] = []
    data_consulta: Optional[datetime]
    erro: Optional[str]

class SimplesNacionalInfo(BaseModel):
    consultado: bool = False
    tem_cnpj_vinculado: bool = False
    cnpj: Optional[str]
    razao_social: Optional[str]
    optante_simples: bool = False
    optante_simei: bool = False
    data_opcao_simples: Optional[str]
    data_opcao_simei: Optional[str]
    situacao_simples: Optional[str]
    situacao_simei: Optional[str]
    data_consulta: Optional[datetime]
    erro: Optional[str]

class CPFConsultaExtra(BaseModel):
    cpf: str
    caepf: Optional[CAEPFInfo]
    simples_nacional: Optional[SimplesNacionalInfo]
    created_at: datetime
    updated_at: datetime
    cache_valido_ate: datetime
```

### Arquivo 2: `python-backend/services/caepf_simples_service.py`

```python
import httpx
from datetime import datetime, timedelta
from typing import Optional
import os

class CAEPFSimplesService:
    """Serviço para consultar CAEPF e Simples Nacional no SERPRO"""
    
    def __init__(self, db):
        self.db = db
        self.collection = db.cpf_consultas_extras
        self.cache_dias = 30
        
        # Credenciais SERPRO (mesmo padrão do CPF)
        self.consumer_key = os.getenv("SERPRO_CONSUMER_KEY")
        self.consumer_secret = os.getenv("SERPRO_CONSUMER_SECRET")
        self.token_url = "https://gateway.apiserpro.serpro.gov.br/token"
        self.caepf_url = "https://gateway.apiserpro.serpro.gov.br/consulta-caepf/v1/caepf"
        self.simples_url = "https://gateway.apiserpro.serpro.gov.br/consulta-sn/v1/simples"
        
        self._token = None
        self._token_expires = None
    
    async def consultar_cpf_completo(self, cpf: str, force: bool = False) -> dict:
        """
        Consulta CAEPF e Simples Nacional para um CPF.
        Usa cache se disponível e não expirado.
        """
        cpf_limpo = self._limpar_cpf(cpf)
        
        # Verificar cache
        if not force:
            cache = await self._buscar_cache(cpf_limpo)
            if cache and datetime.utcnow() < cache.get("cache_valido_ate", datetime.min):
                cache["_from_cache"] = True
                return cache
        
        # Consultar APIs
        agora = datetime.utcnow()
        resultado = {
            "cpf": cpf_limpo,
            "caepf": await self._consultar_caepf(cpf_limpo),
            "simples_nacional": await self._consultar_simples_por_cpf(cpf_limpo),
            "created_at": agora,
            "updated_at": agora,
            "cache_valido_ate": agora + timedelta(days=self.cache_dias),
            "_from_cache": False
        }
        
        # Salvar no cache
        await self._salvar_cache(cpf_limpo, resultado)
        
        return resultado
    
    async def _get_token(self) -> str:
        """Obtém token OAuth2 do SERPRO"""
        if self._token and self._token_expires and datetime.utcnow() < self._token_expires:
            return self._token
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.token_url,
                data={"grant_type": "client_credentials"},
                auth=(self.consumer_key, self.consumer_secret)
            )
            response.raise_for_status()
            data = response.json()
            self._token = data["access_token"]
            self._token_expires = datetime.utcnow() + timedelta(seconds=data.get("expires_in", 3600) - 60)
            return self._token
    
    async def _consultar_caepf(self, cpf: str) -> dict:
        """Consulta CAEPF no SERPRO"""
        resultado = {
            "consultado": True,
            "tem_inscricao": False,
            "inscricoes": [],
            "data_consulta": datetime.utcnow(),
            "erro": None
        }
        
        try:
            token = await self._get_token()
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.caepf_url}/{cpf}",
                    headers={"Authorization": f"Bearer {token}"}
                )
                
                if response.status_code == 404:
                    # CPF não tem CAEPF - isso é OK, não é erro
                    return resultado
                
                response.raise_for_status()
                data = response.json()
                
                # Processar resposta
                if data.get("inscricoes"):
                    resultado["tem_inscricao"] = True
                    resultado["inscricoes"] = [
                        {
                            "numero": insc.get("numeroInscricao"),
                            "tipo": insc.get("tipoContribuinte"),
                            "situacao": insc.get("situacao"),
                            "data_inicio": insc.get("dataInicio"),
                            "data_baixa": insc.get("dataBaixa"),
                            "atividade_principal": {
                                "codigo": insc.get("atividadePrincipal", {}).get("codigo"),
                                "descricao": insc.get("atividadePrincipal", {}).get("descricao")
                            } if insc.get("atividadePrincipal") else None,
                            "endereco": {
                                "municipio": insc.get("endereco", {}).get("municipio"),
                                "uf": insc.get("endereco", {}).get("uf")
                            } if insc.get("endereco") else None
                        }
                        for insc in data["inscricoes"]
                    ]
                    
        except httpx.HTTPStatusError as e:
            resultado["erro"] = f"HTTP {e.response.status_code}: {e.response.text}"
        except Exception as e:
            resultado["erro"] = str(e)
        
        return resultado
    
    async def _consultar_simples_por_cpf(self, cpf: str) -> dict:
        """
        Consulta Simples Nacional.
        NOTA: A API do Simples é por CNPJ. Para CPF, precisamos:
        1. Buscar CNPJ vinculado ao CPF (MEI usa CPF como base do CNPJ)
        2. Ou receber o CNPJ como parâmetro opcional
        
        Para MEI: CNPJ = CPF + 0001 + DV (ex: 12345678901 -> 12345678000199)
        """
        resultado = {
            "consultado": True,
            "tem_cnpj_vinculado": False,
            "cnpj": None,
            "razao_social": None,
            "optante_simples": False,
            "optante_simei": False,
            "data_opcao_simples": None,
            "data_opcao_simei": None,
            "situacao_simples": None,
            "situacao_simei": None,
            "data_consulta": datetime.utcnow(),
            "erro": None
        }
        
        try:
            # Tentar CNPJ MEI (CPF + 0001 + DV)
            cnpj_mei = self._cpf_para_cnpj_mei(cpf)
            if cnpj_mei:
                dados_simples = await self._consultar_simples_cnpj(cnpj_mei)
                if dados_simples and not dados_simples.get("erro"):
                    resultado.update(dados_simples)
                    resultado["tem_cnpj_vinculado"] = True
                    resultado["cnpj"] = cnpj_mei
                    
        except Exception as e:
            resultado["erro"] = str(e)
        
        return resultado
    
    async def _consultar_simples_cnpj(self, cnpj: str) -> dict:
        """Consulta Simples Nacional por CNPJ"""
        try:
            token = await self._get_token()
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.simples_url}/{cnpj}",
                    headers={"Authorization": f"Bearer {token}"}
                )
                
                if response.status_code == 404:
                    return None  # CNPJ não existe ou não é optante
                
                response.raise_for_status()
                data = response.json()
                
                return {
                    "razao_social": data.get("razaoSocial"),
                    "optante_simples": data.get("optanteSimples", False),
                    "optante_simei": data.get("optanteMei", False),
                    "data_opcao_simples": data.get("dataOpcaoSimples"),
                    "data_opcao_simei": data.get("dataOpcaoMei"),
                    "situacao_simples": data.get("situacaoSimples"),
                    "situacao_simei": data.get("situacaoMei"),
                }
                
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            return {"erro": f"HTTP {e.response.status_code}"}
        except Exception as e:
            return {"erro": str(e)}
    
    def _cpf_para_cnpj_mei(self, cpf: str) -> Optional[str]:
        """
        Converte CPF para possível CNPJ MEI.
        MEI: CPF + 0001 + 2 dígitos verificadores
        """
        if len(cpf) != 11:
            return None
        
        base = cpf + "0001"
        
        # Calcula primeiro DV
        pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma1 = sum(int(base[i]) * pesos1[i] for i in range(12))
        resto1 = soma1 % 11
        dv1 = 0 if resto1 < 2 else 11 - resto1
        
        # Calcula segundo DV
        base_dv1 = base + str(dv1)
        pesos2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma2 = sum(int(base_dv1[i]) * pesos2[i] for i in range(13))
        resto2 = soma2 % 11
        dv2 = 0 if resto2 < 2 else 11 - resto2
        
        return base + str(dv1) + str(dv2)
    
    def _limpar_cpf(self, cpf: str) -> str:
        return "".join(c for c in cpf if c.isdigit())
    
    async def _buscar_cache(self, cpf: str) -> Optional[dict]:
        return await self.collection.find_one({"cpf": cpf})
    
    async def _salvar_cache(self, cpf: str, dados: dict):
        await self.collection.update_one(
            {"cpf": cpf},
            {"$set": dados},
            upsert=True
        )
```

### Arquivo 3: `python-backend/routes/consulta_extra.py`

```python
from fastapi import APIRouter, HTTPException, Depends
from services.caepf_simples_service import CAEPFSimplesService
from database import get_database

router = APIRouter(prefix="/api/consulta-extra", tags=["Consultas Extras"])

@router.get("/{cpf}")
async def consultar_cpf_extras(cpf: str, force: bool = False):
    """
    Consulta CAEPF e Simples Nacional para um CPF.
    
    - **cpf**: CPF a consultar (com ou sem formatação)
    - **force**: Se True, ignora cache e reconsulta as APIs
    
    Retorna:
    - caepf: Informações de CAEPF (produtor rural, autônomo)
    - simples_nacional: Se é MEI ou optante do Simples
    - _from_cache: Se veio do cache ou foi consultado agora
    """
    db = await get_database()
    service = CAEPFSimplesService(db)
    
    try:
        resultado = await service.consultar_cpf_completo(cpf, force=force)
        return resultado
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{cpf}/caepf")
async def consultar_apenas_caepf(cpf: str):
    """Consulta apenas CAEPF"""
    db = await get_database()
    service = CAEPFSimplesService(db)
    return await service._consultar_caepf(cpf.replace(".", "").replace("-", ""))

@router.get("/{cpf}/simples")
async def consultar_apenas_simples(cpf: str, cnpj: str = None):
    """
    Consulta apenas Simples Nacional.
    Se não passar CNPJ, tenta descobrir CNPJ MEI do CPF.
    """
    db = await get_database()
    service = CAEPFSimplesService(db)
    
    if cnpj:
        return await service._consultar_simples_cnpj(cnpj.replace(".", "").replace("/", "").replace("-", ""))
    else:
        return await service._consultar_simples_por_cpf(cpf.replace(".", "").replace("-", ""))
```

---

## 🖥️ IMPLEMENTAÇÃO FRONTEND

### Onde adicionar o botão?

Na tela de **cadastro/edição de funcionário**, após consultar o CPF básico.

### Componente: `ConsultaExtrasButton.jsx`

```jsx
import React, { useState } from 'react';
import {
  Button,
  Box,
  Chip,
  CircularProgress,
  Tooltip,
  Alert,
  Collapse,
  Typography,
  List,
  ListItem,
  ListItemIcon,
  ListItemText
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import AgricultureIcon from '@mui/icons-material/Agriculture';  // CAEPF
import StorefrontIcon from '@mui/icons-material/Storefront';    // MEI
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import CancelIcon from '@mui/icons-material/Cancel';
import CachedIcon from '@mui/icons-material/Cached';

export default function ConsultaExtrasButton({ cpf, onResultado }) {
  const [loading, setLoading] = useState(false);
  const [resultado, setResultado] = useState(null);
  const [erro, setErro] = useState(null);
  const [expandido, setExpandido] = useState(false);

  const handleConsultar = async () => {
    if (!cpf) return;
    
    setLoading(true);
    setErro(null);
    
    try {
      const response = await fetch(`/api/consulta-extra/${cpf}`);
      if (!response.ok) throw new Error('Erro na consulta');
      
      const data = await response.json();
      setResultado(data);
      onResultado?.(data);
      
    } catch (error) {
      setErro(error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleForcarReconsulta = async () => {
    if (!cpf) return;
    setLoading(true);
    setErro(null);
    
    try {
      const response = await fetch(`/api/consulta-extra/${cpf}?force=true`);
      if (!response.ok) throw new Error('Erro na consulta');
      
      const data = await response.json();
      setResultado(data);
      onResultado?.(data);
      
    } catch (error) {
      setErro(error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ mt: 2 }}>
      {/* Botão principal */}
      <Button
        variant="outlined"
        color="secondary"
        onClick={handleConsultar}
        disabled={!cpf || loading}
        startIcon={loading ? <CircularProgress size={20} /> : <SearchIcon />}
      >
        Consultar CAEPF / MEI
      </Button>

      {/* Erro */}
      {erro && (
        <Alert severity="error" sx={{ mt: 1 }}>
          {erro}
        </Alert>
      )}

      {/* Resultado */}
      {resultado && (
        <Box sx={{ mt: 2, p: 2, bgcolor: 'grey.100', borderRadius: 2 }}>
          {/* Cache indicator */}
          {resultado._from_cache && (
            <Chip
              icon={<CachedIcon />}
              label="Do cache"
              size="small"
              color="info"
              sx={{ mb: 1 }}
              onClick={handleForcarReconsulta}
            />
          )}

          {/* Chips resumo */}
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 1 }}>
            {/* CAEPF */}
            <Tooltip title={resultado.caepf?.tem_inscricao ? "Tem inscrição CAEPF ativa" : "Sem CAEPF"}>
              <Chip
                icon={resultado.caepf?.tem_inscricao ? <AgricultureIcon /> : <CancelIcon />}
                label={resultado.caepf?.tem_inscricao ? "CAEPF Ativo" : "Sem CAEPF"}
                color={resultado.caepf?.tem_inscricao ? "success" : "default"}
                size="small"
              />
            </Tooltip>

            {/* Simples/MEI */}
            <Tooltip title={
              resultado.simples_nacional?.optante_simei 
                ? "É MEI" 
                : resultado.simples_nacional?.optante_simples 
                  ? "Optante Simples Nacional"
                  : "Não é MEI nem Simples"
            }>
              <Chip
                icon={resultado.simples_nacional?.optante_simei || resultado.simples_nacional?.optante_simples 
                  ? <StorefrontIcon /> 
                  : <CancelIcon />}
                label={
                  resultado.simples_nacional?.optante_simei 
                    ? "MEI" 
                    : resultado.simples_nacional?.optante_simples 
                      ? "Simples" 
                      : "Não Simples"
                }
                color={
                  resultado.simples_nacional?.optante_simei 
                    ? "warning" 
                    : resultado.simples_nacional?.optante_simples 
                      ? "info" 
                      : "default"
                }
                size="small"
              />
            </Tooltip>
          </Box>

          {/* Botão expandir detalhes */}
          <Button size="small" onClick={() => setExpandido(!expandido)}>
            {expandido ? "Ocultar detalhes" : "Ver detalhes"}
          </Button>

          {/* Detalhes expandidos */}
          <Collapse in={expandido}>
            <Box sx={{ mt: 2 }}>
              {/* CAEPF detalhado */}
              {resultado.caepf?.inscricoes?.length > 0 && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2" color="success.main">
                    📋 CAEPF - Inscrições:
                  </Typography>
                  <List dense>
                    {resultado.caepf.inscricoes.map((insc, idx) => (
                      <ListItem key={idx}>
                        <ListItemIcon>
                          <AgricultureIcon color="success" />
                        </ListItemIcon>
                        <ListItemText
                          primary={`${insc.numero} - ${insc.tipo}`}
                          secondary={`${insc.atividade_principal?.descricao || ''} | ${insc.endereco?.municipio}/${insc.endereco?.uf}`}
                        />
                      </ListItem>
                    ))}
                  </List>
                </Box>
              )}

              {/* Simples detalhado */}
              {resultado.simples_nacional?.tem_cnpj_vinculado && (
                <Box>
                  <Typography variant="subtitle2" color="warning.main">
                    🏪 Simples Nacional:
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemText
                        primary={resultado.simples_nacional.razao_social}
                        secondary={`CNPJ: ${resultado.simples_nacional.cnpj}`}
                      />
                    </ListItem>
                    {resultado.simples_nacional.optante_simei && (
                      <ListItem>
                        <ListItemIcon><CheckCircleIcon color="warning" /></ListItemIcon>
                        <ListItemText primary="MEI" secondary={`Desde: ${resultado.simples_nacional.data_opcao_simei}`} />
                      </ListItem>
                    )}
                  </List>
                </Box>
              )}
            </Box>
          </Collapse>
        </Box>
      )}
    </Box>
  );
}
```

---

## 📋 CHECKLIST DE IMPLEMENTAÇÃO

### Dia 1: Backend - Estrutura
- [ ] Criar `models/cpf_consulta_extra.py`
- [ ] Criar `services/caepf_simples_service.py`
- [ ] Criar `routes/consulta_extra.py`
- [ ] Registrar rotas no `main.py`
- [ ] Criar índice no MongoDB

### Dia 2: Backend - Mock e Testes
- [ ] Criar mock das APIs para desenvolvimento
- [ ] Testar endpoint com mock
- [ ] Verificar cache funcionando

### Dia 3: Frontend
- [ ] Criar `ConsultaExtrasButton.jsx`
- [ ] Integrar na tela de funcionário
- [ ] Testar fluxo completo com mock

### Dia 4: Integração Real SERPRO
- [ ] Configurar credenciais BCadastros no `.env`
- [ ] Testar API CAEPF real
- [ ] Testar API Simples Nacional real
- [ ] Ajustar tratamento de erros

### Dia 5: Testes e Deploy
- [ ] Testes E2E
- [ ] Documentação
- [ ] Deploy

---

## 🔐 VARIÁVEIS DE AMBIENTE

Adicionar no `.env`:

```env
# SERPRO BCadastros (CAEPF e Simples)
# Usar as mesmas credenciais do CPF se tiver pacote completo
# Ou contratar separado na Loja SERPRO
SERPRO_CONSUMER_KEY=seu_consumer_key
SERPRO_CONSUMER_SECRET=seu_consumer_secret
```

---

## 📊 FLUXO DO USUÁRIO

```
┌─────────────────────────────────────────────────────────┐
│  Tela de Cadastro de Funcionário                        │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  CPF: [123.456.789-01] [🔍 Buscar CPF]                 │
│                                                         │
│  Nome: JOÃO DA SILVA (preenchido automaticamente)       │
│                                                         │
│  [🔍 Consultar CAEPF / MEI]  ← NOVO BOTÃO              │
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │ ✅ CAEPF Ativo    ⚠️ MEI    (do cache)          │   │
│  │                                                  │   │
│  │ [Ver detalhes]                                   │   │
│  │                                                  │   │
│  │ 📋 CAEPF - Inscrições:                          │   │
│  │   • 12345678901234 - PRODUTOR_RURAL             │   │
│  │     Cultivo de arroz | CAMPINAS/SP              │   │
│  │                                                  │   │
│  │ 🏪 Simples Nacional:                            │   │
│  │   JOAO DA SILVA MEI                             │   │
│  │   CNPJ: 12345678000199                          │   │
│  │   ✅ MEI desde: 2022-01-01                      │   │
│  └─────────────────────────────────────────────────┘   │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 🔗 PRÓXIMO: PLANO 2 - DataJud

Após completar este plano, o **Plano 2** vai adicionar:
- Consulta de processos trabalhistas por **número do processo** (`nrProcTrab`)
- Integração com API DataJud/CNJ
- Exibição de detalhes do processo no S-2500

---

*Plano 1 criado em 24/01/2026 - Foco: CAEPF + Simples Nacional*
