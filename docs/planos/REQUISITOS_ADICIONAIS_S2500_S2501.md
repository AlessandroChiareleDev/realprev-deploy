# 🔍 Análise de Requisitos - Complemento ao Escopo S-2500→S-2501

> **Data**: 29 de Janeiro de 2026  
> **Documento Base**: ESCOPO_INTEGRACAO_S2500_S2501.md  
> **Fonte**: DOCUMENTACAO_TECNICA_ESOCIAL.md v3.1

---

## 📋 Índice

1. [Requisitos Adicionais Identificados](#-requisitos-adicionais-identificados)
2. [GAPs Críticos](#-gaps-críticos)
3. [Atualizações no Escopo Original](#-atualizações-no-escopo-original)
4. [Novos Componentes Necessários](#-novos-componentes-necessários)
5. [Riscos Adicionais](#-riscos-adicionais)
6. [Estimativas Revisadas](#-estimativas-revisadas)

---

## ✅ Requisitos Adicionais Identificados

### 1. Arquitetura Híbrida MongoDB + SQLite

**Contexto**: Sistema opera em dois modos:
- **Modo Híbrido**: MongoDB (S-2500) + SQLite (S-2501)
- **Modo Fallback**: Apenas SQLite (S-2501)

**Impacto no Escopo**:

| Aspecto | Requisito | Prioridade |
|---------|-----------|------------|
| **PendencyGuard** | Deve verificar disponibilidade MongoDB | 🔴 ALTA |
| **Redirecionamento** | Desabilitar S-2500 se MongoDB offline | 🔴 ALTA |
| **Status System** | Usar endpoint `/status` para verificar modo | 🟡 MÉDIA |
| **Timeouts** | Todas operações MongoDB com timeout 2s | 🔴 ALTA |

**Implementação Sugerida**:

```typescript
// hooks/useSystemStatus.ts
import { useState, useEffect } from 'react';
import axios from 'axios';

export const useSystemStatus = () => {
  const [systemStatus, setSystemStatus] = useState({
    mode: 'unknown',
    s2500Available: false,
    s2501Available: true
  });
  
  useEffect(() => {
    checkSystemStatus();
  }, []);
  
  const checkSystemStatus = async () => {
    try {
      const response = await axios.get('/status', { timeout: 3000 });
      setSystemStatus({
        mode: response.data.mode,
        s2500Available: response.data.features.s2500,
        s2501Available: response.data.features.s2501
      });
    } catch (error) {
      console.error('Erro ao verificar status:', error);
      // Fallback para modo SQLite
      setSystemStatus({
        mode: 'sqlite-only',
        s2500Available: false,
        s2501Available: true
      });
    }
  };
  
  return { systemStatus, refresh: checkSystemStatus };
};
```

**Uso no PendencyGuard**:

```jsx
const PendencyGuard = ({ children }) => {
  const { systemStatus } = useSystemStatus();
  const { pendency } = usePendencyCheck();
  
  // Se S-2500 indisponível, ignorar pendências S-2500
  if (!systemStatus.s2500Available && pendency?.type === 's2500') {
    return (
      <Alert severity="warning">
        Sistema MongoDB indisponível. Funcionalidade S-2500 temporariamente desabilitada.
        Você pode usar o S-2501 normalmente.
      </Alert>
    );
  }
  
  // Lógica normal de pendências...
};
```

---

### 2. Integração SERPRO (MEI/Simples Nacional)

**Contexto**: Sistema possui endpoint para consultar SERPRO e detectar MEI/Simples Nacional.

**Endpoint Existente**:
```
GET /api/serpro/simples/{cnpj}?salvar_empresa=false
```

**Resposta**:
```json
{
  "cnpj": "12345678000190",
  "optante_simples": true,
  "optante_mei": false,
  "data_opcao_simples": "2020-01-15",
  "razao_social": "EMPRESA EXEMPLO LTDA"
}
```

**Impacto no Escopo**:

| Aspecto | Requisito | Prioridade |
|---------|-----------|------------|
| **S-2500 Step 2** | Consultar SERPRO ao informar CNPJ | 🟡 MÉDIA |
| **Migração Dados** | Incluir flags `optante_mei`, `optante_simples` | 🔴 ALTA |
| **Cálculos S-2501** | Usar flags para regras MEI (3%) | 🔴 ALTA |
| **Cache** | Armazenar resultado SERPRO em MongoDB | 🟢 BAIXA |

**Fluxo Recomendado**:

```
1. Usuário preenche S-2500 Step 2 (CNPJ Empregador)
2. Sistema consulta SERPRO automaticamente
3. Se MEI detectado:
   ├── Mostra badge "🏪 MEI Detectado"
   └── Salva flag no MongoDB
4. Ao migrar para S-2501:
   ├── Copia flag optante_mei
   └── Aplica regra de cálculo 3%
```

**Atualização no DataMigrationService**:

```python
# services/data_migration_service.py

async def migrate_s2500_to_s2501(self, s2500_id: str) -> Dict:
    """Migra dados S-2500 → S-2501 incluindo SERPRO"""
    
    # Buscar evento S-2500 no MongoDB
    s2500_event = await mongo_db.esocial_events.find_one({"_id": ObjectId(s2500_id)})
    
    # Buscar cache SERPRO (se houver)
    cnpj = s2500_event['ideEmpregador']['nrInsc']
    serpro_cache = await mongo_db.api_credentials.find_one({"cnpj": cnpj})
    
    # Dados compartilhados
    shared_data = {
        "indRetif": s2500_event['ideEvento']['indRetif'],
        "tpAmb": s2500_event['ideEvento']['tpAmb'],
        "procEmi": s2500_event['ideEvento']['procEmi'],
        # ... outros campos ...
        
        # NOVO: Flags SERPRO
        "optante_mei": serpro_cache.get("optante_mei", False) if serpro_cache else False,
        "optante_simples": serpro_cache.get("optante_simples", False) if serpro_cache else False,
    }
    
    return shared_data
```

---

### 3. Regra DOMÉSTICO (CNAE 9700500)

**Contexto**: Empregadores domésticos têm códigos de receita específicos.

**Códigos de Receita DOMÉSTICO**:
- Contribuição Patronal: **113858**
- GILRAT: **164659**
- INSS: **108253**

**Impacto no Escopo**:

| Aspecto | Requisito | Prioridade |
|---------|-----------|------------|
| **Migração Dados** | Incluir campo `codCNAE` | 🔴 ALTA |
| **Cálculos S-2501** | Aplicar regra doméstico automaticamente | 🔴 ALTA |
| **Validação** | Alertar usuário se CNAE doméstico | 🟢 BAIXA |

**Atualização no DataMigrationService**:

```python
shared_data = {
    # ... campos existentes ...
    
    # NOVO: CNAE para regra doméstico
    "codCNAE": s2500_event['ideEmpregador'].get('codCNAE', ''),
}
```

---

### 4. Repositório WebService (Logs de Envio)

**Contexto**: Tabela SQLite `repos_web_service` registra envios ao eSocial.

**Estrutura Atual (SQLite)**:
```sql
CREATE TABLE repos_web_service (
    id INTEGER PRIMARY KEY,
    cpfTrab VARCHAR(11),
    protocolo VARCHAR(50),
    status VARCHAR(20),
    mensagem_retorno TEXT,
    data_envio DATETIME,
    xml_enviado TEXT
);
```

**Impacto no Escopo**:

| Aspecto | Requisito | Prioridade |
|---------|-----------|------------|
| **MongoDB** | Criar collection `webservice_s2500` | 🔴 ALTA |
| **Backend** | Service para salvar logs S-2500 | 🔴 ALTA |
| **Frontend** | Exibir histórico de envios S-2500 | 🟡 MÉDIA |
| **Integração** | Verificar status S-2500 antes de liberar S-2501 | 🔴 ALTA |

**Collection MongoDB Sugerida**:

```javascript
// Collection: webservice_s2500
{
  _id: ObjectId,
  registro_id: ObjectId,  // Referência para esocial_events
  user_id: String,
  xml_enviado: String,
  resposta_esocial: {
    protocolo: String,
    status: String,  // "aceito", "rejeitado", "pendente"
    mensagem: String,
    codigo: String,
    data_retorno: Date
  },
  data_envio: Date,
  tentativa_numero: Number
}
```

**WebServiceRepository Atualizado**:

```python
# services/webservice_repository.py

class WebServiceRepository:
    
    async def log_s2500_send(self, registro_id: str, xml: str, response: Dict):
        """Salva log de envio S-2500 no MongoDB"""
        from mongodb_config import get_async_database
        
        db = await get_async_database()
        log_doc = {
            "registro_id": ObjectId(registro_id),
            "user_id": response.get("user_id"),
            "xml_enviado": xml,
            "resposta_esocial": {
                "protocolo": response.get("protocolo"),
                "status": response.get("status", "pendente"),
                "mensagem": response.get("mensagem"),
                "codigo": response.get("codigo"),
                "data_retorno": datetime.utcnow()
            },
            "data_envio": datetime.utcnow(),
            "tentativa_numero": await self._get_next_attempt_number(registro_id)
        }
        
        result = await db.webservice_s2500.insert_one(log_doc)
        return str(result.inserted_id)
    
    async def get_latest_s2500_status(self, registro_id: str) -> str:
        """Retorna último status conhecido"""
        from mongodb_config import get_async_database
        
        db = await get_async_database()
        log = await db.webservice_s2500.find_one(
            {"registro_id": ObjectId(registro_id)},
            sort=[("data_envio", -1)]
        )
        
        if log:
            return log["resposta_esocial"]["status"]
        return "nao_enviado"
    
    async def has_s2500_success(self, registro_id: str) -> bool:
        """Verifica se S-2500 foi aceito pelo eSocial"""
        status = await self.get_latest_s2500_status(registro_id)
        return status == "aceito"
```

---

### 5. Scheduler para Verificar Status S-2500

**Contexto**: Sistema tem scheduler S-5501 (verifica retorno S-2501 a cada 15 min).

**Necessidade**: Verificar status de S-2500 enviados (aceito/rejeitado).

**Impacto no Escopo**:

| Aspecto | Requisito | Prioridade |
|---------|-----------|------------|
| **Scheduler** | Criar `scheduler_s2500_status.py` | 🟡 MÉDIA |
| **Backend** | Integrar scheduler no startup | 🟡 MÉDIA |
| **Notificação** | Alertar usuário quando status mudar | 🟢 BAIXA |

**Implementação Sugerida**:

```python
# scheduler_s2500_status.py

from apscheduler.schedulers.background import BackgroundScheduler
import logging

logger = logging.getLogger("S2500StatusChecker")
scheduler = BackgroundScheduler()

async def verificar_status_s2500_pendentes():
    """Verifica status de S-2500 enviados mas sem retorno"""
    from mongodb_config import get_async_database
    
    db = await get_async_database()
    
    # Buscar registros com status "pendente"
    pendentes = await db.webservice_s2500.find({
        "resposta_esocial.status": "pendente"
    }).to_list(100)
    
    for log in pendentes:
        try:
            # Consultar eSocial
            status_atualizado = await consultar_protocolo_esocial(
                log["resposta_esocial"]["protocolo"]
            )
            
            # Atualizar status
            await db.webservice_s2500.update_one(
                {"_id": log["_id"]},
                {"$set": {
                    "resposta_esocial.status": status_atualizado["status"],
                    "resposta_esocial.mensagem": status_atualizado["mensagem"]
                }}
            )
            
            logger.info(f"✅ Status atualizado: {log['_id']} → {status_atualizado['status']}")
            
        except Exception as e:
            logger.error(f"❌ Erro ao verificar {log['_id']}: {e}")

def iniciar_scheduler_s2500():
    """Inicia verificação a cada 15 minutos"""
    scheduler.add_job(
        verificar_status_s2500_pendentes,
        'interval',
        minutes=15,
        id='verificar_s2500'
    )
    scheduler.start()
    logger.info("🚀 Scheduler S-2500 iniciado!")
```

---

## ❌ GAPs Críticos

### GAP 1: Wizard S-2500 Não Está Mapeado

**Problema**: Documentação menciona "Wizard de 8 etapas" mas não detalha os steps.

**Ações Necessárias**:

1. **Investigar Frontend Atual**:
```bash
# Buscar componentes do wizard S-2500
grep -r "S2500" frontend/src/components/
grep -r "wizard" frontend/src/components/
grep -r "step" frontend/src/components/
```

2. **Verificar se Wizard Existe**:
- [ ] Existe arquivo `WizardS2500.jsx`?
- [ ] Quantos steps estão implementados?
- [ ] Quais campos cada step possui?

3. **Se Não Existir, Criar**:
- [ ] Definir estrutura dos 8 steps
- [ ] Mapear campos por step
- [ ] Implementar navegação entre steps
- [ ] Implementar salvamento automático (drafts)

**Proposta de Estrutura (baseada na documentação)**:

| Step | Nome | Campos Principais |
|------|------|-------------------|
| 1 | Evento | indRetif, tpAmb, procEmi, verProc |
| 2 | Empregador | tpInsc, nrInsc (CNPJ), codCNAE |
| 3 | Processo | origem, nrProcTrab, cpfTrab |
| 4 | Trabalhador | cpfTrab, nmTrab, dtNascto |
| 5 | Contrato | tpContr, indContr, matricula |
| 6 | Dados Complementares | infoProcJud, infoCCP |
| 7 | Revisão | Exibir resumo de todos dados |
| 8 | Geração XML | Gerar e enviar |

**Tarefa Adicional**:
- **Estimativa**: 12-16 horas
- **Prioridade**: 🔴 CRÍTICA (sem isso, escopo não funciona)

---

### GAP 2: Collections MongoDB Não Estão Criadas

**Problema**: Apenas 2 collections mencionadas (`esocial_events`, `drafts_s2500`).

**Collections Faltantes**:

1. **webservice_s2500** (logs de envio)
2. **webservice_s2501** (logs de envio S-2501 em MongoDB)
3. **user_sessions** (estado do usuário)

**Ação**: Criar script de inicialização MongoDB

```python
# python-backend/init_mongodb.py

from mongodb_config import get_sync_client
from pymongo import IndexModel, ASCENDING, DESCENDING

def create_collections_and_indexes():
    """Cria collections e índices no MongoDB"""
    client = get_sync_client()
    db = client.esocial_system
    
    # Collection: esocial_events
    if "esocial_events" not in db.list_collection_names():
        db.create_collection("esocial_events")
        db.esocial_events.create_indexes([
            IndexModel([("event_id", ASCENDING)], unique=True),
            IndexModel([("status", ASCENDING)]),
            IndexModel([("infoProcesso.cpfTrab", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)])
        ])
        print("✅ Collection 'esocial_events' criada")
    
    # Collection: webservice_s2500
    if "webservice_s2500" not in db.list_collection_names():
        db.create_collection("webservice_s2500")
        db.webservice_s2500.create_indexes([
            IndexModel([("registro_id", ASCENDING)]),
            IndexModel([("resposta_esocial.status", ASCENDING)]),
            IndexModel([("data_envio", DESCENDING)])
        ])
        print("✅ Collection 'webservice_s2500' criada")
    
    # Collection: user_sessions
    if "user_sessions" not in db.list_collection_names():
        db.create_collection("user_sessions")
        db.user_sessions.create_indexes([
            IndexModel([("user_id", ASCENDING)], unique=True),
            IndexModel([("last_access", DESCENDING)])
        ])
        print("✅ Collection 'user_sessions' criada")
    
    print("🎉 MongoDB inicializado com sucesso!")

if __name__ == "__main__":
    create_collections_and_indexes()
```

**Executar**:
```bash
cd python-backend
python init_mongodb.py
```

---

### GAP 3: Polling de Status S-2500 Não Implementado

**Problema**: Frontend precisa saber quando S-2500 foi aceito/rejeitado.

**Soluções Possíveis**:

**Opção 1: Polling Manual (Frontend)**
```jsx
// hooks/useS2500Status.js
export const useS2500Status = (s2500Id) => {
  const [status, setStatus] = useState('pendente');
  
  useEffect(() => {
    if (!s2500Id) return;
    
    const interval = setInterval(async () => {
      const response = await axios.get(`/api/s2500/status/${s2500Id}`);
      setStatus(response.data.status);
      
      // Parar polling quando status final
      if (['aceito', 'rejeitado'].includes(response.data.status)) {
        clearInterval(interval);
      }
    }, 30000); // 30 segundos
    
    return () => clearInterval(interval);
  }, [s2500Id]);
  
  return { status };
};
```

**Opção 2: Scheduler Backend (Recomendado)**
- Criar `scheduler_s2500_status.py` (ver seção 5 acima)
- Frontend apenas consulta status quando necessário
- Mais eficiente para muitos usuários

**Estimativa**: 6-8 horas

---

### GAP 4: Validação de Certificado Digital

**Problema**: Sistema não valida certificado antes de permitir envio.

**Checagens Necessárias**:
1. Certificado ativo existe?
2. Certificado está válido (não vencido)?
3. Certificado tem permissão para assinar XMLs eSocial?

**Implementação**:

```python
# Backend: endpoints para certificado

@app.get("/api/certificado/validar")
async def validar_certificado_ativo(current_user: User = Depends(get_current_user)):
    """Valida se há certificado ativo e válido"""
    cert = db.query(Certificado).filter(Certificado.ativo == True).first()
    
    if not cert:
        return {
            "valido": False,
            "erro": "Nenhum certificado ativo encontrado",
            "acao_requerida": "upload_certificado"
        }
    
    # Verificar data de validade
    from esocial.certificate_manager import CertificateManager
    cert_manager = CertificateManager()
    
    try:
        cert_info = cert_manager.get_certificate_info(cert.caminho_arquivo)
        
        if cert_info["vencido"]:
            return {
                "valido": False,
                "erro": f"Certificado vencido em {cert_info['data_validade']}",
                "acao_requerida": "upload_novo_certificado"
            }
        
        # Verificar se vence em menos de 30 dias
        dias_para_vencer = (cert_info["data_validade"] - datetime.now()).days
        
        return {
            "valido": True,
            "alerta": "Certificado próximo do vencimento" if dias_para_vencer < 30 else None,
            "dias_restantes": dias_para_vencer,
            "info": cert_info
        }
        
    except Exception as e:
        return {
            "valido": False,
            "erro": f"Erro ao validar certificado: {str(e)}",
            "acao_requerida": "verificar_certificado"
        }
```

**Frontend - Verificação antes de gerar XML**:

```jsx
// components/wizard/S2500Step8.jsx (Geração XML)

const handleGerarXML = async () => {
  // 1. Verificar certificado
  const certResponse = await axios.get('/api/certificado/validar');
  
  if (!certResponse.data.valido) {
    setError(certResponse.data.erro);
    setShowCertificadoModal(true);
    return;
  }
  
  // 2. Alertar se próximo do vencimento
  if (certResponse.data.alerta) {
    const confirmar = window.confirm(
      `${certResponse.data.alerta} (${certResponse.data.dias_restantes} dias). Continuar mesmo assim?`
    );
    if (!confirmar) return;
  }
  
  // 3. Prosseguir com geração
  gerarXMLInterno();
};
```

**Estimativa**: 4-6 horas

---

## 🔄 Atualizações no Escopo Original

### Sprint 1: Infraestrutura Backend (ATUALIZADO)

**Adições**:

| # | Tarefa | Complexidade | Estimativa Original | Estimativa Revisada |
|---|--------|--------------|---------------------|---------------------|
| 1.1 | PendencyService | Média | 4h | 6h (+timeout MongoDB) |
| 1.2 | DataMigrationService | Alta | 8h | 10h (+SERPRO, CNAE) |
| 1.3 | WebServiceRepository | Média | 6h | 8h (+MongoDB logs) |
| **1.9** | **SystemStatusService** | **Baixa** | - | **3h (NOVO)** |
| **1.10** | **Scheduler S-2500 Status** | **Média** | - | **6h (NOVO)** |
| **1.11** | **Script init_mongodb.py** | **Baixa** | - | **2h (NOVO)** |
| **1.12** | **Validação Certificado** | **Média** | - | **4h (NOVO)** |
| **TOTAL** | | | **37h** | **60h (+23h)** |

**Novo Total Sprint 1**: ~8 dias (antes: 5 dias)

---

### Sprint 2: Frontend - Componentes Base (ATUALIZADO)

**Adições**:

| # | Tarefa | Complexidade | Estimativa Original | Estimativa Revisada |
|---|--------|--------------|---------------------|---------------------|
| 2.1 | PendencyGuard | Média | 4h | 6h (+status check) |
| **2.9** | **Hook useSystemStatus** | **Baixa** | - | **2h (NOVO)** |
| **2.10** | **CertificadoValidationModal** | **Baixa** | - | **3h (NOVO)** |
| **2.11** | **StatusBadge Component** | **Baixa** | - | **2h (NOVO)** |
| **TOTAL** | | | **29h** | **36h (+7h)** |

**Novo Total Sprint 2**: ~5 dias (antes: 4 dias)

---

### Sprint 0 (NOVA): Investigação e Mapeamento

**Tarefas de Investigação**:

| # | Tarefa | Estimativa |
|---|--------|------------|
| 0.1 | Investigar Wizard S-2500 existente (ou definir estrutura) | 4h |
| 0.2 | Mapear campos S-2500 por step | 3h |
| 0.3 | Verificar estrutura MongoDB atual | 2h |
| 0.4 | Testar integração SERPRO | 2h |
| 0.5 | Documentar fluxo atual S-2500 (se existir) | 3h |
| **TOTAL** | | **14h (~2 dias)** |

---

## 📊 Estimativas Revisadas

### Cronograma Atualizado

| Sprint | Descrição | Estimativa Original | Estimativa Revisada |
|--------|-----------|---------------------|---------------------|
| **Sprint 0** | **Investigação** | - | **14h (~2 dias)** |
| Sprint 1 | Backend | 37h (~5 dias) | 60h (~8 dias) |
| Sprint 2 | Frontend Base | 29h (~4 dias) | 36h (~5 dias) |
| Sprint 3 | S-2500 | 19h (~3 dias) | 19h (~3 dias) |
| Sprint 4 | S-2501 | 34h (~5 dias) | 34h (~5 dias) |
| Sprint 5 | Testes E2E | 37h (~5 dias) | 37h (~5 dias) |
| **TOTAL** | | **156h (~20 dias)** | **200h (~26 dias)** |

**Diferença**: +44 horas (+6 dias úteis)

---

## ⚠️ Riscos Adicionais

| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| **Wizard S-2500 não existe** | Alta | Alto | Criar do zero (+40h) |
| **SERPRO API indisponível** | Média | Médio | Cache local de consultas anteriores |
| **MongoDB timeout em produção** | Baixa | Alto | Testes de carga, ajuste timeout |
| **Certificado expirado no meio do processo** | Média | Alto | Validação antes de cada envio |
| **Polling sobrecarregar MongoDB** | Média | Médio | Limitar polling a 30s, usar índices |

---

## ✅ Próximos Passos ATUALIZADOS

### Fase 0: Investigação (NOVO - 2 dias)

1. **Investigar Wizard S-2500**
   - [ ] Buscar componentes S-2500 no frontend
   - [ ] Verificar se wizard existe
   - [ ] Se não existir, definir estrutura dos 8 steps
   - [ ] Documentar campos por step

2. **Verificar MongoDB**
   - [ ] Conectar ao MongoDB
   - [ ] Listar collections existentes
   - [ ] Verificar estrutura de documentos
   - [ ] Confirmar índices

3. **Testar SERPRO**
   - [ ] Executar consulta SERPRO manual
   - [ ] Verificar resposta
   - [ ] Testar com CNPJ MEI
   - [ ] Documentar campos retornados

### Fase 1: Preparação (1 dia)

4. **Criar Collections MongoDB**
   - [ ] Executar `init_mongodb.py`
   - [ ] Verificar índices criados
   - [ ] Testar inserção/consulta

5. **Preparar Ambiente**
   - [ ] MongoDB rodando
   - [ ] Certificado digital de teste
   - [ ] CNPJs de teste (normal, MEI, doméstico)

### Fase 2-6: Desenvolvimento (Seguir Sprints Atualizados)

---

## 📝 Documentos Relacionados

- [ESCOPO_INTEGRACAO_S2500_S2501.md](./ESCOPO_INTEGRACAO_S2500_S2501.md) - Escopo original
- [DOCUMENTACAO_TECNICA_ESOCIAL.md](../DOCUMENTACAO_TECNICA_ESOCIAL.md) - Documentação técnica completa
- [CAMPOS_COMPARTILHADOS_S2500_S2501.md](../CAMPOS_COMPARTILHADOS_S2500_S2501.md) - Mapeamento de campos

---

**Documento criado**: 29/01/2026  
**Última atualização**: 29/01/2026  
**Status**: 📋 Revisão de Requisitos Concluída  
**Próxima ação**: Executar Sprint 0 (Investigação)
