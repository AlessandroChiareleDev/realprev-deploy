# REFACTOR S-2500: Eliminar Drafts — Plano Completo

## 1. ANÁLISE DA ARQUITETURA S-2501 (O PADRÃO A SEGUIR)

### Hierarquia de Tabelas S-2501

```
ide_empregadors (18 cols) ─────────────────────────────────── RAIZ: empresa
  └─ evtContProcs (11 cols) ────────────────────────────────── EVENTO: 1 por processo/trabalhador
       ├─ FK ide_empregador_id → ide_empregadors
       ├─ FK ide_proc_id → ide_procs (3 cols: nrProc, tpProc)
       ├─ FK ide_evento_id → ide_eventos (6 cols: indRetif, nrRecibo, tpAmb, procEmi, verProc)
       │
       └─ ide_trabs (15 cols) ─────────────────────────────── TRABALHADOR (FK evt_cont_proc_id)
            ├─ calc_tribs (7 cols) ────────────────────────── PERÍODOS com bases (FK ide_trab_id)
            │    └─ info_cr_contribs (5 cols) ─────────────── Códigos receita INSS
            │
            ├─ info_crirfs (5 cols) ───────────────────────── IR sobre período (FK ide_trab_id)
            │    ├─ info_irs (14 cols) ────────────────────── Rendimentos tributáveis
            │    │    └─ rend_isen0561s (7 cols) ──────────── Rendimentos isentos
            │    ├─ info_rras (4 cols) ────────────────────── RRA
            │    │    ├─ desp_proc_juds (4 cols) ──────────── Despesas processuais
            │    │    └─ ide_advs (5 cols) ────────────────── Advogados
            │    ├─ ded_depens (5 cols) ───────────────────── Deduções dependentes
            │    ├─ pen_alims (5 cols) ────────────────────── Pensão alimentícia
            │    └─ info_proc_rets (5 cols) ───────────────── Processos com retenção
            │         └─ info_valores (8 cols)
            │              └─ ded_susps (4 cols)
            │                   └─ benef_pens (4 cols)
            │
            └─ info_ir_complems (3 cols) ──────────────────── Complemento IR
                 └─ info_deps (8 cols) ────────────────────── Dependentes

repos_web_service (13 cols) ──────────────── REPOSITÓRIO: separado, sem FK para evt_cont_procs
                                              Campos: cnpjEmpr, cpfTrab, processo, tipo,
                                              nrorecibo, protocolo, dtenvio, dtrecep,
                                              status, ocorr, xml_path, evento_id
```

### Princípios da Arquitetura S-2501

| # | Princípio | Como funciona |
|---|-----------|---------------|
| 1 | **Sem prefix** | Tabelas não têm prefixo `s2501_`. Nomes diretos: `calc_tribs`, `ide_trabs` |
| 2 | **Sem drafts** | NÃO existe conceito de "rascunho". O registro principal é `evt_cont_procs` |
| 3 | **Centro = EvtContProc** | O evento (evtContProc) é o nó central. Liga empresa, processo, evento |
| 4 | **1 FK chains** | Cada tabela tem 1 FK para seu "pai". Sem FKs circulares |
| 5 | **Repositório separado** | `repos_web_service` NÃO tem FK para `evt_cont_procs`. Identificação por cnpjEmpr+cpfTrab+processo |
| 6 | **Sem JSON blobs** | Toda entidade tem sua própria tabela. Sem colunas TEXT com JSON |
| 7 | **DECIMAL para valores** | Valores monetários usam `DECIMAL(14,2)`, não `String(20)` |
| 8 | **Sem mistura** | Dados do formulário, XML, envio, retorno, consulta = TUDO separado |

---

## 2. PROBLEMAS ATUAIS DO S-2500

### 2.1 `s2500_drafts` — O MONSTRO (47 colunas!)

Esta tabela mistura TUDO numa coisa só:

