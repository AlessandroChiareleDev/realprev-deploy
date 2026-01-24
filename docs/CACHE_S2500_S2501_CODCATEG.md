# 🗂️ Cache S-2500 → S-2501 (codCateg e outros dados)

Este documento explica como o sistema de cache compartilha dados entre os eventos S-2500 e S-2501.

---

## 📋 Visão Geral

O **S-2500** (Processo Trabalhista) coleta informações detalhadas sobre trabalhadores, contratos e processos judiciais. O **S-2501** (Tributos Decorrentes de Processo Trabalhista) precisa de alguns desses dados, especialmente o **codCateg** (Código de Categoria).

Para evitar que o usuário digite tudo de novo, criamos um **sistema de cache** no MongoDB que:

1. **Salva automaticamente** quando o S-2500 é preenchido
2. **Disponibiliza via API** para o S-2501 consultar
3. **Expira em 90 dias** (configurável)

---

## 🔄 Fluxo do Cache

```
┌─────────────────────────────────────────────────────────────────────┐
│                     FLUXO DO CACHE                                   │
│                                                                      │
│   S-2500 (Processo Trabalhista)                                      │
│   ┌─────────────────────────────┐                                    │
│   │ Step 5 - Dados do Contrato  │                                    │
│   │  - codCateg: 101            │──┐                                 │
│   │  - tpContr: 1               │  │                                 │
│   │  - matricula: 12345         │  │                                 │
│   │  - dtInicio: 2024-01-01     │  │                                 │
│   └─────────────────────────────┘  │                                 │
│                                    │ SALVA                           │
│                                    ▼                                 │
│   MongoDB: s2500_worker_cache                                        │
│   ┌─────────────────────────────┐                                    │
│   │ {                           │                                    │
│   │   cpf: "12345678901",       │                                    │
│   │   company_id: 1,            │                                    │
│   │   codCateg: "101",     🎯   │                                    │
│   │   tpContr: "1",             │                                    │
│   │   matricula: "12345",       │                                    │
│   │   dtInicio: "2024-01-01",   │                                    │
│   │   nmTrab: "João Silva",     │                                    │
│   │   nrProcTrab: "0001234",    │                                    │
│   │   expires_at: +90 dias      │                                    │
│   │ }                           │                                    │
│   └─────────────────────────────┘                                    │
│                                    │                                 │
│                                    │ BUSCA                           │
│                                    ▼                                 │
│   S-2501 (Tributos)                                                  │
│   ┌─────────────────────────────┐                                    │
│   │ Auto-preenche codCateg! 🎯  │                                    │
│   └─────────────────────────────┘                                    │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📡 Endpoints da API

### 1. Buscar Cache por CPF (PRINCIPAL)

```http
GET /api/s2500/cache/{cpf}?company_id=1
Authorization: Bearer {token}
```

**Parâmetros:**
| Parâmetro | Tipo | Obrigatório | Descrição |
|-----------|------|-------------|-----------|
| `cpf` | path | ✅ | CPF do trabalhador (11 dígitos) |
| `company_id` | query | ❌ | ID da empresa (filtra por empresa) |

**Resposta de Sucesso (encontrou cache):**
```json
{
  "found": true,
  "data": {
    "cpf": "12345678901",
    "company_id": 1,
    "codCateg": "101",
    "tpContr": "1",
    "indContr": "S",
    "matricula": "12345",
    "dtInicio": "2024-01-01",
    "nmTrab": "João da Silva",
    "dtNascto": "1990-05-15",
    "nrProcTrab": "0001234-56.2024.5.01.0001",
    "tpTrib": "1",
    "origem": "1",
    "nrInscEmpregador": "12345678000199",
    "source": "S-2500",
    "cached_at": "2026-01-24T20:00:00",
    "expires_at": "2026-04-24T20:00:00",
    "draft_id": "678abc123def456..."
  }
}
```

**Resposta Quando Não Encontra:**
```json
{
  "found": false,
  "message": "Nenhum cache encontrado para CPF 123***"
}
```

---

### 2. Listar Todos Trabalhadores em Cache

```http
GET /api/s2500/cache?company_id=1&limit=50
Authorization: Bearer {token}
```

**Parâmetros:**
| Parâmetro | Tipo | Obrigatório | Descrição |
|-----------|------|-------------|-----------|
| `company_id` | query | ❌ | Filtra por empresa |
| `limit` | query | ❌ | Máximo de resultados (default: 50) |

**Resposta:**
```json
{
  "workers": [
    {
      "cpf": "12345678901",
      "nmTrab": "João da Silva",
      "codCateg": "101",
      "nrProcTrab": "0001234-56.2024.5.01.0001",
      "cached_at": "2026-01-24T20:00:00"
    },
    {
      "cpf": "98765432100",
      "nmTrab": "Maria Santos",
      "codCateg": "102",
      "nrProcTrab": "0005678-90.2024.5.01.0002",
      "cached_at": "2026-01-23T15:30:00"
    }
  ],
  "total": 2,
  "company_id": 1
}
```

---

### 3. Deletar Cache de um Trabalhador

```http
DELETE /api/s2500/cache/{cpf}?company_id=1
Authorization: Bearer {token}
```

**Resposta:**
```json
{
  "success": true,
  "deleted_count": 1
}
```

---

## 💻 Como Usar no Frontend S-2501

### Criar um Service

```javascript
// src/services/s2500CacheService.js

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

