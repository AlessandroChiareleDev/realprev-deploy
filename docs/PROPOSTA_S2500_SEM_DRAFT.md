# proposta: s-2500 sem draft — salvar direto no banco

## objetivo

eliminar o JSON blob intermediário (`form_data`) e salvar os dados do wizard s-2500 diretamente nas tabelas normalizadas, campo a campo, igual o s-2501 já faz.

## como seria o novo fluxo

```
HOJE:
  wizard → JSON blob → s2500_drafts.form_data → _sync_to_tables → 8 tabelas normalizadas

PROPOSTA:
  wizard → endpoint por step → salva direto nas tabelas normalizadas
```

## arquitetura proposta

### 1. tabela mestre (substitui s2500_drafts)

manter uma tabela mestre `s2500_processos` (ou renomear s2500_drafts) mas **sem a coluna form_data**:

```python
class S2500Processo(Base):
    __tablename__ = "s2500_processos"
    
    id = Column(Integer, primary_key=True)
    company_id = Column(String(100), index=True)
    employee_id = Column(String(100))
    cpf_trab = Column(String(11), index=True)
    nm_trab = Column(String(200))
    nr_proc_trab = Column(String(50), index=True)
    nr_insc = Column(String(14), index=True)
    status = Column(String(20), default="rascunho", index=True)
    current_step = Column(Integer, default=1)       # step atual do wizard
    username = Column(String(100), index=True)
    
    # workflow (assinatura, envio, consulta)
    xml_gerado = Column(Text)
    xml_assinado = Column(Text)
    xml_path = Column(String(500))
    signed_at = Column(DateTime)
    signed_by = Column(String(100))
    sent_at = Column(DateTime)
    protocolo = Column(String(200))
    nr_recibo = Column(String(200))
    # ... demais campos de workflow igual hoje
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
```

**o que muda**: removeu `form_data = Column(Text)`. os dados ficam SOMENTE nas tabelas filhas.

### 2. tabelas filhas (já existem, mantém)

as 8 tabelas normalizadas continuam exatamente como estão:
- `s2500_ide_evento`
- `s2500_ide_empregador`
- `s2500_info_processo`
- `s2500_ide_trab`
- `s2500_info_contr`
- `s2500_ide_estab`
- `s2500_ide_periodo`
- `s2500_remuneracao`

nenhuma mudança de schema nas tabelas filhas.

### 3. endpoints — um por step (ou por seção)

em vez de um único `POST /api/s2500/draft` que recebe TUDO, criar endpoints granulares:

```
POST /api/s2500/{processo_id}/ide-evento          → salva Step 1
POST /api/s2500/{processo_id}/ide-empregador       → salva Step 2
POST /api/s2500/{processo_id}/info-processo         → salva Step 3
POST /api/s2500/{processo_id}/ide-trab              → salva Step 4
POST /api/s2500/{processo_id}/info-contr            → salva Step 5
POST /api/s2500/{processo_id}/periodos              → salva Step 6
```

cada endpoint recebe SOMENTE os dados do seu step e faz upsert direto na tabela correspondente.

exemplo — step 2 (empregador):

```python
@app.post("/api/s2500/{processo_id}/ide-empregador")
def save_s2500_ide_empregador(processo_id: int, data: dict, db: Session = Depends(get_db)):
    # buscar ou criar
    existing = db.query(S2500IdeEmpregador).filter(
        S2500IdeEmpregador.draft_id == processo_id
    ).first()
    
    if existing:
        existing.tpInsc = data.get("tpInsc")
        existing.nrInsc = data.get("nrInsc")
    else:
        new_row = S2500IdeEmpregador(
            draft_id=processo_id,
            tpInsc=data.get("tpInsc"),
            nrInsc=data.get("nrInsc"),
        )
        db.add(new_row)
    
    db.commit()
    return {"success": True}
```

**vantagem**: mudou só o CNPJ? grava só o CNPJ. não deleta e recria 8 tabelas inteiras.

### 4. endpoint para carregar (já funciona)

o `_reconstruct_form_data_from_tables()` já existe e já funciona — ele monta o formData a partir das tabelas normalizadas. vira o método principal sem fallback pro JSON blob.

```
GET /api/s2500/{processo_id}
  → _reconstruct_form_data_from_tables(db, processo_id)
  → retorna JSON montado das tabelas
```

### 5. frontend — mudanças necessárias

#### hook useAutoSave.js

trocar de "salva tudo de uma vez" para "salva o step atual":

```javascript
// HOJE
const saveDraft = async () => {
    await axios.post('/api/s2500/draft', { formData: TUDO });
};

// PROPOSTA
const saveStep = async (stepName, stepData) => {
    await axios.post(`/api/s2500/${processoId}/${stepName}`, stepData);
};
```