| Grupo | Colunas | Onde deveria estar |
|-------|---------|-------------------|
| **Identificação** | cpf_trab, nm_trab, nr_proc_trab, nr_insc | Coberto pelas tabelas normalizadas (ide_trab, info_processo) |
| **Status workflow** | status | Necessário, mas como campo do processo, não do "draft" |
| **XML gerado** | xml_gerado, xml_assinado | Pode ir para repos_web_service_s2500 ou outra tabela |
| **Assinatura** | signed_at, signed_by, certificado_usado, xml_path, xml_raw_path | Tabela de repositório/envio |
| **Envio** | sent_at, sent_by, ambiente, protocolo, nr_recibo | Tabela de repositório/envio |
| **Retorno** | xml_retorno, ocorrencias, retorno_completo, dh_recepcao, descricao_resposta | Tabela de repositório/envio |
| **Erros** | send_error, send_attempted_at, error_message, error_at | Tabela de repositório/envio |
| **S-5501** | s5501_xml, s5501_path, s5501_baixado_em | Tabela retorno S-5501 |
| **Consulta** | consulta_status, consulta_codigo, consulta_descricao, consulta_at, consulta_erro, esocial_response, esocial_protocol | Tabela de repositório/envio |
| **Recibos** | recibos, nr_rec_arq_base | Tabela de repositório/envio |
| **Form data** | form_data | MORTO (sempre `'{}'`). DELETAR |
| **Meta** | username, company_id, employee_id, periodos, created_at, updated_at | Necessário no processo principal |

### 2.2 Outras Tabelas S-2500 — Presas ao `s2500_drafts`
- Todas usam `draft_id` como FK → `s2500_drafts.id`
- Precisam migrar para uma entidade "processo" (sem conceito de draft)

### 2.3 JSON embutido em colunas
- `s2500_info_contr.observacoes` — JSON array
- `s2500_info_contr.mudCategAtiv` — JSON array  
- `s2500_info_contr.unicContr` — JSON array
- `s2500_ide_estab.abono` — JSON array
- `s2500_ide_periodo.infoInterm` — JSON array

### 2.4 Campos XSD faltando
- `ideTrab.ideSeqTrab` (INTEGER, condicional)
- `sucessaoVinc.dtTransf` (DATA)
- `baseMudCateg.codCateg` (STRING(3))

### 2.5 Tipos errados
- Valores monetários em `String(20)` ao invés de `DECIMAL(14,2)`
- Strings de "1 caractere" usando `VARCHAR(1)` ao invés de `String(1)` (menor mas é inconsistência)

---

## 3. NOVA ARQUITETURA S-2500 (ESPELHANDO S-2501)

### 3.1 Tabela Central: `s2500_processos` (substitui `s2500_drafts`)