/**
 * Busca dados do trabalhador em cache do S-2500
 * @param {string} cpf - CPF do trabalhador (11 dígitos)
 * @param {number} companyId - ID da empresa
 * @returns {Object|null} Dados do cache ou null
 */
export async function getWorkerCache(cpf, companyId) {
  const token = localStorage.getItem('access_token');
  
  // Limpar CPF (remover pontos e traços)
  const cpfClean = cpf.replace(/\D/g, '');
  
  if (cpfClean.length !== 11) {
    return null;
  }
  
  try {
    const url = new URL(`${API_URL}/api/s2500/cache/${cpfClean}`);
    if (companyId) {
      url.searchParams.append('company_id', companyId);
    }
    
    const response = await fetch(url, {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    });
    
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    
    const data = await response.json();
    
    if (data.found) {
      return data.data;
    }
    
    return null;
  } catch (error) {
    console.error('Erro ao buscar cache S-2500:', error);
    return null;
  }
}

/**
 * Lista todos trabalhadores em cache de uma empresa
 * @param {number} companyId - ID da empresa
 * @param {number} limit - Máximo de resultados
 * @returns {Array} Lista de trabalhadores
 */
export async function listWorkerCache(companyId, limit = 50) {
  const token = localStorage.getItem('access_token');
  
  try {
    const url = new URL(`${API_URL}/api/s2500/cache`);
    if (companyId) url.searchParams.append('company_id', companyId);
    url.searchParams.append('limit', limit);
    
    const response = await fetch(url, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });
    
    const data = await response.json();
    return data.workers || [];
  } catch (error) {
    console.error('Erro ao listar cache S-2500:', error);
    return [];
  }
}
```

---

### Usar no Componente S-2501

```jsx
// src/components/s2501/FormularioTributos.jsx

import React, { useState, useEffect } from 'react';
import { getWorkerCache } from '../../services/s2500CacheService';