#### wizardS2500.js

cada step chama save ao avançar:

```javascript
const handleNext = async () => {
    // salvar step atual
    await saveStep('ide-empregador', formData.ideEmpregador);
    // avançar
    nextStep();
};
```

#### carregamento

o `GET /api/s2500/{id}` continua retornando o formData montado. o frontend carrega e distribui pros steps igual hoje.

### 6. criar processo (novo endpoint)

```python
@app.post("/api/s2500/processos")
def criar_s2500_processo(data: dict, db: Session = Depends(get_db)):
    """cria um processo novo (sem dados ainda) e retorna o ID"""
    novo = S2500Processo(
        company_id=data.get("company_id"),
        employee_id=data.get("employee_id"),
        status="rascunho"
    )
    db.add(novo)
    db.commit()
    return {"id": novo.id}
```

o frontend chama isso ao abrir o wizard pela primeira vez e guarda o `processoId` no context.

## comparação

| aspecto | hoje (com draft) | proposta (sem draft) |
|---------|------------------|---------------------|
| save | grava JSON + sync 8 tabelas | grava direto na tabela do step |
| operações por save | delete all + insert all (8 tabelas) | 1 upsert na tabela do step |
| fonte de verdade | JSON blob (`form_data`) | tabelas normalizadas |
| redundância | dados em 2 lugares | dados em 1 lugar |
| risco de dessync | sim (JSON ↔ tabelas) | não (fonte única) |
| queries no banco | precisa parsear JSON | SQL direto |
| tamanho no banco | JSON + tabelas (~2x) | só tabelas (~1x) |
| complexidade backend | _sync_to_tables + _reconstruct + _get_form_data | save por step + reconstruct |
| frontend | 1 chamada POST com tudo | 1 chamada POST por step |

## plano de migração (4 fases)

### fase 1 — criar endpoints granulares (backend)

- criar `POST /api/s2500/{id}/ide-evento` etc (6 endpoints)
- cada um faz upsert direto na tabela normalizada
- **não mexer no endpoint antigo** — ele continua funcionando em paralelo

### fase 2 — adaptar frontend

- trocar o `useAutoSave` para chamar os novos endpoints
- cada step salva ao avançar (ou ao clicar "salvar")
- carregar continua igual (reconstruct from tables)

### fase 3 — parar de gravar form_data

- no endpoint antigo `POST /api/s2500/draft`, parar de gravar o JSON blob
- ou redirecionar internamente pros novos endpoints
- manter a coluna `form_data` no banco mas não escrever mais

### fase 4 — limpeza

- remover coluna `form_data` da tabela `s2500_drafts`
- remover `_save_form_data()` e `_get_form_data()` do backend
- remover `_sync_s2500_draft_to_tables()` (não precisa mais — save já é direto)
- renomear tabela `s2500_drafts` → `s2500_processos` (opcional)

## riscos e cuidados

1. **step 5 é complexo** — infoContr tem subtabelas (ideEstab, idePeriodo, remuneracao). o save desse step precisa lidar com arrays e relações 1:N

2. **validação parcial** — com draft, dava pra salvar dados incompletos. sem draft, os endpoints por step precisam aceitar dados parciais também (não exigir todos os campos obrigatórios no save, só na geração de XML)

3. **processoId no frontend** — o wizard precisa ter o ID do processo antes de salvar o primeiro step. por isso o endpoint `POST /api/s2500/processos` que cria o registro vazio primeiro

4. **compatibilidade** — drafts já existentes no banco têm dados no form_data. na fase de migração, o reconstruct precisa continuar suportando fallback pro JSON blob até todos serem migrados

5. **cache s2500_worker_cache** — hoje é atualizado no save do draft. precisa migrar pra ser atualizado nos endpoints de step 4 (ideTrab) e step 5 (infoContr)

## resultado final

```
wizard step 2 (empregador)
    → POST /api/s2500/42/ide-empregador { tpInsc: "1", nrInsc: "12345678000100" }
    → upsert em s2500_ide_empregador WHERE draft_id = 42
    → resposta: { success: true }

wizard step 6 (períodos)
    → POST /api/s2500/42/periodos [{ perRef: "2024-01", vrBcCpMensal: "5000.00", ... }]
    → delete + insert em s2500_ide_periodo WHERE draft_id = 42
    → resposta: { success: true, count: 12 }

carregar processo
    → GET /api/s2500/42
    → _reconstruct_form_data_from_tables(42)
    → retorna JSON completo montado das 8 tabelas
```

sem JSON blob. sem dupla escrita. sem sincronização. dados direto no banco.