```python
class S2500Processo(database.Base):
    """Processo Trabalhista S-2500 — substitui s2500_drafts"""
    __tablename__ = "s2500_processos"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Identificação rápida (desnormalizado para listagem/filtro)
    cpf_trab = Column(String(11), index=True)
    nm_trab = Column(String(200))
    nr_proc_trab = Column(String(50), index=True)
    nr_insc = Column(String(14), index=True)
    
    # Status do workflow (draft → xml_gerado → assinado → enviado → aceito/rejeitado)
    status = Column(String(20), default="rascunho", index=True)
    periodos = Column(Integer, nullable=True)
    
    # Quem criou/editou
    username = Column(String(100), index=True)
    company_id = Column(String(100), nullable=True, index=True)
    employee_id = Column(String(100), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

**17 colunas** vs. 47 do `s2500_drafts`. Sem XML, sem envio, sem retorno, sem consulta.

### 3.2 Tabela de Repositório/Envio: `s2500_repos_web_service`

Idêntica ao `repos_web_service` do S-2501 + campos extras de workflow:

```python
class S2500ReposWebService(database.Base):
    """Repositório de envios S-2500 — espelhado de repos_web_service do S-2501"""
    __tablename__ = "s2500_repos_web_service"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    processo_id = Column(Integer, ForeignKey("s2500_processos.id"), nullable=False, index=True)
    
    # === Campos idênticos ao repos_web_service S-2501 ===
    cnpjEmpr = Column(String, nullable=True)
    cpfTrab = Column(String, index=True)
    processo = Column(String)
    tipo = Column(String)          # E=Envio, R=Retificação, D=Exclusão
    nrorecibo = Column(String, nullable=True)
    protocolo = Column(String, nullable=True)
    dtenvio = Column(DateTime, nullable=True)
    dtrecep = Column(DateTime, nullable=True)
    status = Column(String)        # S=Sucesso, R=Rejeitado, P=Pendente
    ocorr = Column(String(300), nullable=True)
    xml_path = Column(String, nullable=True)
    evento_id = Column(String, nullable=True)
    
    # === Campos extras S-2500 (assinatura, XML, retorno) ===
    xml_gerado = Column(Text, nullable=True)
    xml_assinado = Column(Text, nullable=True)
    xml_retorno = Column(Text, nullable=True)
    xml_raw_path = Column(String(500), nullable=True)
    signed_at = Column(DateTime, nullable=True)
    signed_by = Column(String(100), nullable=True)
    certificado_usado = Column(String(200), nullable=True)
    sent_at = Column(DateTime, nullable=True)
    sent_by = Column(String(100), nullable=True)
    ambiente = Column(String(50), nullable=True)
    dh_recepcao = Column(String(100), nullable=True)
    descricao_resposta = Column(String(500), nullable=True)
    retorno_completo = Column(Text, nullable=True)
    send_error = Column(Text, nullable=True)
    send_attempted_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    error_at = Column(DateTime, nullable=True)
    retorno_path = Column(String(500), nullable=True)
    nr_rec_arq_base = Column(String(200), nullable=True)
    
    # Consulta resultado
    consulta_status = Column(String(50), nullable=True)
    consulta_codigo = Column(String(50), nullable=True)
    consulta_descricao = Column(Text, nullable=True)
    consulta_at = Column(DateTime, nullable=True)
    consulta_erro = Column(Text, nullable=True)
    esocial_response = Column(Text, nullable=True)
    esocial_protocol = Column(String(200), nullable=True)
    
    # S-5501 retorno
    s5501_xml = Column(Text, nullable=True)
    s5501_path = Column(String(500), nullable=True)
    s5501_baixado_em = Column(DateTime, nullable=True)
    recibos = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

### 3.3 Tabelas Normalizadas (FK → s2500_processos ao invés de s2500_drafts)

Todas as tabelas existentes mantêm sua estrutura, mas trocam:
- `draft_id → processo_id`
- FK `s2500_drafts.id → s2500_processos.id`

```
s2500_ide_evento      → draft_id vira processo_id
s2500_ide_empregador  → draft_id vira processo_id
s2500_info_processo   → draft_id vira processo_id
s2500_ide_trab        → draft_id vira processo_id
s2500_info_contr      → draft_id vira processo_id
s2500_ide_periodo     → draft_id vira processo_id
```

### 3.4 Novas Tabelas para JSON → Normalizado