export default function FormularioTributos({ companyId }) {
  const [formData, setFormData] = useState({
    cpf: '',
    nmTrab: '',
    codCateg: '',      // 🎯 Vem do cache S-2500!
    nrProcTrab: '',
    // ... outros campos
  });
  
  const [cacheLoaded, setCacheLoaded] = useState(false);
  
  // Buscar cache quando CPF mudar
  const handleCpfChange = async (e) => {
    const cpf = e.target.value;
    setFormData(prev => ({ ...prev, cpf }));
    
    // Se CPF tem 11 dígitos, buscar cache
    const cpfClean = cpf.replace(/\D/g, '');
    if (cpfClean.length === 11 && companyId) {
      const cache = await getWorkerCache(cpfClean, companyId);
      
      if (cache) {
        // 🎯 AUTO-PREENCHER COM DADOS DO S-2500!
        setFormData(prev => ({
          ...prev,
          nmTrab: cache.nmTrab || prev.nmTrab,
          codCateg: cache.codCateg || prev.codCateg,   // 🎯 PRINCIPAL!
          nrProcTrab: cache.nrProcTrab || prev.nrProcTrab,
          tpContr: cache.tpContr || prev.tpContr,
          matricula: cache.matricula || prev.matricula,
        }));
        
        setCacheLoaded(true);
        
        // Mostrar mensagem pro usuário
        alert('✅ Dados importados do S-2500!');
      }
    }
  };
  
  return (
    <form>
      <div className="form-group">
        <label>CPF do Trabalhador</label>
        <input
          type="text"
          name="cpf"
          value={formData.cpf}
          onChange={handleCpfChange}
          placeholder="000.000.000-00"
        />
      </div>
      
      <div className="form-group">
        <label>Nome do Trabalhador</label>
        <input
          type="text"
          name="nmTrab"
          value={formData.nmTrab}
          onChange={(e) => setFormData(prev => ({ ...prev, nmTrab: e.target.value }))}
          disabled={cacheLoaded}  // Desabilita se veio do cache
        />
      </div>
      
      <div className="form-group">
        <label>
          Código da Categoria 
          {cacheLoaded && <span className="badge">📥 S-2500</span>}
        </label>
        <input
          type="text"
          name="codCateg"
          value={formData.codCateg}
          onChange={(e) => setFormData(prev => ({ ...prev, codCateg: e.target.value }))}
          placeholder="Ex: 101"
        />
        {cacheLoaded && (
          <small className="text-success">
            ✓ Valor importado automaticamente do S-2500
          </small>
        )}
      </div>
      
      {/* ... outros campos */}
    </form>
  );
}
```

---

## 📊 Estrutura do Cache no MongoDB

**Collection:** `s2500_worker_cache`

```javascript
{
  "_id": ObjectId("..."),
  
  // === CHAVES (identificam o registro) ===
  "cpf": "12345678901",           // CPF do trabalhador
  "company_id": 1,                // ID da empresa
  
  // === DADOS DO CONTRATO (Step 5 do S-2500) ===
  "codCateg": "101",              // 🎯 Código da Categoria (PRINCIPAL!)
  "tpContr": "1",                 // Tipo de Contrato
  "indContr": "S",                // Indicador de Contrato
  "matricula": "12345",           // Matrícula
  "dtInicio": "2024-01-01",       // Data de Início
  
  // === DADOS DO TRABALHADOR (Step 4) ===
  "nmTrab": "João da Silva",      // Nome
  "dtNascto": "1990-05-15",       // Data de Nascimento
  
  // === DADOS DO PROCESSO (Step 3) ===
  "nrProcTrab": "0001234-56.2024.5.01.0001",  // Número do Processo
  "tpTrib": "1",                  // Tipo de Tributo
  "origem": "1",                  // Origem do Processo
  
  // === DADOS DO EMPREGADOR (Step 2) ===
  "nrInscEmpregador": "12345678000199",  // CNPJ do Empregador
  
  // === METADADOS ===
  "source": "S-2500",             // Origem dos dados
  "draft_id": "678abc123...",     // ID do rascunho original
  "cached_at": ISODate("2026-01-24T20:00:00Z"),
  "expires_at": ISODate("2026-04-24T20:00:00Z"),  // +90 dias
  "cached_by": "Xande"            // Usuário que salvou
}
```

---

## 🎯 Campos Disponíveis no Cache

| Campo | Tipo | Descrição | Uso no S-2501 |
|-------|------|-----------|---------------|
| `codCateg` | string | **Código da Categoria** | 🎯 PRINCIPAL |
| `tpContr` | string | Tipo de Contrato | Sim |
| `indContr` | string | Indicador de Contrato | Sim |
| `matricula` | string | Matrícula do Trabalhador | Sim |
| `dtInicio` | string | Data de Início do Contrato | Sim |
| `nmTrab` | string | Nome do Trabalhador | Sim |
| `dtNascto` | string | Data de Nascimento | Opcional |
| `nrProcTrab` | string | Número do Processo | Sim |
| `tpTrib` | string | Tipo de Tributo | Sim |
| `origem` | string | Origem do Processo | Opcional |
| `nrInscEmpregador` | string | CNPJ do Empregador | Opcional |

---

## ⚙️ Quando o Cache é Atualizado?

1. **Quando o rascunho S-2500 é salvo** (`POST /api/s2500/draft`)
   - Automaticamente extrai os dados e salva no cache
   - Usa `upsert` (atualiza se existe, cria se não)

2. **Chave única:** `cpf + company_id`
   - Mesmo trabalhador pode ter dados diferentes em empresas diferentes
   - Último salvamento sobrescreve o anterior

3. **Expiração:** 90 dias após o `cached_at`

---

## 🔧 Código do Backend (Referência)

O cache é salvo em `python-backend/main.py` no endpoint `POST /api/s2500/draft`:

```python
# Linha ~2430 do main.py

