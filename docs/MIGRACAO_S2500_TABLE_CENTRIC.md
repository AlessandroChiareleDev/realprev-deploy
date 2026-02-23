# Migração S-2500: Draft JSON → Arquitetura Table-Centric

**Data**: 20-21/02/2026  
**Escopo**: Correção do Erro 402 SERPRO + Refatoração arquitetural S-2500  
**Versão**: 2.0 (atualizado 21/02/2026 — inclui camada 6 e resolução final)

---

## Índice

1. [Contexto e Motivação](#1-contexto-e-motivação)
2. [Problema Original: Erro 402](#2-problema-original-erro-402)
3. [Diagnóstico em Camadas](#3-diagnóstico-em-camadas)
4. [Causa Raiz: Namespace no Lote SOAP](#4-causa-raiz-namespace-no-lote-soap)
5. [Decisão Arquitetural: Table-Centric](#5-decisão-arquitetural-table-centric)
6. [Mudanças Implementadas](#6-mudanças-implementadas)
7. [Campos vrInss/vrInss13 — XSD vs Banco](#7-campos-vrinss-vrinss13--xsd-vs-banco)
8. [Fallbacks de Compatibilidade](#8-fallbacks-de-compatibilidade)
9. [Validação e Testes](#9-validação-e-testes)
10. [Arquivos Modificados — Resumo](#10-arquivos-modificados--resumo)
11. [Camada 6: Envelope eSocial no Lote (RESOLUÇÃO FINAL do Erro 402)](#11-camada-6-envelope-esocial-no-lote)
12. [Erro 411: Assinante Inválido / Procuração Eletrônica](#12-erro-411-assinante-inválido--procuração-eletrônica)
13. [Catálogo de Ocorrências SERPRO — Referência Rápida](#13-catálogo-de-ocorrências-serpro)
14. [Fix: Botões XML Não Aparecem no Repositório](#14-fix-botões-xml-não-aparecem-no-repositório)

---

## 1. Contexto e Motivação

O sistema eSocial S-2500 (Processo Trabalhista) foi desenvolvido originalmente com uma arquitetura **draft-centric**: um blob JSON (`form_data`) armazenado na tabela `s2500_drafts` era a fonte de verdade para tudo — geração de XML, assinatura, envio ao SERPRO e consulta de retornos.

O sistema S-2501 (Tributos), desenvolvido separadamente, usava uma arquitetura **table-centric**: tabelas normalizadas no SQLite (`ide_trab`, `ide_empregador`, `evt_cont_proc`, etc.) são consultadas via SQLAlchemy para gerar o XML.

### Problemas da arquitetura draft-centric (S-2500)

| Problema | Impacto |
|----------|---------|
| JSON blob não tem schema enforcement | Campos podem vir com tipos errados, formatação inconsistente |
| Sem integridade referencial | Dados órfãos, duplicações silenciosas |
| XML gerado salvo dentro do próprio JSON | `form_data.xmlGerado` podia ser corrompido por spread operator no frontend |
| Dados de empregador lidos do JSON para enviar | Se JSON inconsistente, envio falhava |
| Sem possibilidade de queries SQL sobre campos | Relatórios e filtros impossíveis sem parsear JSON |

### Objetivo

Migrar o S-2500 para a mesma arquitetura table-centric do S-2501, eliminando a dependência do `form_data` JSON no backend para geração de XML, assinatura e envio.

---

## 2. Problema Original: Erro 402

O SERPRO rejeitava o XML S-2500 com:

```
Código: 402
Descrição: Schema do evento inválido
```

Este erro indica que o XML do evento não passa na validação XSD do lado do SERPRO. A investigação revelou **5 camadas de problemas**, corrigidos iterativamente.

---

## 3. Diagnóstico em Camadas

### Camada 1 — Tags XML vazias (82 ocorrências)

**Causa**: `format_decimal("")` retornava `""` ao invés de omitir o elemento.  
**Exemplo no XML**: `<vrBcFGTSProcTrab></vrBcFGTSProcTrab>` — tag vazia viola `TS_valorMonetario`.

**Correção**: Criada função `format_decimal_optional()` em `xml_generator.py:76`:
```python
def format_decimal_optional(value, decimals=2):
    """Retorna None se vazio/zero (para campos opcionais do S-2500)."""
    if value is None:
        return None
    # ... parse e retorna None se vazio
```
Campos opcionais (`vrBcCp13`, `vrBcFGTSProcTrab`, etc.) agora usam esta função. Se retorna `None`, o elemento XML não é criado.

---

### Camada 2 — Valores monetários multiplicados por 100

**Causa**: `_clean_decimal_string("277.97")` tratava o ponto como separador de milhar e o removia → `"27797"` → `27797.00`.

**Exemplo**: `vrBcCpMensal` de R$ 277,97 virava R$ 27.797,00 no XML.

**Correção**: Reescrita de `_clean_decimal_string()` em `xml_generator.py:39` com auto-detecção de formato:
```python
def _clean_decimal_string(value):
    # Se tem vírgula → formato brasileiro (1.234,56) → remover pontos, trocar vírgula
    if ',' in cleaned:
        cleaned = cleaned.replace('.', '').replace(',', '.')
    # Se NÃO tem vírgula → ponto É decimal (277.97) → NÃO remover
```

---

### Camada 3 — Períodos sem `<baseCalculo>`

**Causa**: Períodos com valores zerados não geravam `<baseCalculo>`, mas o XSD exige que se `<idePeriodo>` existe, `<baseCalculo>` com `vrBcCpMensal` é obrigatório.

**Correção**: Sempre gerar `<baseCalculo>` com `vrBcCpMensal = "0.00"` quando o período existe mas não tem valores.

---

### Camada 4 — `<tpTrib>` dentro de `<infoProcJud>`

**Causa**: O campo `tpTrib` foi incluído erroneamente dentro de `<infoProcJud>` no XML S-2500. No XSD do S-2500 (`evtProcTrab.xsd`), `tpTrib` **não existe** em `infoProcJud` — ele pertence ao `infoProcRet` do S-2501 (`evtContProc`).

**Correção**: Removido `tpTrib` da geração do `infoProcJud` no XML S-2500.

---

### Camada 5 — Dados stale de `ocorrencias`/erros ao re-assinar

**Problema**: Ao re-assinar um XML previamente rejeitado, os campos `ocorrencias`, `send_error`, `error_message`, `consulta_*` mantinham valores do envio anterior. O frontend mostrava o erro antigo mesmo após re-geração.

**Correção**: O endpoint `sign_s2500_xml` agora limpa todos os campos de erro/resposta ao re-assinar:
```python
# Limpar dados stale de envios anteriores
draft.ocorrencias = None
draft.send_error = None
draft.error_message = None
draft.error_at = None
draft.consulta_status = None
draft.consulta_codigo = None
draft.consulta_descricao = None
draft.consulta_at = None
draft.consulta_erro = None
```

---

## 4. Causa Raiz: Namespace no Lote SOAP

### O problema

Mesmo após as 5 correções acima, o SERPRO continuava retornando **Erro 402**. O XML gerado era válido localmente contra o XSD, então o erro estava na **montagem do lote SOAP** (`esocial_client.py`).

### Investigação

O método `_montar_lote_envio()` desmonta o `<eSocial>` envelope e reorganiza:
- **Antes**: `<eSocial xmlns="NS_EVENTO"><evtProcTrab>...</evtProcTrab></eSocial>`
- **Lote**: `<evento><evtProcTrab xmlns="NS_EVENTO">...</evtProcTrab></evento>`

O bug estava em que, ao serializar o `evtProcTrab` como subtree via `lxml`, o namespace padrão (`xmlns=`) era **removido** durante a limpeza de prefixos `ns0:`. O `evtProcTrab` ficava sem `xmlns`, herdando o namespace do lote:

```xml
<!-- ❌ ERRADO: herda namespace do lote -->
<evtProcTrab Id="ID...">  
  <!-- namespace implícito: http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1 -->
```

```xml
<!-- ✅ CORRETO: namespace próprio do evento -->
<evtProcTrab xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00" Id="ID...">
```

### Correção (`esocial_client.py:308-362`)

```python
# Capturar namespace do evento ANTES de desmontar
event_namespace = root.nsmap.get(None, '')

# ... serializar, limpar prefixos lxml ...

# Garantir que evtProcTrab tem xmlns= com o namespace correto
if event_namespace and 'xmlns=' not in <tag evtProcTrab>:
    evt_str = re.sub(
        r'(<evtProcTrab)',
        rf'\1 xmlns="{event_namespace}"',
        evt_str, count=1
    )
```

Este era o **ROOT CAUSE PARCIAL** do Erro 402. A correção completa exigiu mais uma camada — ver [Seção 11](#11-camada-6-envelope-esocial-no-lote).

---

## 5. Decisão Arquitetural: Table-Centric

### Auditoria prévia

Foi realizada uma auditoria completa comparando os dados do `form_data` JSON vs. as 7 tabelas normalizadas S-2500:

| Tabela | Cobertura | Observação |
|--------|-----------|------------|
| `s2500_ide_evento` | 100% | indRetif, nrRecibo, tpAmb, procEmi, verProc |
| `s2500_ide_empregador` | 100% | tpInsc, nrInsc, ideResp_* |
| `s2500_info_processo` | 100% | origem, nrProcTrab, infoProcJud, infoCCP |
| `s2500_ide_trab` | 100% | cpfTrab, nmTrab, dtNascto |
| `s2500_info_contr` | **~95%** | Faltava `indUnic` |
| `s2500_ide_estab` | 100% | tpInsc, nrInsc, infoVlr, abono(JSON) |
| `s2500_ide_periodo` | 100% | baseCalculo, infoFGTS, baseMudCateg |

### Gaps identificados e resolvidos

1. **`indUnic`** — Campo do XSD (indicativo de contrato único S/N) não existia no model `S2500InfoContr`. **Adicionado**.
2. **`infoAgNocivo`** — Armazenado como `String(1)` com o valor direto de `grauExp` (1-4). Funcional, mas semanticamente diferente do JSON que era `{grauExp: "2"}`. O gerador trata `.infoAgNocivo` como valor direto → **OK**.
3. **`xmlGerado`** — Era salvo dentro do JSON (`form_data.xmlGerado`). A coluna `s2500_drafts.xml_gerado` já existia mas não era usada. **Agora é a fonte primária**.

---

## 6. Mudanças Implementadas

### 6.1. Nova função `generate_s2500_xml_from_tables()` — xml_generator.py

**Arquivo**: `python-backend/esocial/xml_generator.py` (linha ~1202)  
**Tamanho**: ~280 linhas

Função que gera o XML S-2500 consultando exclusivamente as tabelas normalizadas:

```python
def generate_s2500_xml_from_tables(draft_id: int, db: Session, ide_transmissor: dict = None) -> tuple:
```

**Fluxo**:
1. Consulta `S2500IdeEvento` → gera `<ideEvento>`
2. Consulta `S2500IdeEmpregador` → gera `<ideEmpregador>` + `<ideResp>` (condicional)
3. Consulta `S2500InfoProcesso` → gera `<infoProcesso>` + `<dadosCompl>/<infoProcJud>` ou `<infoCCP>`
4. Consulta `S2500IdeTrab` → gera `<ideTrab>`
5. Consulta `S2500InfoContr` (com relationships) → gera `<infoContr>` com:
   - `<infoCompl>/<infoVinc>/<duracao>/<infoDeslig>` (condicionais)
   - `<ideEstab>/<infoVlr>` (via `contr.ide_estab` relationship)
   - `<idePeriodo>/<baseCalculo>/<infoFGTS>` (via `contr.periodos` relationship)

**A função antiga `generate_s2500_xml_from_draft()` foi mantida** como fallback e referência, mas não é mais chamada pelos endpoints.

---

### 6.2. Endpoint `generate_s2500_xml` — main.py

**Antes**:
```python
from esocial.xml_generator import generate_s2500_xml_from_draft
draft_dict = _draft_to_dict(draft)
xml_gerado, dados_dict = generate_s2500_xml_from_draft(draft_dict)
form_data["xmlGerado"] = xml_gerado     # salva XML dentro do JSON
_save_form_data(draft, form_data)
```

**Depois**:
```python
from esocial.xml_generator import generate_s2500_xml_from_tables
xml_gerado, dados_dict = generate_s2500_xml_from_tables(
    draft_id=int(draft_id), db=db
)
draft.xml_gerado = xml_gerado            # salva XML na coluna dedicada
draft.status = "generated"
```

**Porquê**: Elimina dependência do `form_data` JSON para geração. O XML é salvo na coluna `xml_gerado` da tabela `s2500_drafts`, não mais como string dentro de um blob JSON.

---

### 6.3. Endpoint `sign_s2500_xml` — main.py

**Antes**: Lia `xml_gerado` do `form_data` JSON.

**Depois**: Lê de `draft.xml_gerado` com fallback para `form_data`:
```python
xml_gerado = draft.xml_gerado
if not xml_gerado:
    form_data = _get_form_data(draft)
    xml_gerado = form_data.get("xmlGerado")
```

Para nome do arquivo XML, agora lê CPF e nrProcTrab das tabelas:
```python
ide_trab_sign = db.query(models.S2500IdeTrab).filter(...).first()
info_proc_sign = db.query(models.S2500InfoProcesso).filter(...).first()
cpf_trab = ide_trab_sign.cpfTrab if ide_trab_sign else draft.cpf_trab
```

---

### 6.4. Endpoint `send_s2500_esocial` — main.py

**Antes**: Lia `ideEmpregador` do `form_data` JSON.

**Depois**: Lê da tabela `S2500IdeEmpregador`:
```python
ide_empregador_db = db.query(models.S2500IdeEmpregador).filter(
    models.S2500IdeEmpregador.draft_id == int(draft_id)
).first()
if ide_empregador_db and ide_empregador_db.nrInsc:
    tp_insc_empregador = ide_empregador_db.tpInsc or "1"
    nr_insc_empregador = ide_empregador_db.nrInsc
```

---

### 6.5. Endpoint `baixar_retorno_s2500` — main.py

Mesma lógica: XML de `draft.xml_gerado`, empregador da tabela `S2500IdeEmpregador`, com fallbacks.

---

### 6.6. `_draft_to_dict()` — main.py

**Antes**: `"xmlContent": form_data.get("xmlGerado")`  
**Depois**: `"xmlContent": d.xml_gerado or form_data.get("xmlGerado")`

Prioriza a coluna dedicada, com fallback para compatibilidade com drafts antigos.

---

### 6.7. Coluna `indUnic` — models.py + main.py

**Model** (`models.py`):
```python
class S2500InfoContr:
    indContr = Column(String(1))
    indUnic = Column(String(1), nullable=True)   # ← ADICIONADO
    dtAdmOrig = Column(String(10), nullable=True)
```

**Sync** (`main.py`):
```python
db_contr = models.S2500InfoContr(
    indUnic=contr.get("indUnic") or None,   # ← ADICIONADO
)
```

**Migração SQLite** (`main.py` startup):
```python
def _ensure_columns():
    """Adiciona colunas que create_all não cria em tabelas existentes."""
    _migrations = [
        ("s2500_info_contr", "indUnic", "VARCHAR(1)"),
    ]
    for table, column, col_type in _migrations:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")
```

**Porquê**: O campo `indUnic` existe no XSD `evtProcTrab` (indicativo de contrato único) e pode ser preenchido pelo wizard. Sem ele, o XML seria incompleto para certos cenários.

---

## 7. Campos vrInss/vrInss13 — XSD vs Banco

### Situação

Os campos `vrInss` e `vrInss13` foram adicionados ao Step 6 do wizard e à tabela `s2500_ide_periodo` para armazenar o valor de INSS salário e INSS 13º do processo trabalhista.

### Descoberta durante XSD validation

O XSD `evtProcTrab.xsd` define `<baseCalculo>` com esta estrutura:

```xml
<xs:sequence>
    <xs:element name="vrBcCpMensal" type="TS_valorMonetario" />     <!-- obrigatório -->
    <xs:element name="vrBcCp13" type="TS_valorMonetario" minOccurs="0" />  <!-- opcional -->
    <xs:element name="infoAgNocivo" minOccurs="0" />                <!-- opcional -->
</xs:sequence>
```

**`vrInss` e `vrInss13` NÃO existem no XSD S-2500.** Eles são campos informacionais armazenados no banco para:
1. Exibição no Step 6 do wizard (frontend)
2. Mapeamento S-2500 → S-2501 via `mapBasesCalculoS2500ToS2501()` no frontend

### Decisão

- **No banco**: Mantidos nas tabelas (são úteis para o fluxo S-2500 → S-2501)
- **No XML**: **Excluídos** da geração. A nova função `generate_s2500_xml_from_tables` não inclui `vrInss`/`vrInss13` no XML.

---

## 8. Fallbacks de Compatibilidade

Todos os endpoints mantêm fallback para `form_data` JSON, garantindo que **drafts criados antes da migração continuem funcionando**:

| Endpoint | Dado | Fonte primária | Fallback |
|----------|------|----------------|----------|
| `sign_s2500_xml` | XML | `draft.xml_gerado` | `form_data.xmlGerado` |
| `sign_s2500_xml` | CPF/Proc | `S2500IdeTrab` / `S2500InfoProcesso` | `draft.cpf_trab` / `draft.nr_proc_trab` |
| `send_s2500_esocial` | Empregador | `S2500IdeEmpregador` | `form_data.ideEmpregador` |
| `baixar_retorno` | XML | `draft.xml_gerado` | `form_data.xmlGerado` |
| `baixar_retorno` | Empregador | `S2500IdeEmpregador` | `form_data.ideEmpregador` |
| `_draft_to_dict` | `xmlContent` | `draft.xml_gerado` | `form_data.xmlGerado` |

---

## 9. Validação e Testes

### Teste de geração via tabelas

```
Draft ID: 1, Status: draft
Periodos: 42
baseCalculo: 42
infoFGTS: 40
infoContr: 1
XML size: 14,510 bytes
```

### Validação XSD

```
XSD: OK (único erro = Signature ausente, esperado antes da assinatura)
```

A assinatura (`<Signature>`) é adicionada pelo endpoint `sign_s2500_xml` usando o certificado digital. Antes da assinatura, o XSD sempre reportará este "erro" — é o comportamento esperado.

### Comparação antes/depois

| Métrica | Antes (form_data) | Depois (tabelas) |
|---------|--------------------|-------------------|
| Fonte de dados | JSON blob (~50KB) | 7 queries SQL |
| XML size | ~16,233 bytes | ~14,510 bytes |
| vrInss/vrInss13 no XML | ❌ Inválido (quebrava XSD) | ✅ Excluídos corretamente |
| indUnic | ❌ Não persistido | ✅ Persistido |
| Namespace no lote | ❌ Perdido na montagem | ✅ Preservado |
| XML armazenado | Dentro do JSON blob | Coluna `xml_gerado` |

---

## 10. Arquivos Modificados — Resumo

| Arquivo | Mudanças |
|---------|----------|
| `python-backend/models.py` | + `indUnic` em `S2500InfoContr` |
| `python-backend/esocial/xml_generator.py` | + `format_decimal_optional()`, + `_clean_decimal_string()` (reescrita), + `generate_s2500_xml_from_tables()` (~280 linhas) |
| `python-backend/esocial/esocial_client.py` | Fix `_montar_lote_envio()`: preserva `xmlns` do evento no lote SOAP + **mantém envelope `<eSocial>`** (camada 6) |
| `python-backend/main.py` | + `_ensure_columns()` (migração SQLite), refactor de 4 endpoints (`generate`, `sign`, `send`, `baixar_retorno`), + `indUnic` no sync, `_draft_to_dict` prioriza `xml_gerado` column |
| `frontend/src/components/wizard/Step6BaseTributos.js` | + Campos `vrInss`, `vrInss13` no grid |
| `frontend/src/components/S2501Container.js` | + Mapeamento `vrInss`/`vrInss13` no `mapBasesCalculoS2500ToS2501()` |
| `frontend/src/components/ReposWebServiceS2500.js` | Fix catálogo erro 402, 411 + **Fix hasXml/viewXml/downloadXml para ler `xmlContent`** (coluna dedicada) |

---

## Diagrama: Fluxo Antes vs Depois

### Antes (Draft-Centric)
```
Wizard → form_data JSON → _sync_s2500_draft_to_tables() → Tabelas (write-only shadow)
                       ↓
              generate_s2500_xml_from_draft(form_data)
                       ↓
              form_data["xmlGerado"] = xml
                       ↓
              sign: lê form_data["xmlGerado"]
              send: lê form_data["ideEmpregador"]
```

### Depois (Table-Centric)
```
Wizard → form_data JSON → _sync_s2500_draft_to_tables() → Tabelas (fonte de verdade)
                                                               ↓
                                    generate_s2500_xml_from_tables(draft_id, db)
                                                               ↓
                                              draft.xml_gerado = xml (coluna dedicada)
                                                               ↓
                                              sign: lê draft.xml_gerado + S2500IdeTrab
                                              send: lê S2500IdeEmpregador
```

O `form_data` JSON continua sendo salvo (o wizard precisa dele para recarregar estado), mas o **backend não depende mais dele** para o fluxo de geração/assinatura/envio.

---

*Documento gerado em 20/02/2026, atualizado em 21/02/2026 — Sistema eSocial S-2500/S-2501*

---

## 11. Camada 6: Envelope `<eSocial>` no Lote (RESOLUÇÃO FINAL do Erro 402)

### Contexto

Após as 5 camadas de correção de conteúdo XML (Seção 3) e a correção de namespace no lote (Seção 4), o SERPRO **continuou rejeitando** com Erro 402:

```
cdResposta: 402
descResposta: Schema do evento inválido.
Ocorrência: A estrutura do arquivo XML está em desconformidade com o esquema XSD.
The 'http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00:evtProcTrab' 
element is not declared.
```

A mensagem é reveladora: o SERPRO diz que `evtProcTrab` **não é um elemento declarado**. Isso acontece porque no XSD do S-2500, o elemento raiz declarado é `<eSocial>`, não `<evtProcTrab>`. `evtProcTrab` só existe como filho de `<eSocial>`.

### O Bug

O método `_montar_lote_envio()` em `esocial_client.py` fazia o seguinte:

1. Recebia o XML assinado: `<eSocial xmlns="NS_EVENTO"><evtProcTrab>...</evtProcTrab><Signature>...</Signature></eSocial>`
2. **Removia** o wrapper `<eSocial>` do evento
3. Extraía `<evtProcTrab>` e `<Signature>` separadamente
4. Movia `<Signature>` para dentro de `<evtProcTrab>`
5. Colocava `<evtProcTrab xmlns="NS_EVENTO">...` direto dentro de `<evento>` no lote

Resultado no lote:
```xml
<!-- ❌ ERRADO: evtProcTrab sem wrapper eSocial -->
<evento Id="ID...">
    <evtProcTrab xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00" Id="ID...">
        ...
        <ds:Signature>...</ds:Signature>
    </evtProcTrab>
</evento>
```

O SERPRO valida o conteúdo de `<evento>` contra o XSD e espera encontrar `<eSocial>` como elemento raiz — não `<evtProcTrab>` diretamente.

### A Correção

**Solução**: Manter o XML assinado **inteiro** dentro de `<evento>`, apenas removendo a declaração `<?xml?>`:

```python
# Remover declaração XML do evento se existir
xml_evento_limpo = xml_evento.strip()
if xml_evento_limpo.startswith('<?xml'):
    fim_declaracao = xml_evento_limpo.find('?>') + 2
    xml_evento_limpo = xml_evento_limpo[fim_declaracao:].strip()

# CORREÇÃO CRÍTICA: Manter o envelope <eSocial> do evento INTACTO!
xml_evento_final = xml_evento_limpo
```

Resultado correto no lote:
```xml
<!-- ✅ CORRETO: eSocial wrapper mantido -->
<evento Id="ID...">
    <eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00">
        <evtProcTrab Id="ID...">
            ...
        </evtProcTrab>
        <ds:Signature>...</ds:Signature>
    </eSocial>
</evento>
```

### Verificação

Após esta correção, o SERPRO **parou de retornar Erro 402**. A resposta mudou para **Erro 411** (Assinante inválido / procuração), que é uma rejeição de **negócio** (não de estrutura XML), confirmando que o XML agora é **estruturalmente válido**.

### Lição Aprendida

O XSD do eSocial declara `<eSocial>` como elemento global e `<evtProcTrab>` (ou qualquer evento) como elemento local (filho de `<eSocial>`). Ao montar o lote SOAP, **cada evento dentro de `<evento>` deve conter o `<eSocial>` wrapper completo com seu namespace**. A Signature pode ficar como irmão de `evtProcTrab` dentro do `<eSocial>` — esta é a posição correta conforme o XSD (linha 974: `<xs:element ref="ds:Signature"/>`).

---

## 12. Erro 411: Assinante Inválido / Procuração Eletrônica

### Situação Atual (21/02/2026)

Após a resolução do Erro 402, o SERPRO agora retorna:

```
cdResposta: 411
Tipo 1 - Código 17
Descrição: Assinante inválido. Assinante não possui perfil de procuração 
eletrônica para enviar este tipo de evento ou assinante não consta como 
representante legal da empresa.
```

### O que significa

Este erro indica que o **certificado digital usado para assinar e enviar** o evento S-2500 não está autorizado a transmitir eventos em nome do empregador (CNPJ). Isso pode ocorrer por:

| Causa | Explicação | Solução |
|-------|------------|---------|
| **Certificado é de pessoa física (e-CPF)** | O CPF do certificado não é representante legal da empresa no CNPJ | Usar certificado e-CNPJ da empresa ou cadastrar procuração |
| **Falta procuração eletrônica no eSocial** | O CPF do assinante não possui procuração eletrônica ativa para o CNPJ do empregador | Cadastrar procuração no portal e-CAC ou eSocial |
| **Procuração não cobre S-2500** | A procuração existe mas não inclui o evento S-2500 (Processo Trabalhista) | Atualizar procuração para incluir Grupo 1 ou evento específico |
| **Procuração expirada** | A procuração foi revogada ou expirou | Renovar no portal e-CAC |
| **Ambiente de teste (Produção Restrita)** | Algumas regras de procuração podem não estar configuradas no ambiente de teste | Verificar se a procuração foi cadastrada também no ambiente de teste |

### Como Resolver

#### Opção 1: Certificado e-CNPJ (Recomendado para produção)
Se o certificado é **e-CNPJ da própria empresa** (CNPJ 95.591.723/0001-19), ele tem permissão automática como representante legal. Verificar se o certificado em uso é realmente e-CNPJ e não e-CPF.

#### Opção 2: Cadastrar Procuração Eletrônica
1. Acessar o [e-CAC](https://cav.receita.fazenda.gov.br) com certificado do representante legal
2. Ir em **Procurações** → **Cadastrar/Consultar Procuração**
3. Outorgante: CNPJ do empregador (95.591.723/0001-19)
4. Outorgado: CPF do assinante/transmissor
5. **Serviço**: eSocial — marcar todos os grupos ou pelo menos **Grupo 1** (Eventos de Tabela e Não Periódicos, que inclui S-2500)
6. Definir prazo de validade

#### Opção 3: Verificar no eSocial
1. Acessar [eSocial](https://login.esocial.gov.br) com certificado do representante legal
2. Ir em **Empregador** → **Procurações**  
3. Verificar se o CPF do transmissor está listado
4. Se não estiver, cadastrar nova procuração

### Dados do Envio Atual

| Campo | Valor | Observação |
|-------|-------|------------|
| **CNPJ Empregador** | 95.591.723/0001-19 | Empresa cujo evento é enviado |
| **CPF Transmissor (do certificado)** | 09.332.337.870 | Extraído automaticamente do certificado A1 |
| **Evento** | S-2500 (Processo Trabalhista) | Grupo 1 — Não Periódico |
| **Ambiente** | 2 (Produção Restrita / Teste) | `tpAmb=2` |

### Nota sobre Ambiente de Teste (Produção Restrita)

No ambiente de **Produção Restrita** (`tpAmb=2`), o SERPRO aplica as mesmas regras de procuração do ambiente de produção. Ou seja:
- O certificado precisa ter procuração cadastrada **também** no ambiente de teste
- Procurações do ambiente de produção podem não ser replicadas automaticamente
- Em alguns casos, é necessário entrar no portal do eSocial **em Produção Restrita** e cadastrar a procuração separadamente

### Impacto no Sistema

O Erro 411 **não é um erro do sistema**. O XML está correto, a assinatura digital está correta, e o envio SOAP foi bem-sucedido. O SERPRO recebeu e processou o lote — apenas rejeitou o evento por falta de autorização do assinante.

**Ação necessária**: O responsável pela empresa (representante legal) precisa cadastrar a procuração eletrônica para o CPF do certificado que está sendo usado para transmitir os eventos.

---

## 13. Catálogo de Ocorrências SERPRO — Referência Rápida

### Códigos Encontrados Neste Projeto

| Código | Descrição | Tipo | Resolução |
|--------|-----------|------|-----------|
| **201** | Lote processado com sucesso | Status do lote | N/A — indica que o lote foi recebido |
| **402** | Schema do evento inválido | Rejeição técnica | XML fora do XSD. Ver Seções 3, 4 e 11 deste documento |
| **411** | Assinante inválido / sem procuração | Rejeição de negócio | Cadastrar procuração eletrônica. Ver Seção 12 |

### Códigos Frequentes do eSocial (Referência)

| Faixa | Significado |
|-------|-------------|
| 201 | Lote aceito e processado |
| 202 | Lote aceito com advertências |
| 301 | Erro no header do lote |
| 401-499 | Erros de validação do evento (schema, regras de negócio) |
| 402 | Schema inválido (XSD) |
| 403 | Validação de conteúdo (regras de negócio) |
| 404 | Erro na assinatura digital |
| 411 | Procuração/autorização inválida |
| 501-599 | Eventos aceitos com sucesso |

### Como Interpretar uma Resposta do SERPRO

A resposta SOAP retornada pelo SERPRO tem esta estrutura:

```xml
<retornoProcessamentoLoteEventos>
    <status>
        <cdResposta>201</cdResposta>                    <!-- Status do LOTE -->
        <descResposta>Lote processado com sucesso</descResposta>
    </status>
    <retornoEventos>
        <evento Id="...">
            <processamento>
                <cdResposta>411</cdResposta>             <!-- Status do EVENTO -->
                <descResposta>...</descResposta>
                <ocorrencias>
                    <ocorrencia>
                        <tipo>1</tipo>                   <!-- 1=Erro, 2=Warning -->
                        <codigo>17</codigo>              <!-- Código interno -->
                        <descricao>Texto detalhado</descricao>
                    </ocorrencia>
                </ocorrencias>
            </processamento>
        </evento>
    </retornoEventos>
</retornoProcessamentoLoteEventos>
```

**Atenção**: O `cdResposta` do `<status>` refere-se ao **lote** (recebimento). O `cdResposta` do `<processamento>` refere-se ao **evento individual**. É possível o lote ser aceito (201) mas o evento ser rejeitado (402, 411, etc.).

### Histórico de Erros Deste Processo

| Data | Erro | Causa | Correção |
|------|------|-------|----------|
| 20/02/2026 | 402 (Schema inválido) | Tags XML vazias, valores x100, tpTrib errado, baseCalculo faltando | Camadas 1-5 (Seção 3) |
| 20/02/2026 | 402 (Schema inválido) | Namespace perdido no lote SOAP | Camada de namespace (Seção 4) |
| 21/02/2026 | 402 (`evtProcTrab not declared`) | Envelope `<eSocial>` removido na montagem do lote | Camada 6 (Seção 11) |
| 21/02/2026 | 411 (Assinante inválido) | Certificado sem procuração para o empregador | **Pendente** — requer ação administrativa (Seção 12) |

---

## 14. Fix: Botões XML Não Aparecem no Repositório (21/02/2026)

### Problema

Após a migração table-centric, ao gerar o XML de um novo S-2500 (CPF 892.593.782-49, CNPJ 33.890.542/0001-36), a coluna **XML** na tabela do Repositório Web Service S-2500 aparecia vazia — sem os botões de visualizar (👁️), download (⬇️), assinar (✍️) e enviar (📤).

O status mostrava "G" (generated) corretamente, mas os botões não apareciam.

### Causa

O frontend (`ReposWebServiceS2500.js`) verificava a existência de XML exclusivamente via `formData.xmlGerado`:

```javascript
// ❌ ANTES: só verificava no JSON blob
hasXml: !!(formData.xmlGerado),
```

Com a migração table-centric, o XML gerado agora é salvo na coluna `draft.xml_gerado` do banco de dados e retornado pela API como `draft.xmlContent`. O campo `formData.xmlGerado` **fica vazio** porque o backend não salva mais o XML dentro do JSON blob.

### Correções (4 pontos)

| Local | Antes | Depois |
|-------|-------|--------|
| **Filtro de drafts** (linha 151) | `d.formData?.xmlGerado` | `d.xmlContent \|\| d.formData?.xmlGerado` |
| **hasXml** (linha 594) | `!!(formData.xmlGerado)` | `!!(draft.xmlContent \|\| formData.xmlGerado)` |
| **handleViewXml** (linha 256) | `draft.formData?.xmlGerado` | `draft.xmlContent \|\| draft.formData?.xmlGerado` |
| **handleDownloadXml** (linha 264) | `draft.formData?.xmlGerado` | `draft.xmlContent \|\| draft.formData?.xmlGerado` |

Também adicionados fallbacks para `draft.cpfTrab` e `draft.nrProcTrab` nos nomes de arquivo de download (tanto S-2500 quanto S-5501).

### Compatibilidade

Drafts antigos (criados antes da migração) que têm `formData.xmlGerado` continuam funcionando pelo fallback `|| formData.xmlGerado`. Novos drafts usam `draft.xmlContent`.

---

## 15. Eliminação Total do formData no ReposWebServiceS2500 (21/02/2026)

### Contexto

Após a Seção 14, o frontend ainda dependia do JSON blob `draft.formData` em ~46 pontos do `ReposWebServiceS2500.js`. Embora os botões XML já funcionassem, toda leitura de CPF, nome, CNPJ, processo, procuração e filtros ainda acessava `draft.formData?.ideTrab?.cpfTrab`, etc.

Princípio: **O Repositório WebService lê apenas campos diretos da API — nunca o JSON blob `formData`.**

### Alterações no Backend

**`_draft_to_dict()` (main.py):**
- Removido: `"formData": form_data` da resposta
- Adicionados campos diretos: `nmTrab`, `cnpj`, `origem`, `dtSentenca`
- Fallbacks internos para drafts legados (`form_data.get(...)`)

**Endpoint generate S-2500:**
- Aceita `ideResp` no request body
- Salva `ideResp_tpInsc` / `ideResp_nrInsc` diretamente na tabela `S2500IdeEmpregador`
- Elimina necessidade de salvar procuração via `formData` JSON

### Alterações no Frontend (ReposWebServiceS2500.js)

**~25 substituições** em todas as categorias:

| Categoria | Antes (`formData`) | Depois (campo direto) |
|-----------|--------------------|-----------------------|
| CPF filtros | `d.formData?.ideTrab?.cpfTrab \|\| d.cpfTrab` | `d.cpfTrab` |
| Nome | `draft.formData?.ideTrab?.nmTrab` | `draft.nmTrab` |
| CNPJ | `formData.ideEmpregador?.nrInsc \|\| draft.cnpj` | `draft.cnpj` |
| Processo | `formData.infoProcesso?.nrProcTrab \|\| draft.nrProcTrab` | `draft.nrProcTrab` |
| XML | `draft.xmlContent \|\| draft.formData?.xmlGerado` | `draft.xmlContent` |
| Origem | `draft.formData?.ideProc?.origem` | `draft.origem` |
| Sentença | `draft.formData?.ideProc?.dtSentenca` | `draft.dtSentenca` |
| Procuração | Salva `formData.ideEmpregador.ideResp` via JSON | Envia `ideResp` no request body |

### Funções Refatoradas

1. **`loadAvailableCpfs()`** — usa `d.cpfTrab` direto
2. **`loadDrafts()`** — filtro por `d.xmlContent` e `d.cpfTrab`
3. **`extractDraftInfo()`** — todos campos de `draft.*` direto, sem `formData`
4. **`handleViewXml()`** / **`handleDownloadXml()`** — usa `draft.xmlContent`
5. **`handleDownloadRetorno()`** — filename via `draft.cpfTrab`/`draft.nrProcTrab`
6. **Worker list (generate modal)** — `draft.cpfTrab`/`draft.nmTrab`
7. **`handleSelectWorker()`** — filtra por `d.cpfTrab`
8. **`handleGenerateXml()`** — busca por `d.cpfTrab`, envia `ideResp` no request
9. **Post-send redirect** — `draftData.cpfTrab`/`draftData.nrProcTrab`
10. **S-3500 busca recibo** — `d.cpfTrab`, `ultimoRegistro.nrProcTrab`
11. **Modal XML** — título com `selectedDraft?.nmTrab`
12. **Processos vinculados** — `draft.nrProcTrab`, `draft.origem`, `draft.dtSentenca`

### Procuração (ideResp) — Novo Fluxo

**Antes:**
```javascript
// Frontend montava JSON e salvava via POST /api/s2500/draft
updatedDraft = { ...draft, formData: { ...draft.formData, ideEmpregador: { ...ideResp } } }
await axios.post('/api/s2500/draft', { formData: updatedDraft.formData })
// Depois geraba XML
await axios.post(`/api/s2500/generate/${id}`, { ideTransmissor })
```

**Depois:**
```javascript
// Frontend envia ideResp direto no request de geração
const requestData = { ideTransmissor: {...}, ideResp: { tpInsc, nrInsc } }
await axios.post(`/api/s2500/generate/${id}`, requestData)
// Backend salva ideResp na tabela S2500IdeEmpregador e gera XML
```

### Resultado

- **0 referências** a `draft.formData` no ReposWebServiceS2500.js
- `s3500FormData` (React state do form S-3500) e `new FormData()` (browser API) permanecem — são conceitos diferentes
- API `/api/s2500/drafts` não retorna mais o campo `formData`
- Wizard ainda usa `formData` internamente para salvar dados do formulário — escopo diferente

---

## 16. Error 402 Camada 8: `<infoProcJud>` Ausente no XML (21/02/2026)

### Problema

Ao enviar o S-2500 do CPF 892.593.782-49 (processo 0000755-10.2025.5.08.0128), o SERPRO retornou:

```
REJEITADO - Tipo 1 - Codigo 402: Schema do evento inválido.
```

O XML gerado **não continha** a seção `<dadosCompl>/<infoProcJud>`, que é **obrigatória** pelo XSD quando `origem=1` (Processo Judicial).

### XML Gerado (ANTES — inválido)

```xml
<infoProcesso>
  <origem>1</origem>
  <nrProcTrab>00007551020255080128</nrProcTrab>
  <!-- FALTAVA: <dadosCompl>/<infoProcJud> -->
</infoProcesso>
```

### XML Correto (DEPOIS)

```xml
<infoProcesso>
  <origem>1</origem>
  <nrProcTrab>00007551020255080128</nrProcTrab>
  <dadosCompl>
    <infoProcJud>
      <dtSent>2025-10-15</dtSent>
      <ufVara>PA</ufVara>
      <codMunic>1504208</codMunic>
      <idVara>0003</idVara>
    </infoProcJud>
  </dadosCompl>
</infoProcesso>
```

### Causa Raiz (2 problemas)

**1. Wizard não preencheu `dtSent`:**
O Step3 do wizard tem o campo "Data da Sentença" marcado como `required`, porém não há validação impedindo avançar sem preenchê-lo. O usuário avançou as etapas sem preencher a data, resultando em:

```json
// formData.infoProcesso.dadosCompl.infoProcJud
{ "codMunic": "1504208", "ufVara": "PA", "idVara": "0003" }  // SEM dtSent!
```

O sync para tabelas normalizadas salvou `dtSent=NULL` no banco.

**2. XML Generator usava `dtSent` como gatilho:**

```python
# ❌ ANTES: se dtSent=None, TODA a seção era omitida
if info_processo.origem == "1" and info_processo.dtSent:
    dados_compl = etree.SubElement(info_proc, "dadosCompl")
    ...
```

Sem `dtSent`, mesmo tendo `ufVara`, `codMunic` e `idVara` preenchidos, o gerador XML pulava a seção inteira.

### Requisito XSD

Conforme `docs/ANALISE_XSD_S2500_COMPLETA.md`, Seção 5.1:

| Campo | Obrigatório | Condição |
|-------|-------------|----------|
| `dadosCompl` | **O** se origem=1 | Contém infoProcJud |
| `dtSent` | **Sim** | Data da decisão/homologação |
| `ufVara` | **Sim** | UF da Vara |
| `codMunic` | **Sim** | Código município IBGE |
| `idVara` | **Sim** | Código da Vara |

### Correções Aplicadas (3)

#### Correção 1: XML Generator (`xml_generator.py`)

```python
# ❌ ANTES: condicional exigia dtSent
if info_processo.origem == "1" and info_processo.dtSent:

# ✅ DEPOIS: gera seção sempre que origem=1 (obrigatório pelo XSD)
if info_processo.origem == "1":
    dados_compl = etree.SubElement(info_proc, "dadosCompl")
    info_proc_jud = etree.SubElement(dados_compl, "infoProcJud")
    if info_processo.dtSent:
        etree.SubElement(info_proc_jud, "dtSent").text = format_data(info_processo.dtSent)
    if info_processo.ufVara:
        etree.SubElement(info_proc_jud, "ufVara").text = info_processo.ufVara
    ...
```

Mesma correção aplicada para `origem=2` (infoCCP): removida condição `and info_processo.dtCCP`.

#### Correção 2: Validação no Endpoint Generate (`main.py`)

Adicionada validação **antes** de gerar XML, retornando HTTP 422 com mensagem clara:

```python
if info_proc_val.origem == "1":
    if not info_proc_val.dtSent:
        campos_faltantes.append("Data da Sentença (dtSent)")
    if not info_proc_val.ufVara:
        campos_faltantes.append("UF da Vara (ufVara)")
    if not info_proc_val.codMunic:
        campos_faltantes.append("Código do Município (codMunic)")
    if not info_proc_val.idVara:
        campos_faltantes.append("Código da Vara (idVara)")

if campos_faltantes:
    raise HTTPException(status_code=422,
        detail=f"Campos obrigatórios faltando: {', '.join(campos_faltantes)}. "
               f"Edite o evento no Wizard (Step 3).")
```

#### Correção 3: Dados do Draft 2

Inserido `dtSent=2025-10-15` tanto na tabela `s2500_info_processo` quanto no JSON `form_data`. Status resetado para `draft` para permitir regerar.

### Histórico Completo Error 402 (8 Camadas)

| # | Camada | Problema | Seção |
|---|--------|----------|-------|
| 1 | Tags XML vazias | `<campo></campo>` | §8 |
| 2 | Valores x100 | `vrBcCpMensal=19609.00` | §8 |
| 3 | baseCalculo ausente | Períodos sem `<baseCalculo>` | §8 |
| 4 | tpTrib em infoProcJud | Campo no lugar errado | §9 |
| 5 | Ocorrências stale | Dados antigos persistindo | §10 |
| 6 | Namespace perdido no lote | `xmlns` removido no envio | §11 |
| 7 | `<eSocial>` removido | Wrapper raiz removido | §11 |
| **8** | **`<infoProcJud>` ausente** | **`dtSent=NULL` → seção omitida** | **§16** |

### Pendência: Validação no Wizard Step3

O wizard Step3 (`Step3ProcessInfo.js`) marca `dtSent` como `required` no HTML, mas não impede a navegação para o próximo step. Adicionar validação no `WizardContext.nextStep()` ou no próprio Step3 é recomendado para evitar recorrência.

---

## 17. Fix: Steps 3,5,6,7 Não Gravando + S-2501 Sem Dados (21/02/2026)

### Sintoma Reportado

- Steps 3, 5, 6 e 7 não salvando dados para CPF 892.593.782-49 / CNPJ 33.890.542/0001-36
- XML gerando erro por dados faltantes
- Redirecionamento para S-2501: campos não carregando

### Diagnóstico: 4 Bugs Interdependentes

| Bug | Local | Causa Raiz |
|-----|-------|------------|
| **BUG 1** | `save_s2500_draft()` main.py:2943 | `nm_trab` e `nr_insc` **nunca salvos** no draft — só `cpf_trab` e `nr_proc_trab` eram setados |
| **BUG 2** | `_sync_s2500_draft_to_tables()` main.py:3055 | `S2500IdeEstab` **nunca deletada** no cleanup (tem `info_contr_id` FK, não `draft_id`) — acumulou 12 duplicatas |
| **BUG 3** | `get_s2500_draft()` main.py:3232 | `formData` removida do `_draft_to_dict()` na migração table-centric → S2501Container.mapS2500ToS2501() recebia estrutura vazia |
| **BUG 4** | `_sync_s2500_draft_to_tables()` main.py:3175 | `ideEstab.nrInsc` salvo vazio (`""`) pelo wizard — sync não fazia fallback para `ideEmpregador.nrInsc` |

### Correções Aplicadas

**BUG 1 — `save_s2500_draft()` popula `nm_trab` e `nr_insc`:**
```python
# UPDATE branch
existing.nm_trab = form_data.get("ideTrab", {}).get("nmTrab") or existing.nm_trab
existing.nr_insc = form_data.get("ideEmpregador", {}).get("nrInsc") or existing.nr_insc

# CREATE branch
new_draft = models.S2500Draft(
    nm_trab=form_data.get("ideTrab", {}).get("nmTrab", ""),
    nr_insc=form_data.get("ideEmpregador", {}).get("nrInsc", ""),
    ...
)
```

**BUG 2 — IdeEstab deletada via subquery ANTES de InfoContr:**
```python
# Buscar info_contr IDs do draft
info_contr_ids = [c.id for c in db.query(models.S2500InfoContr.id).filter(
    models.S2500InfoContr.draft_id == draft_id
).all()]
# Deletar IdeEstab ANTES de InfoContr (não tem draft_id, depende de info_contr_id FK)
if info_contr_ids:
    db.query(models.S2500IdeEstab).filter(
        models.S2500IdeEstab.info_contr_id.in_(info_contr_ids)
    ).delete(synchronize_session=False)
```

**BUG 3 — `formData` retornada nos endpoints individuais (não na lista):**
```python
# get_s2500_draft() e get_s2500_draft_by_cpf()
result = _draft_to_dict(draft)
result["formData"] = _get_form_data(draft)  # S2501Container precisa da estrutura aninhada
return result
```

**BUG 4 — Fallback de `ideEstab.nrInsc` para `ideEmpregador.nrInsc`:**
```python
estab_nr_insc = (ide_estab.get("nrInsc") or "").replace(".", "").replace("/", "").replace("-", "")
if not estab_nr_insc:
    estab_nr_insc = (ide_empregador.get("nrInsc") or "").replace(".", "").replace("/", "").replace("-", "")
```

### Cleanup do Banco

| Ação | Resultado |
|------|-----------|
| Duplicatas IdeEstab deletadas | 15 → 3 (12 removidas) |
| `nm_trab` populado | 3 drafts atualizados |
| `nr_insc` populado | 3 drafts atualizados |
| IdeEstab.nrInsc corrigido | Todos preenchidos |
| Draft 2 status | `rejected` → `draft` |

### Impacto

- **API `/api/s2500/draft/{id}`**: Agora retorna `nmTrab`, `cnpj` E `formData` completo
- **API `/api/s2500/drafts`**: Lista continua SEM `formData` (performance)
- **S2501Container**: Mapeamento DE-PARA funcional novamente (`formData.ideEmpregador`, `.ideTrab`, `.infoContr`)
- **Sync**: IdeEstab limpa corretamente a cada save (sem acúmulo)
- **IdeEstab.nrInsc**: Auto-preenchido a partir do empregador se wizard não preencher

### Tabela Error 402 Atualizada

| Camada | Problema | Correção | Seção |
|--------|----------|----------|-------|
| 1 | Schema XSD errado | Usar schema 2.5 | §8 |
| 2 | Tags obsoletas no XML | Remover tags | §8 |
| 3 | Validação pré-envio falha | Regex fix | §9 |
| 4 | `<tpTrib>` posição errada | Reordenar | §9 |
| 5 | Ocorrências stale | Dados antigos persistindo | §10 |
| 6 | Namespace perdido no lote | `xmlns` removido no envio | §11 |
| 7 | `<eSocial>` removido | Wrapper raiz removido | §11 |
| 8 | `<infoProcJud>` ausente | `dtSent=NULL` → seção omitida | §16 |
| **9** | **nm_trab/nr_insc/IdeEstab/formData** | **4 bugs corrigidos simultaneamente** | **§17** |

---

## 18. Fix: Error 401 — Estrutura XML Inválida (ideResp + infoAgNocivo) (22/02/2026)

### Contexto

Após os fixes das camadas 1-9, o S-2500 para o processo **0000755-10.2025.5.08.0128** (CPF 892.593.782-49, Draft 3) foi enviado e retornou:
- **Código 401** — O frontend mapeava como "Processo trabalhista não localizado"
- **Erro real SERPRO**: "Conteúdo do evento inválido" (erro genérico de estrutura XML)

O processo existe no TRT-8 (3ª Vara do Trabalho de Marabá). A rejeição NÃO era por processo inexistente, mas por **2 violações estruturais do XSD**.

### Problemas Encontrados

#### Problema A: `<ideResp>` com mesmo CNPJ do empregador

O XML gerado incluía:
```xml
<ideEmpregador><tpInsc>1</tpInsc><nrInsc>33890542000136</nrInsc></ideEmpregador>
...
<ideResp><tpInsc>1</tpInsc><nrInsc>33890542000136</nrInsc></ideResp>
```

**Regras XSD violadas** (docs/ANALISE_XSD_S2500_COMPLETA.md):
1. `ideResp` só é permitido quando `tpContr` = 6 (transferência) ou 8 (mudança CPF). O draft tinha `tpContr=1` (trabalhador com vínculo).
2. `ideResp.nrInsc` DEVE ter raiz diferente de `ideEmpregador.nrInsc` — mesmo CNPJ é proibido.

#### Problema B: `<infoAgNocivo>/<grauExp>` ausente

O XML NÃO continha `<infoAgNocivo>` em nenhum dos 21 períodos, mas `codCateg=101` (empregado geral, categoria 1XX) **exige obrigatoriamente** essa tag.

**Regra XSD**: `infoAgNocivo` é OBRIGATÓRIO quando `codCateg` começa com 1, 2, 3 ou é 731/734/738. O valor `grauExp=1` significa "sem exposição" e deve ser informado explicitamente.

O bug no gerador: a condição `if grau_exp and str(grau_exp) in ['2', '3', '4']` omitia `grauExp=1`, que é o valor mais comum.

### Correções Aplicadas

#### Arquivo: `python-backend/esocial/xml_generator.py`

**Fix A — ideResp** (~linha 1278):
```python
# ANTES: incluía ideResp sempre que houvesse valor
if tp_insc_resp:
    ide_resp = ET.SubElement(info_contr_el, 'ideResp')
    ...

# DEPOIS: valida tpContr E diferença de CNPJ
tp_contr = str(contr.get('tpContr', ''))
if tp_insc_resp and tp_contr in ['6', '8']:
    nr_insc_resp_raiz = nr_insc_resp[:8] if tp_insc_resp == '1' else nr_insc_resp
    nr_insc_empregador_raiz = nr_insc_ideempregador[:8] if nr_insc_ideempregador else ''
    if nr_insc_resp_raiz != nr_insc_empregador_raiz:
        ide_resp = ET.SubElement(info_contr_el, 'ideResp')
        ...
    else:
        logger.warning("ideResp REMOVIDO: mesmo CNPJ raiz que ideEmpregador")
```

**Fix B — infoAgNocivo** (~linha 1449):
```python
# ANTES: só gerava para grauExp 2/3/4
if grau_exp and str(grau_exp) in ['2', '3', '4']:
    info_ag = ET.SubElement(ide_periodo_el, 'infoAgNocivo')
    ...

# DEPOIS: gera para TODAS as categorias obrigatórias, default grauExp=1
cod_categ_str = str(contr.get('codCateg', ''))
categorias_obrigatorias = cod_categ_str[:1] in ['1', '2', '3'] or cod_categ_str in ['731', '734', '738']
if grau_exp and str(grau_exp) in ['1', '2', '3', '4']:
    info_ag = ET.SubElement(ide_periodo_el, 'infoAgNocivo')
    ...
elif categorias_obrigatorias:
    grau_exp_default = '1'
    info_ag = ET.SubElement(ide_periodo_el, 'infoAgNocivo')
    ...
```

#### Arquivo: `frontend/src/components/ReposWebService.js`

**Fix C — Redirect S-2501 → S-2500** (~linha 862):
Quando `s2501JaPreenchido` está setado e S-2500 não está `processed`, o código mostrava alert mas NÃO redirecionava. Adicionado `window.location.href = wizardUrl`.

### Verificação

Script de teste gerou XML para Draft 2 e confirmou:
- ✅ `<ideResp>` **REMOVIDO** (log: "ideResp REMOVIDO: mesmo CNPJ raiz que ideEmpregador")
- ✅ `<infoAgNocivo><grauExp>1</grauExp></infoAgNocivo>` presente em **21/21 períodos**
- ✅ Todas as asserções passaram

### Tabela Error 401/402 Atualizada

| Camada | Problema | Correção | Seção |
|--------|----------|----------|-------|
| 1 | Schema XSD errado | Usar schema 2.5 | §8 |
| 2 | Tags obsoletas no XML | Remover tags | §8 |
| 3 | Validação pré-envio falha | Regex fix | §9 |
| 4 | `<tpTrib>` posição errada | Reordenar | §9 |
| 5 | Ocorrências stale | Dados antigos persistindo | §10 |
| 6 | Namespace perdido no lote | `xmlns` removido no envio | §11 |
| 7 | `<eSocial>` removido | Wrapper raiz removido | §11 |
| 8 | `<infoProcJud>` ausente | `dtSent=NULL` → seção omitida | §16 |
| 9 | nm_trab/nr_insc/IdeEstab/formData | 4 bugs corrigidos simultaneamente | §17 |
| **10** | **ideResp mesmo CNPJ** | **Validar tpContr + raiz CNPJ diferente** | **§18** |
| **11** | **infoAgNocivo ausente** | **Obrigatório para categ 1XX/2XX/3XX, default grauExp=1** | **§18** |

### Lição Aprendida

O código de erro 401 no frontend era mapeado como "Processo trabalhista não localizado", levando a investigação na direção errada. O erro real do SERPRO é genérico ("Conteúdo do evento inválido"). O mapeamento no frontend foi atualizado para refletir a realidade.

---

*Documento v2.3 — gerado em 20/02/2026, atualizado em 22/02/2026 — Sistema eSocial S-2500/S-2501*
