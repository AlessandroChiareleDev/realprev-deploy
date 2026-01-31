# 📋 Escopo Técnico - Integração S-2500 → S-2501

> **Data de Criação**: 29 de Janeiro de 2026  
> **Versão**: 1.0  
> **Status**: 🟡 Em Planejamento  
> **Prioridade**: 🔴 ALTA

---

## 📊 Índice

1. [Análise do Fluxo Atual](#-análise-do-fluxo-atual)
2. [Arquitetura da Solução](#-arquitetura-da-solução)
3. [Componentes a Desenvolver](#-componentes-a-desenvolver)
4. [Modelo de Dados](#-modelo-de-dados)
5. [Fluxos Detalhados](#-fluxos-detalhados)
6. [Tarefas e Estimativas](#-tarefas-e-estimativas)
7. [Casos de Uso](#-casos-de-uso)
8. [Dependências e Riscos](#-dependências-e-riscos)
9. [Cronograma Sugerido](#-cronograma-sugerido)

---

## 🔍 Análise do Fluxo Atual

### Fluxo Desejado

```mermaid
stateDiagram-v2
    [*] --> Login
    Login --> VerificarPendencias
    VerificarPendencias --> S2500_Wizard : Sem pendências
    VerificarPendencias --> S2500_Pendente : Com pendências S-2500
    VerificarPendencias --> S2501_Wizard : Pendência S-2501
    
    S2500_Wizard --> S2500_Step7 : Preenche 8 steps
    S2500_Step7 --> S2500_XMLGerado : Gera XML
    S2500_XMLGerado --> S2500_Enviando : Envia para eSocial
    
    S2500_Enviando --> S2500_Aceito : Sucesso
    S2500_Enviando --> S2500_Rejeitado : Erro/Rejeição
    
    S2500_Aceito --> S2501_Redirect : Redireciona automático
    S2500_Rejeitado --> S2500_Correcao : Mostra erros
    S2500_Correcao --> S2500_Wizard : Corrige dados
    
    S2501_Redirect --> S2501_Wizard : Campos pré-preenchidos
    S2501_Wizard --> S2501_Completo : Preenche campos faltantes
    S2501_Completo --> S2501_VerificaS2500 : Tenta gerar XML
    
    S2501_VerificaS2500 --> S2501_Bloqueado : S-2500 rejeitado
    S2501_VerificaS2500 --> S2501_XMLGerado : S-2500 aceito
    
    S2501_Bloqueado --> S2500_Wizard : Volta para corrigir
    S2501_XMLGerado --> S2501_Enviando : Envia para eSocial
    S2501_Enviando --> [*] : Concluído
```

### Pontos-Chave Identificados

1. **Redirecionamento Automático**: S-2500 → S-2501 sempre acontece
2. **Validação Cruzada**: S-2501 depende do status de S-2500
3. **Persistência de Estado**: Sistema lembra onde o usuário parou
4. **Pré-preenchimento**: Dados de S-2500 migram para S-2501
5. **Bloqueio Condicional**: XML S-2501 só gera se S-2500 aceito

---

## 🏗️ Arquitetura da Solução

### Camadas da Aplicação

```
┌─────────────────────────────────────────────────────┐
│             FRONTEND (React)                         │
├─────────────────────────────────────────────────────┤
│  • RouterGuard (verifica pendências)                │
│  • WizardS2500 (8 steps)                            │
│  • WizardS2501 (steps adaptados)                    │
│  • StatusChecker (polling WebService)               │
│  • DataMigrator (S2500 → S2501)                     │
└─────────────────────────────────────────────────────┘
                        ↓ API REST
┌─────────────────────────────────────────────────────┐
│            BACKEND (FastAPI)                         │
├─────────────────────────────────────────────────────┤
│  • PendencyService (busca pendências)               │
│  • S2500Service (CRUD + envio)                      │
│  • S2501Service (CRUD + envio)                      │
│  • DataMigrationService (mapeia campos)             │
│  • WebServiceRepository (logs envios)               │
└─────────────────────────────────────────────────────┘
                        ↓ MongoDB
┌─────────────────────────────────────────────────────┐
│              DATABASE (MongoDB)                      │
├─────────────────────────────────────────────────────┤
│  • s2500_registros                                  │
│  • s2501_registros                                  │
│  • webservice_s2500 (logs envio)                    │
│  • webservice_s2501 (logs envio)                    │
│  • user_sessions (estado do usuário)               │
└─────────────────────────────────────────────────────┘
```

---

## 🧩 Componentes a Desenvolver

### 1. Backend (FastAPI)

#### 1.1. Novos Endpoints

```python
# routes/pendency_routes.py
GET  /api/pendency/check                # Verifica pendências do usuário
GET  /api/pendency/s2500/{user_id}      # Pendências S-2500
GET  /api/pendency/s2501/{user_id}      # Pendências S-2501

# routes/s2500_routes.py (novos)
GET  /api/s2500/status/{id}             # Status do envio
POST /api/s2500/migrate-to-s2501/{id}   # Prepara dados para S-2501

# routes/s2501_routes.py (novos)
POST /api/s2501/check-s2500-status      # Valida se S-2500 foi aceito
GET  /api/s2501/prefill/{s2500_id}      # Campos pré-preenchidos

# routes/webservice_routes.py
GET  /api/webservice/s2500/logs/{id}    # Logs de envio S-2500
GET  /api/webservice/s2501/logs/{id}    # Logs de envio S-2501
```

#### 1.2. Novos Serviços

**`services/pendency_service.py`**
```python
class PendencyService:
    async def check_user_pendencies(self, user_id: str) -> Dict:
        """
        Verifica pendências de S-2500 e S-2501
        Retorna: {
            "has_pendency": bool,
            "type": "s2500" | "s2501" | None,
            "registro_id": str,
            "status": str,
            "mensagem_retorno": str
        }
        """
        
    async def get_s2500_pendencies(self, user_id: str) -> List:
        """Retorna lista de S-2500 com status != 'aceito'"""
        
    async def get_s2501_pendencies(self, user_id: str) -> List:
        """Retorna lista de S-2501 não finalizados"""
```

**`services/data_migration_service.py`**
```python
class DataMigrationService:
    async def migrate_s2500_to_s2501(self, s2500_id: str) -> Dict:
        """
        Mapeia campos compartilhados S-2500 → S-2501
        
        Campos compartilhados:
        - indRetif (S-2500) → indRetif (S-2501)
        - tpAmb (S-2500) → tpAmb (S-2501)
        - procEmi (S-2500) → procEmi (S-2501)
        - verProc (S-2500) → verProc (S-2501)
        - nrProcTrab (S-2500.ideProc) → nrProcTrab (S-2501.ideProc)
        - cpfTrab (S-2500.ideTrab) → cpfTrab (S-2501.ideTrab)
        - dtNascto (S-2500.ideTrab) → dtNascto (S-2501.ideTrab)
        """
        
    def get_shared_fields_mapping(self) -> Dict:
        """Retorna mapeamento de campos"""
```

**`services/webservice_repository.py`**
```python
class WebServiceRepository:
    async def log_s2500_send(self, registro_id: str, response: Dict):
        """Salva log de envio S-2500"""
        
    async def log_s2501_send(self, registro_id: str, response: Dict):
        """Salva log de envio S-2501"""
        
    async def get_latest_s2500_status(self, registro_id: str) -> str:
        """Retorna último status conhecido de S-2500"""
        
    async def has_s2500_success(self, registro_id: str) -> bool:
        """Verifica se S-2500 foi aceito pelo eSocial"""
```

#### 1.3. Modelos de Dados

**`models/webservice_log.py`**
```python
from datetime import datetime
from typing import Optional, Dict
from pydantic import BaseModel, Field

class WebServiceLogS2500(BaseModel):
    id: Optional[str] = Field(default_factory=lambda: str(ObjectId()))
    registro_id: str
    user_id: str
    xml_enviado: str
    resposta_esocial: Dict
    status: str  # "aceito", "rejeitado", "pendente", "erro"
    mensagem_retorno: Optional[str] = None
    codigo_retorno: Optional[str] = None
    data_envio: datetime = Field(default_factory=datetime.utcnow)
    tentativa_numero: int = 1
    
class WebServiceLogS2501(BaseModel):
    # Mesma estrutura
    pass

class UserSession(BaseModel):
    user_id: str
    current_form: str  # "s2500" | "s2501"
    s2500_id: Optional[str] = None
    s2501_id: Optional[str] = None
    has_pendency: bool = False
    last_access: datetime = Field(default_factory=datetime.utcnow)
```

### 2. Frontend (React)

#### 2.1. Novos Componentes

**`components/router/PendencyGuard.jsx`**
```jsx
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const PendencyGuard = ({ children }) => {
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  
  useEffect(() => {
    checkPendencies();
  }, []);
  
  const checkPendencies = async () => {
    try {
      const response = await axios.get('/api/pendency/check');
      const { has_pendency, type, registro_id } = response.data;
      
      if (has_pendency) {
        if (type === 's2500') {
          navigate(`/s2500/edit/${registro_id}`);
        } else if (type === 's2501') {
          navigate(`/s2501/edit/${registro_id}`);
        }
      }
      setLoading(false);
    } catch (error) {
      console.error('Erro ao verificar pendências:', error);
      setLoading(false);
    }
  };
  
  if (loading) return <div>Verificando pendências...</div>;
  return children;
};
```

**`components/wizard/S2500SuccessRedirect.jsx`**
```jsx
import { useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import axios from 'axios';

const S2500SuccessRedirect = () => {
  const { s2500Id } = useParams();
  const navigate = useNavigate();
  
  useEffect(() => {
    redirectToS2501();
  }, [s2500Id]);
  
  const redirectToS2501 = async () => {
    try {
      // Migrar dados
      const response = await axios.post(
        `/api/s2500/migrate-to-s2501/${s2500Id}`
      );
      
      const { s2501_id, prefilled_data } = response.data;
      
      // Redirecionar com dados pré-preenchidos
      navigate(`/s2501/create/${s2501_id}`, {
        state: { prefilledData: prefilled_data }
      });
    } catch (error) {
      console.error('Erro ao migrar dados:', error);
    }
  };
  
  return (
    <div>
      <h3>Processando S-2500...</h3>
      <p>Redirecionando para S-2501...</p>
    </div>
  );
};
```

**`components/wizard/S2501BlockedModal.jsx`**
```jsx
import { Modal, Button } from '@mui/material';

const S2501BlockedModal = ({ open, s2500Status, onGoBack }) => {
  return (
    <Modal open={open}>
      <div className="modal-content">
        <h2>⚠️ S-2501 Bloqueado</h2>
        <p>
          O XML S-2501 não pode ser gerado pois o S-2500 foi rejeitado pelo eSocial.
        </p>
        <div className="status-info">
          <strong>Status S-2500:</strong> {s2500Status.status}
          <br />
          <strong>Mensagem:</strong> {s2500Status.mensagem_retorno}
        </div>
        <p>
          Por favor, retorne ao formulário S-2500, corrija os erros e envie novamente.
        </p>
        <Button onClick={onGoBack} variant="contained" color="primary">
          Voltar para S-2500
        </Button>
      </div>
    </Modal>
  );
};
```

#### 2.2. Hooks Customizados

**`hooks/usePendencyCheck.js`**
```javascript
import { useState, useEffect } from 'react';
import axios from 'axios';

export const usePendencyCheck = () => {
  const [pendency, setPendency] = useState(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    checkPendencies();
  }, []);
  
  const checkPendencies = async () => {
    try {
      const response = await axios.get('/api/pendency/check');
      setPendency(response.data);
    } catch (error) {
      console.error('Erro:', error);
    } finally {
      setLoading(false);
    }
  };
  
  return { pendency, loading, refresh: checkPendencies };
};
```

**`hooks/useS2500Status.js`**
```javascript
import { useState, useEffect } from 'react';
import axios from 'axios';

export const useS2500Status = (s2500Id) => {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    if (s2500Id) {
      checkStatus();
      // Polling a cada 30 segundos
      const interval = setInterval(checkStatus, 30000);
      return () => clearInterval(interval);
    }
  }, [s2500Id]);
  
  const checkStatus = async () => {
    try {
      const response = await axios.get(`/api/s2500/status/${s2500Id}`);
      setStatus(response.data);
    } catch (error) {
      console.error('Erro:', error);
    } finally {
      setLoading(false);
    }
  };
  
  return { status, loading, refresh: checkStatus };
};
```

#### 2.3. Rotas Atualizadas

**`src/App.jsx`**
```jsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import PendencyGuard from './components/router/PendencyGuard';
import S2500Wizard from './components/wizard/S2500Wizard';
import S2501Wizard from './components/wizard/S2501Wizard';
import S2500SuccessRedirect from './components/wizard/S2500SuccessRedirect';

function App() {
  return (
    <BrowserRouter>
      <PendencyGuard>
        <Routes>
          <Route path="/s2500/create" element={<S2500Wizard />} />
          <Route path="/s2500/edit/:id" element={<S2500Wizard />} />
          <Route 
            path="/s2500/success/:s2500Id" 
            element={<S2500SuccessRedirect />} 
          />
          
          <Route path="/s2501/create/:s2500Id" element={<S2501Wizard />} />
          <Route path="/s2501/edit/:id" element={<S2501Wizard />} />
        </Routes>
      </PendencyGuard>
    </BrowserRouter>
  );
}
```

---

## 🗄️ Modelo de Dados

### MongoDB Collections

#### Collection: `s2500_registros`
```json
{
  "_id": "ObjectId",
  "user_id": "string",
  "status": "rascunho|enviado|aceito|rejeitado",
  "data_criacao": "datetime",
  "data_envio": "datetime",
  "dados": {
    "indRetif": "1",
    "tpAmb": "2",
    "procEmi": "1",
    "verProc": "1.0",
    // ... demais campos do S-2500
  },
  "xml_gerado": "string",
  "ultima_mensagem_retorno": "string",
  "vinculado_s2501": "ObjectId|null"
}
```

#### Collection: `s2501_registros`
```json
{
  "_id": "ObjectId",
  "user_id": "string",
  "s2500_id": "ObjectId",
  "status": "rascunho|enviado|aceito|rejeitado",
  "bloqueado": false,
  "motivo_bloqueio": "string|null",
  "data_criacao": "datetime",
  "dados": {
    "indRetif": "1",  // Herdado de S-2500
    "tpAmb": "2",     // Herdado de S-2500
    "nrProcTrab": "...", // Herdado de S-2500
    // ... campos específicos S-2501
  }
}
```

#### Collection: `webservice_s2500`
```json
{
  "_id": "ObjectId",
  "registro_id": "ObjectId",
  "user_id": "string",
  "xml_enviado": "string",
  "resposta_esocial": {
    "protocolo": "string",
    "status": "aceito|rejeitado",
    "mensagem": "string",
    "codigo": "string"
  },
  "data_envio": "datetime",
  "tentativa_numero": 1
}
```

---

## 🔄 Fluxos Detalhados

### Fluxo 1: Login e Verificação de Pendências

```
1. Usuário faz login
2. PendencyGuard intercepta rota
3. Backend verifica pendências:
   - Query em webservice_s2500: status != "aceito"
   - Query em s2501_registros: status = "rascunho"
4. Se houver pendência S-2500:
   - Redireciona para /s2500/edit/{id}
   - Mostra mensagens de erro do último envio
5. Se houver pendência S-2501:
   - Redireciona para /s2501/edit/{id}
6. Se não houver pendências:
   - Renderiza página normal
```

### Fluxo 2: Envio S-2500 com Sucesso

```
1. Usuário completa 8 steps do wizard S-2500
2. Step 8: Gera XML
3. Envia para eSocial
4. Backend salva log em webservice_s2500
5. Aguarda resposta do eSocial (pode ser assíncrono)
6. Frontend faz polling (/api/s2500/status/{id})
7. Quando status = "aceito":
   - Atualiza s2500_registros.status = "aceito"
   - Redireciona para /s2500/success/{id}
8. S2500SuccessRedirect:
   - Chama /api/s2500/migrate-to-s2501/{id}
   - Backend cria registro em s2501_registros
   - Copia campos compartilhados
   - Retorna s2501_id + prefilled_data
9. Redireciona para /s2501/create/{s2501_id}
10. S2501Wizard renderiza com dados pré-preenchidos
```

### Fluxo 3: Envio S-2500 com Rejeição

```
1. Usuário completa 8 steps do wizard S-2500
2. Step 8: Gera XML
3. Envia para eSocial
4. Backend salva log em webservice_s2500
5. Resposta do eSocial: status = "rejeitado"
6. Backend atualiza:
   - s2500_registros.status = "rejeitado"
   - s2500_registros.ultima_mensagem_retorno = mensagem eSocial
7. Frontend detecta rejeição
8. AINDA ASSIM redireciona para S-2501 (regra de negócio)
9. S2501Wizard carrega dados pré-preenchidos
10. Usuário preenche campos faltantes
11. Ao tentar gerar XML S-2501:
    - Frontend chama /api/s2501/check-s2500-status
    - Backend verifica webservice_s2500
    - Retorna: { "blocked": true, "s2500_status": "rejeitado", "message": "..." }
12. Frontend mostra S2501BlockedModal
13. Usuário clica "Voltar para S-2500"
14. Redireciona para /s2500/edit/{s2500_id}
15. Wizard S-2500 mostra erros do envio anterior
```

### Fluxo 4: Correção S-2500 após Rejeição

```
1. Usuário está em /s2500/edit/{id}
2. Wizard carrega dados salvos
3. Mostra banner de erro com mensagem eSocial
4. Usuário corrige campos problemáticos
5. Gera novo XML
6. Envia novamente para eSocial
7. Backend:
   - Incrementa tentativa_numero em webservice_s2500
   - Salva novo log
8. Se aceito:
   - Atualiza status para "aceito"
   - Libera geração de XML S-2501
   - Redireciona para /s2501/edit/{s2501_id} (que já existe)
9. Usuário gera XML S-2501
10. Envia para eSocial
11. Processo finalizado
```

### Fluxo 5: Usuário Sai e Volta Depois

```
1. Usuário enviou S-2500 mas não finalizou S-2501
2. Fecha navegador
3. Volta depois e faz login
4. PendencyGuard intercepta
5. Backend verifica:
   - webservice_s2500: última entrada com status = "aceito"
   - s2501_registros: existe registro com status != "aceito"
6. Identifica pendência em S-2501
7. Redireciona automaticamente para /s2501/edit/{id}
8. Usuário continua de onde parou
```

---

## ✅ Tarefas e Estimativas

### Sprint 1: Infraestrutura Backend (5-7 dias)

| # | Tarefa | Complexidade | Estimativa |
|---|--------|--------------|------------|
| 1.1 | Criar `PendencyService` | Média | 4h |
| 1.2 | Criar `DataMigrationService` | Alta | 8h |
| 1.3 | Criar `WebServiceRepository` | Média | 6h |
| 1.4 | Implementar endpoints de pendência | Baixa | 3h |
| 1.5 | Implementar endpoints de migração | Média | 4h |
| 1.6 | Implementar endpoints WebService logs | Baixa | 2h |
| 1.7 | Criar modelos MongoDB | Baixa | 2h |
| 1.8 | Escrever testes unitários backend | Alta | 8h |
| **TOTAL** | | | **37h (~5 dias)** |

### Sprint 2: Frontend - Componentes Base (5-7 dias)

| # | Tarefa | Complexidade | Estimativa |
|---|--------|--------------|------------|
| 2.1 | Criar `PendencyGuard` | Média | 4h |
| 2.2 | Criar `S2500SuccessRedirect` | Média | 3h |
| 2.3 | Criar `S2501BlockedModal` | Baixa | 2h |
| 2.4 | Criar hook `usePendencyCheck` | Média | 3h |
| 2.5 | Criar hook `useS2500Status` | Média | 3h |
| 2.6 | Atualizar rotas em `App.jsx` | Baixa | 2h |
| 2.7 | Criar contexto de estado compartilhado | Média | 4h |
| 2.8 | Escrever testes unitários frontend | Alta | 8h |
| **TOTAL** | | | **29h (~4 dias)** |

### Sprint 3: Integração S-2500 (3-5 dias)

| # | Tarefa | Complexidade | Estimativa |
|---|--------|--------------|------------|
| 3.1 | Adaptar Step8 para salvar em WebService | Média | 4h |
| 3.2 | Implementar polling de status | Média | 3h |
| 3.3 | Implementar redirecionamento automático | Baixa | 2h |
| 3.4 | Implementar banner de erro S-2500 | Baixa | 2h |
| 3.5 | Testar fluxo de sucesso completo | Alta | 4h |
| 3.6 | Testar fluxo de rejeição completo | Alta | 4h |
| **TOTAL** | | | **19h (~3 dias)** |

### Sprint 4: Integração S-2501 (5-7 dias)

| # | Tarefa | Complexidade | Estimativa |
|---|--------|--------------|------------|
| 4.1 | Criar wizard S-2501 base | Alta | 8h |
| 4.2 | Implementar pré-preenchimento de campos | Média | 6h |
| 4.3 | Implementar validação de S-2500 | Média | 4h |
| 4.4 | Implementar bloqueio condicional | Média | 4h |
| 4.5 | Implementar geração XML S-2501 | Alta | 6h |
| 4.6 | Testar fluxo completo S-2501 | Alta | 6h |
| **TOTAL** | | | **34h (~5 dias)** |

### Sprint 5: Testes E2E e Ajustes (5-7 dias)

| # | Tarefa | Complexidade | Estimativa |
|---|--------|--------------|------------|
| 5.1 | Escrever testes E2E Playwright - Fluxo sucesso | Alta | 8h |
| 5.2 | Escrever testes E2E - Fluxo rejeição | Alta | 8h |
| 5.3 | Escrever testes E2E - Pendências | Média | 6h |
| 5.4 | Corrigir bugs encontrados | Alta | 8h |
| 5.5 | Otimizar performance | Média | 4h |
| 5.6 | Documentação técnica | Baixa | 3h |
| **TOTAL** | | | **37h (~5 dias)** |

### ⏱️ Estimativa Total: **156 horas (~20 dias úteis)**

---

## 🎯 Casos de Uso

### UC-01: Primeiro Acesso (Sem Pendências)

**Ator**: Usuário  
**Pré-condições**: Usuário autenticado, sem registros pendentes  
**Fluxo Principal**:
1. Usuário acessa sistema
2. PendencyGuard verifica pendências
3. Nenhuma pendência encontrada
4. Sistema renderiza tela inicial/dashboard
5. Usuário pode escolher criar S-2500 ou S-2501

**Pós-condições**: Sistema exibe opções normais

### UC-02: Envio S-2500 com Sucesso → S-2501

**Ator**: Usuário  
**Pré-condições**: Usuário em S-2500 Step 8  
**Fluxo Principal**:
1. Usuário clica "Gerar XML"
2. Sistema gera XML S-2500
3. Sistema envia para eSocial
4. Sistema mostra "Aguardando resposta..."
5. eSocial retorna sucesso
6. Sistema salva status "aceito"
7. Sistema redireciona para S-2501
8. S-2501 carrega com campos pré-preenchidos
9. Usuário preenche campos adicionais
10. Usuário gera XML S-2501
11. Sistema verifica S-2500 (aceito ✓)
12. Sistema permite geração de XML
13. Usuário envia S-2501
14. Processo concluído

**Pós-condições**: Ambos eventos enviados com sucesso

### UC-03: Envio S-2500 com Rejeição → Bloqueio S-2501

**Ator**: Usuário  
**Pré-condições**: Usuário em S-2500 Step 8  
**Fluxo Principal**:
1. Usuário clica "Gerar XML"
2. Sistema gera XML S-2500
3. Sistema envia para eSocial
4. eSocial retorna rejeição com erros
5. Sistema salva status "rejeitado"
6. Sistema AINDA redireciona para S-2501 (regra)
7. S-2501 carrega com campos pré-preenchidos
8. Usuário preenche campos adicionais
9. Usuário tenta gerar XML S-2501
10. Sistema verifica S-2500 (rejeitado ✗)
11. Sistema mostra modal de bloqueio
12. Usuário clica "Voltar para S-2500"
13. Sistema redireciona para S-2500
14. S-2500 mostra erros do eSocial
15. Usuário corrige erros
16. Usuário reenvia S-2500
17. eSocial aceita
18. Sistema libera S-2501
19. Usuário retorna para S-2501
20. Gera e envia XML S-2501

**Pós-condições**: Ambos eventos enviados após correção

### UC-04: Login com Pendência S-2500

**Ator**: Usuário  
**Pré-condições**: Existe S-2500 rejeitado no sistema  
**Fluxo Principal**:
1. Usuário faz login
2. PendencyGuard detecta S-2500 pendente
3. Sistema redireciona automaticamente para S-2500
4. Wizard carrega dados salvos
5. Sistema mostra banner com erros
6. Usuário corrige e reenvia

**Pós-condições**: Usuário resolve pendência

### UC-05: Login com Pendência S-2501

**Ator**: Usuário  
**Pré-condições**: S-2500 aceito, S-2501 não finalizado  
**Fluxo Principal**:
1. Usuário faz login
2. PendencyGuard detecta S-2501 pendente
3. Sistema redireciona automaticamente para S-2501
4. Wizard carrega dados salvos
5. Usuário continua preenchimento
6. Usuário finaliza e envia

**Pós-condições**: S-2501 enviado

---

## ⚠️ Dependências e Riscos

### Dependências Técnicas

| Dependência | Status | Risco |
|-------------|--------|-------|
| MongoDB instalado e rodando | ✅ OK | 🟢 Baixo |
| FastAPI e uvicorn configurados | ✅ OK | 🟢 Baixo |
| React Router v7+ | ✅ OK | 🟢 Baixo |
| Wizard S-2500 completo | ⚠️ Verificar | 🟡 Médio |
| Integração eSocial (SERPRO) | ⚠️ Testar | 🔴 Alto |
| Assinatura Digital XML | ⚠️ Validar | 🟡 Médio |

### Riscos Identificados

| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| Atraso na resposta do eSocial | Alta | Alto | Implementar timeout e retry |
| Perda de dados ao redirecionar | Média | Alto | Salvar tudo no backend primeiro |
| Polling sobrecarregar servidor | Média | Médio | Limitar frequência (30s) |
| Usuário fechar navegador no meio | Alta | Médio | Salvar estado a cada step |
| Campos compartilhados incorretos | Baixa | Alto | Validar contra XSD |
| Concorrência (múltiplos envios) | Baixa | Médio | Implementar locks |

---

## 📅 Cronograma Sugerido

### Semana 1-2: Infraestrutura
- ✅ Sprint 1: Backend (5 dias)
- ✅ Sprint 2: Frontend Base (5 dias)

### Semana 3: S-2500
- ✅ Sprint 3: Integração S-2500 (3 dias)
- 🔄 Testes de integração (2 dias)

### Semana 4: S-2501
- ✅ Sprint 4: Integração S-2501 (5 dias)

### Semana 5: Testes e Entrega
- ✅ Sprint 5: Testes E2E (5 dias)
- 📝 Documentação final (1 dia)
- 🚀 Deploy e homologação (1 dia)

---

## 🔄 Próximos Passos Imediatos

### Fase 1: Validação e Preparação (AGORA)

1. **Revisar Wizard S-2500 Existente**
   - [ ] Verificar se todos 8 steps estão funcionais
   - [ ] Confirmar geração de XML
   - [ ] Validar estrutura de dados salvos
   - [ ] Testar envio para eSocial (ambiente de testes)

2. **Mapear Campos Compartilhados**
   - [ ] Listar campos S-2500 → S-2501 (usar CAMPOS_COMPARTILHADOS_S2500_S2501.md)
   - [ ] Validar tipos de dados
   - [ ] Criar documento de mapeamento

3. **Preparar Ambiente**
   - [ ] Garantir MongoDB rodando
   - [ ] Criar collections necessárias
   - [ ] Configurar variáveis de ambiente

### Fase 2: Desenvolvimento (Sprint 1)

4. **Backend - Dia 1**
   - [ ] Criar `PendencyService`
   - [ ] Criar endpoints básicos
   - [ ] Testar com Postman

5. **Backend - Dia 2-3**
   - [ ] Criar `DataMigrationService`
   - [ ] Implementar mapeamento de campos
   - [ ] Criar `WebServiceRepository`

6. **Backend - Dia 4-5**
   - [ ] Testes unitários
   - [ ] Integração com MongoDB
   - [ ] Documentação Swagger

### Fase 3: Frontend (Sprint 2)

7. **Frontend - Dia 1-2**
   - [ ] Criar `PendencyGuard`
   - [ ] Criar hooks customizados
   - [ ] Configurar rotas

8. **Frontend - Dia 3-4**
   - [ ] Criar componentes de redirecionamento
   - [ ] Criar modais de bloqueio
   - [ ] Implementar estado compartilhado

9. **Frontend - Dia 5**
   - [ ] Testes de componentes
   - [ ] Integração com backend

---

## 📌 Decisões Arquiteturais

### 1. Por que MongoDB?
- ✅ Flexibilidade para mudanças no schema
- ✅ Armazenamento de XML como string
- ✅ Queries eficientes para pendências
- ✅ Suporte a objetos aninhados (dados do evento)

### 2. Por que Polling em vez de WebSocket?
- ✅ Mais simples de implementar
- ✅ Funciona melhor com eSocial (resposta pode demorar)
- ✅ Menos recursos do servidor
- ⚠️ Considerar WebSocket se resposta for imediata

### 3. Por que Redirecionar Mesmo em Caso de Rejeição?
- ✅ Regra de negócio explícita do usuário
- ✅ Permite preparar S-2501 enquanto corrige S-2500
- ✅ Usuário vê fluxo completo
- ⚠️ Pode confundir se não houver feedback claro

### 4. Por que Guardar Logs de WebService Separados?
- ✅ Rastreabilidade completa
- ✅ Auditoria de tentativas
- ✅ Não polui coleção principal
- ✅ Facilita análise de problemas

---

## 📚 Referências

- [CAMPOS_COMPARTILHADOS_S2500_S2501.md](../CAMPOS_COMPARTILHADOS_S2500_S2501.md)
- [ANALISE_XSD_S2500_COMPLETA.md](../ANALISE_XSD_S2500_COMPLETA.md)
- [ANALISE_TECNICA_COMPLETA_S2501.md](../ANALISE_TECNICA_COMPLETA_S2501.md)
- [MEGA_PLANO_FINAL_1.0.md](../../MEGA_PLANO_FINAL_1.0.md)

---

**Documento criado**: 29/01/2026  
**Última atualização**: 29/01/2026  
**Responsável**: Equipe de Desenvolvimento  
**Status**: 📋 Aguardando aprovação