# ========================================
# ATUALIZAR CACHE S-2500 → S-2501
# Compartilha codCateg e outros dados com S-2501
# ========================================
if cpf_trab and company_id:
    try:
        cache_collection = mongo_db[Collections.S2500_WORKER_CACHE]
        
        # Extrair dados do formulário para cache
        info_contr = form_data.get("infoContr", {})
        ide_trab = form_data.get("ideTrab", {})
        
        cache_doc = {
            "cpf": cpf_trab,
            "company_id": company_id,
            "codCateg": info_contr.get("codCateg", ""),  # 🎯
            "tpContr": info_contr.get("tpContr", ""),
            # ... outros campos
            "cached_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(days=90),
        }
        
        # Upsert: atualiza se existe, cria se não existe
        cache_collection.update_one(
            {"cpf": cpf_trab, "company_id": company_id},
            {"$set": cache_doc},
            upsert=True
        )
    except Exception as cache_err:
        logging.warning(f"Erro ao atualizar cache: {cache_err}")
```

---

## 📝 Testando a API

### Via curl
```bash
# Buscar cache de um CPF
curl -X GET "http://localhost:8001/api/s2500/cache/12345678901?company_id=1" \
  -H "Authorization: Bearer SEU_TOKEN"

# Listar todos em cache
curl -X GET "http://localhost:8001/api/s2500/cache?company_id=1" \
  -H "Authorization: Bearer SEU_TOKEN"
```

### Via PowerShell
```powershell
# Obter token
$token = (Invoke-RestMethod -Uri "http://localhost:8001/token" `
  -Method POST -Body @{username="Xande";password="1234"}).access_token

# Buscar cache
Invoke-RestMethod -Uri "http://localhost:8001/api/s2500/cache/12345678901?company_id=1" `
  -Headers @{Authorization="Bearer $token"}
```

### Via Swagger UI
Acesse: http://localhost:8001/docs

---

## ⚠️ Observações Importantes

1. **Cache pode estar vazio** - O cache só é populado quando alguém preenche e salva um S-2500

2. **Dados podem estar desatualizados** - Se o S-2500 for editado depois, o cache é atualizado. Mas se for deletado, o cache permanece até expirar

3. **Sempre ofereça edição** - Mesmo que o campo venha preenchido do cache, permita que o usuário edite se necessário

4. **Validação continua necessária** - Os dados do cache são um "ponto de partida", mas o S-2501 deve validar os campos conforme suas próprias regras

---

## 📚 Arquivos Relacionados

| Arquivo | Descrição |
|---------|-----------|
| `python-backend/main.py` | Endpoints da API (linhas ~2420-2720) |
| `python-backend/mongodb_config.py` | Configuração MongoDB e nome das collections |
| `docs/CAMPOS_COMPARTILHADOS_S2500_S2501.md` | Mapeamento de campos entre eventos |

---

*Documento criado em 24/01/2026 - Sistema eSocial S-2500/S-2501*