```python
class S2500Observacao(database.Base):
    """s2500_info_contr.observacoes → tabela própria"""
    __tablename__ = "s2500_observacoes"
    id = Column(Integer, primary_key=True)
    info_contr_id = Column(Integer, ForeignKey("s2500_info_contr.id", ondelete="CASCADE"))
    observacao = Column(String(999))

class S2500MudCategAtiv(database.Base):
    """s2500_info_contr.mudCategAtiv → tabela própria"""
    __tablename__ = "s2500_mud_categ_ativ"
    id = Column(Integer, primary_key=True)
    info_contr_id = Column(Integer, ForeignKey("s2500_info_contr.id", ondelete="CASCADE"))
    codCateg = Column(String(3))
    natAtividade = Column(String(1))
    dtMudCategAtiv = Column(String(10))

class S2500UnicContr(database.Base):
    """s2500_info_contr.unicContr → tabela própria"""
    __tablename__ = "s2500_unic_contr"
    id = Column(Integer, primary_key=True)
    info_contr_id = Column(Integer, ForeignKey("s2500_info_contr.id", ondelete="CASCADE"))
    matUnic = Column(String(30))
    codCateg = Column(String(3))
    dtInicio = Column(String(10))

class S2500Abono(database.Base):
    """s2500_ide_estab.abono → tabela própria"""
    __tablename__ = "s2500_abonos"
    id = Column(Integer, primary_key=True)
    ide_estab_id = Column(Integer, ForeignKey("s2500_ide_estab.id", ondelete="CASCADE"))
    anoBase = Column(String(4))

class S2500InfoInterm(database.Base):
    """s2500_ide_periodo.infoInterm → tabela própria"""
    __tablename__ = "s2500_info_interm"
    id = Column(Integer, primary_key=True)
    ide_periodo_id = Column(Integer, ForeignKey("s2500_ide_periodo.id", ondelete="CASCADE"))
    dia = Column(Integer)
    hrsTrab = Column(String(20))
```

### 3.5 Campos XSD faltando (adicionar)

```python
# Em S2500IdeTrab:
ideSeqTrab = Column(Integer, nullable=True)  # Condicional: tpTrib=2 no S-2500

# Em S2500InfoContr (sucessaoVinc):
sucessaoVinc_dtTransf = Column(String(10), nullable=True)  # Data transferência

# Em S2500IdePeriodo (baseMudCateg):
baseMudCateg_codCateg = Column(String(3), nullable=True)  # Código categoria na mudança
```

---

## 4. PLANO DE EXECUÇÃO — FASES INCREMENTAIS

### 🔵 FASE 1: Criar nova tabela `s2500_processos` + migração de dados (Backend)
**Escopo**: Criar a tabela e Script de migração dos dados de `s2500_drafts` → `s2500_processos`
- [ ] Criar model `S2500Processo` em `models.py`
- [ ] Script de migração: copiar id, cpf_trab, nm_trab, nr_proc_trab, nr_insc, status, username, company_id, employee_id, periodos, created_at, updated_at de `s2500_drafts` para `s2500_processos`
- [ ] Verificar integridade dos dados migrados

### 🔵 FASE 2: Criar `s2500_repos_web_service` + migrar dados de envio (Backend)
**Escopo**: Criar tabela de repositório e mover todos os campos de envio/XML/retorno/consulta
- [ ] Criar model `S2500ReposWebService` em `models.py`
- [ ] Script de migração: mover campos de envio de `s2500_drafts` → `s2500_repos_web_service`
- [ ] Verificar integridade

### 🔵 FASE 3: Trocar `draft_id` → `processo_id` em todas as tabelas normalizadas (Backend)
**Escopo**: Atualizar todas as FKs de todas as sub-tabelas S-2500
- [ ] Alterar `s2500_ide_evento`, `s2500_ide_empregador`, `s2500_info_processo`, `s2500_ide_trab`, `s2500_info_contr`, `s2500_ide_periodo`
- [ ] Renomear coluna `draft_id` → `processo_id`
- [ ] FK aponta para `s2500_processos.id`
- [ ] Atualizar models em `models.py`

### 🔵 FASE 4: Normalizar JSON → tabelas próprias (Backend)
**Escopo**: Criar as 5 tabelas para os 5 campos JSON
- [ ] Criar `s2500_observacoes`, `s2500_mud_categ_ativ`, `s2500_unic_contr`, `s2500_abonos`, `s2500_info_interm`
- [ ] Script de migração: parse JSON existente → inserir nas novas tabelas
- [ ] Remover colunas JSON originais (ou marcar como deprecated)

### 🔵 FASE 5: Adicionar campos XSD faltantes (Backend)
**Escopo**: Completar campos do XSD que estão faltando
- [ ] `ideSeqTrab` em `s2500_ide_trab`
- [ ] `sucessaoVinc_dtTransf` em `s2500_info_contr`
- [ ] `baseMudCateg_codCateg` em `s2500_ide_periodo`

### 🔵 FASE 6: Atualizar TODAS as rotas API (Backend - main.py)
**Escopo**: Trocar todo `S2500Draft` → `S2500Processo`, trocar `draft_id` → `processo_id`
- [ ] Rotas CRUD: `/api/s2500/drafts` → `/api/s2500/processos`
- [ ] Rotas IDE: manter `/api/s2500/{processo_id}/ide-evento` etc
- [ ] Rotas XML/Envio: `/api/s2500/generate/{processo_id}` → usar `s2500_repos_web_service`
- [ ] Rotas assinatura, envio, consulta, retorno
- [ ] Manter retrocompatibilidade com redirects se necessário

### 🔵 FASE 7: Atualizar Frontend — Wizard Steps (Frontend)
**Escopo**: Trocar `draft` → `processo` em todos os componentes do wizard
- [ ] Wizard container (onde cria/carrega o "draft")
- [ ] Steps 1-7: trocar referências de `draftId`, `draft`, etc.
- [ ] Step8XMLGeneration: usar nova API de repositório

### 🔵 FASE 8: Atualizar Frontend — Repositório S-2500 (Frontend)
**Escopo**: `ReposWebServiceS2500.js` usar a nova tabela
- [ ] Ler de `s2500_repos_web_service` ao invés de `s2500_drafts`
- [ ] Assinar, Enviar, Consultar, Baixar Retorno → novas rotas
- [ ] Eliminar referências a "draft" na UI

### 🔵 FASE 9: Eliminar tabelas/colunas mortas (Cleanup)
**Escopo**: Remover `s2500_drafts`, `esocial_events`, `form_data`
- [ ] DROP TABLE `s2500_drafts` (após confirmar que nada aponta para ela)
- [ ] DROP TABLE `esocial_events` (duplicado, dados já em repos_web_service)
- [ ] Remover `S2500Draft` e `EsocialEvent` de `models.py`

### 🔵 FASE 10: Corrigir tipos de dados (Backend)
**Escopo**: `String(20)` → `DECIMAL(14,2)` para valores monetários em `s2500_ide_periodo`
- [ ] vrBcCpMensal, vrInss, vrBcCp13, vrInss13, vrBcFGTSProcTrab, vrBcFGTSSefip, vrBcFGTSDecAnt, vrBcCPrev
- [ ] Migrar dados String → DECIMAL

### 🔵 FASE 11: Worker Cache (Manutenção)
**Escopo**: Limpar `s2500_worker_cache`
- [ ] Remover coluna `draft_id` de `s2500_worker_cache`
- [ ] Manter como cache de consultas SERPRO (sem referência a drafts)

---

## 5. RESUMO ANTES vs DEPOIS

| Aspecto | ANTES (Draft) | DEPOIS (Processo) |
|---------|---------------|-------------------|
| Tabela central | `s2500_drafts` (47 cols) | `s2500_processos` (17 cols) |
| Envio/XML/Retorno | Tudo em `s2500_drafts` | `s2500_repos_web_service` |
| FK principal | `draft_id` | `processo_id` |
| JSON embutido | 5 colunas TEXT | 5 tabelas próprias |
| Campos XSD faltando | 3 | 0 |
| Tipos monetários | String(20) | DECIMAL(14,2) |
| Conceito "draft" | Em todo lugar | **EXTINTO** |
| Tabelas mortas | `esocial_events` + `form_data` | **REMOVIDAS** |

---

## 6. ORDEM DE EXECUÇÃO RECOMENDADA

**FASE 1 → 2 → 3** (Backend DB): Criar tabelas novas, migrar dados, mudar FKs  
**FASE 4 → 5** (Backend DB): Normalizar JSON, adicionar campos XSD  
**FASE 6** (Backend API): Atualizar rotas  
**FASE 7 → 8** (Frontend): Atualizar UI  
**FASE 9 → 10 → 11** (Cleanup): Eliminar tabelas mortas, corrigir tipos  

Cada fase pode ser testada e commitada separadamente.
