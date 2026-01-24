# 🔄 CAMPOS COMPARTILHADOS S-2500 → S-2501

> **Mapeamento de campos informados no S-2500 que são solicitados novamente no S-2501**
> Sistema RealizandoPrev - Janeiro 2026

---

## 📋 OBJETIVO

Este documento identifica os campos que:
1. São **preenchidos** no evento S-2500 (Processo Trabalhista)
2. São **solicitados novamente** no evento S-2501 (Informações de Tributos)
3. Representam **a mesma informação** (mesmo significado semântico)

Estes campos são candidatos para **cache automático** entre S-2500 e S-2501.

---

## ✅ CAMPOS CONFIRMADOS COMO IDÊNTICOS

### 1. Identificação do Empregador

| # | Campo S-2500 | Campo S-2501 | Tipo | Mesmo? | Notas |
|---|--------------|--------------|------|--------|-------|
| 1 | `ideEmpregador.tpInsc` | `ideEmpregador.tplnsc` | string | ✅ **SIM** | 1=CNPJ, 2=CPF |
| 2 | `ideEmpregador.nrInsc` | `ideEmpregador.nrinsc` | string | ✅ **SIM** | 8-14 dígitos |

**Transformação**: Nenhuma (direto)

---

### 2. Identificação do Trabalhador

| # | Campo S-2500 | Campo S-2501 | Tipo | Mesmo? | Notas |
|---|--------------|--------------|------|--------|-------|
| 3 | `ideTrab.cpfTrab` | `ideTrab.cpfTrab` | string | ✅ **SIM** | 11 dígitos |

**Transformação**: Remover formatação (pontos e hífens)

---

### 3. Informações do Processo

| # | Campo S-2500 | Campo S-2501 | Tipo | Mesmo? | Notas |
|---|--------------|--------------|------|--------|-------|
| 4 | `infoProcesso.nrProcTrab` | `evtContProc.nrProcTrab` | string | ✅ **SIM** | 20 dígitos |
| 5 | `infoProcesso.origem` | `evtContProc.tpProc` | string | ✅ **SIM** | 1=Judicial, 2=CCP |
| 6 | `infoProcesso.obsProcTrab` | `evtContProc.obs` | string | ✅ **SIM** | Até 999 chars |

**Transformação**: Nenhuma (direto)

---

### 4. Período do Processo

| # | Campo S-2500 | Campo S-2501 | Tipo | Mesmo? | Notas |
|---|--------------|--------------|------|--------|-------|
| 7 | `infoContr.ideEstab.infoVlr.compIni` | `evtContProc.perprocini` | string | ✅ **SIM** | YYYY-MM → MM/YYYY |
| 8 | `infoContr.ideEstab.infoVlr.compFim` | `evtContProc.perprocfim` | string | ✅ **SIM** | YYYY-MM → MM/YYYY |

**Transformação**: Converter formato de data (YYYY-MM para MM/YYYY)

---

## 🔶 CAMPOS RELACIONADOS (Mesmo conceito, estrutura diferente)

### 5. Bases de Cálculo

| # | Campo S-2500 | Campo S-2501 | Mesmo? | Notas |
|---|--------------|--------------|--------|-------|
| 9 | `idePeriodo.baseCalculo.vrBcCpMensal` | `calculoTributos.vrBcCpMensal` | ⚠️ **PARCIAL** | Estrutura diferente |
| 10 | `idePeriodo.baseCalculo.vrBcCp13` | `calculoTributos.vrBcCp13` | ⚠️ **PARCIAL** | Estrutura diferente |

**Observação**: No S-2500 os valores estão em `idePeriodo` (por período), no S-2501 estão em `calculoTributos` (também por período). A estrutura é similar mas não idêntica.

---

### 6. Informações Adicionais

| # | Campo S-2500 | Campo S-2501 | Mesmo? | Notas |
|---|--------------|--------------|--------|-------|
| 11 | `infoContr.codCateg` | ❌ Não existe | ❌ **NÃO** | S-2501 não tem codCateg no formulário |

**IMPORTANTE**: O `codCateg` é informado no S-2500 mas **NÃO É SOLICITADO** no formulário S-2501. Porém é uma informação valiosa que pode ser usada para validações internas.

---

## 📊 TABELA RESUMO DE MAPEAMENTO

```
┌────────────────────────────────────────────────────────────────────────────┐
│                    MAPEAMENTO S-2500 → S-2501                              │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  S-2500                              S-2501                                │
│  ─────────────────────────────────   ───────────────────────────────────  │
│                                                                            │
│  ideEmpregador.tpInsc ───────────────▶ ideEmpregador.tplnsc               │
│  ideEmpregador.nrInsc ───────────────▶ ideEmpregador.nrinsc               │
│                                                                            │
│  ideTrab.cpfTrab ────────────────────▶ ideTrab.cpfTrab                    │
│                                                                            │
│  infoProcesso.nrProcTrab ────────────▶ evtContProc.nrProcTrab             │
│  infoProcesso.origem ────────────────▶ evtContProc.tpProc                 │
│  infoProcesso.obsProcTrab ───────────▶ evtContProc.obs                    │
│                                                                            │
│  infoVlr.compIni ────────────────────▶ evtContProc.perprocini (MM/YYYY)   │
│  infoVlr.compFim ────────────────────▶ evtContProc.perprocfim (MM/YYYY)   │
│                                                                            │
│  infoContr.codCateg ─────────────────▶ (CACHE - não exibido no form)      │
│  infoContr.matricula ────────────────▶ (CACHE - não exibido no form)      │
│  infoContr.tpContr ──────────────────▶ (CACHE - não exibido no form)      │
│                                                                            │
│  ideTrab.nmTrab ─────────────────────▶ (CACHE - display only)             │
│  ideTrab.dtNascto ───────────────────▶ (CACHE - display only)             │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
```

---

## 🎯 CAMPOS PARA CACHE AUTOMÁTICO

### Prioridade ALTA (Evita redigitação obrigatória)

| Campo | Motivo |
|-------|--------|
| `cpfTrab` | Chave principal do trabalhador |
| `nrProcTrab` | Identificação única do processo |
| `tpInsc/nrInsc` | Identificação do empregador |
| `origem/tpProc` | Tipo do processo |

### Prioridade MÉDIA (Informação útil)

| Campo | Motivo |
|-------|--------|
| `compIni/perprocini` | Período inicial |
| `compFim/perprocfim` | Período final |
| `obsProcTrab/obs` | Observações |

### Prioridade BAIXA (Cache interno)

| Campo | Motivo |
|-------|--------|
| `codCateg` | Validações internas |
| `matricula` | Referência |
| `nmTrab` | Display apenas |
| `dtNascto` | Display apenas |

---

## ⚠️ CAMPOS QUE NÃO SÃO COMPARTILHADOS

### Campos exclusivos do S-2500 (não existem no S-2501)

| Campo S-2500 | Motivo |
|--------------|--------|
| `ideEvento.indRetif` | S-2501 tem próprio indicador |
| `ideEvento.tpAmb` | S-2501 tem próprio ambiente |
| `ideEvento.nrRecibo` | Recibo específico do evento |
| `dadosCompl.infoProcJud.*` | Dados judiciais específicos |
| `infoCompl.*` | Dados contratuais detalhados |
| `infoVinc.*` | Informações do vínculo |
| `infoDeslig.*` | Informações de desligamento |
| `infoFGTS.*` | Dados de FGTS |

### Campos exclusivos do S-2501 (não existem no S-2500)

| Campo S-2501 | Motivo |
|--------------|--------|
| `perApurPgto` | Período específico de pagamento |
| `ideSeqProc` | Sequencial do S-2501 |
| `calculoTributos.*` | Cálculos de tributos |
| `infoCRContrib.*` | Códigos de receita |
| `infoCRIRRF.*` | IRRF |
| `infoIR.*` | Imposto de renda |
| `infoRRA.*` | RRA |
| `rendIsen0561.*` | Rendimentos isentos |
| `dedDepen.*` | Deduções dependentes |
| `penAlim.*` | Pensão alimentícia |
| `infoProcRet.*` | Processo retenção |
| `infoValores.*` | Valores específicos |
| `parcelamentos.*` | Controle parcelamento |

---

## 🔄 IMPLEMENTAÇÃO DO CACHE

### Collection MongoDB: `s2500_worker_cache`

```javascript
{
  // Chaves
  "cpf": "12345678901",
  "company_id": 1,
  
  // CAMPOS COMPARTILHADOS (do S-2500)
  "tpInsc": "1",                    // → ideEmpregador.tplnsc
  "nrInsc": "12345678000199",       // → ideEmpregador.nrinsc
  "nrProcTrab": "0001234-20.2025.5.02.0001",  // → evtContProc.nrProcTrab
  "origem": "1",                    // → evtContProc.tpProc
  "obsProcTrab": "Observação...",   // → evtContProc.obs
  "compIni": "2020-01",             // → evtContProc.perprocini (converter)
  "compFim": "2024-12",             // → evtContProc.perprocfim (converter)
  
  // CAMPOS PARA CACHE INTERNO (não exibidos no S-2501)
  "codCateg": "101",                // Para validações
  "matricula": "EMP001",            // Referência
  "tpContr": "1",                   // Tipo contrato
  
  // CAMPOS DISPLAY ONLY
  "nmTrab": "João da Silva",        // Para exibir nome
  "dtNascto": "1990-05-15",         // Para exibir data
  
  // Metadados
  "cached_at": ISODate(),
  "expires_at": ISODate() + 90 dias,
  "source": "S-2500"
}
```

### Endpoint para S-2501 buscar cache

```
GET /api/s2500/cache/{cpf}?company_id={id}

Response:
{
  "found": true,
  "data": {
    // Campos para auto-preenchimento no S-2501
    "tplnsc": "1",
    "nrinsc": "12345678000199",
    "tpProc": "1",
    "nrProcTrab": "0001234-20.2025.5.02.0001",
    "obs": "Observação...",
    "perprocini": "01/2020",   // Já convertido para formato S-2501
    "perprocfim": "12/2024",   // Já convertido para formato S-2501
    
    // Campos display
    "nmTrab": "João da Silva",
    "codCateg": "101"
  }
}
```

---

## ✅ CHECKLIST DE INTEGRAÇÃO

- [x] Identificar campos compartilhados ✓
- [x] Criar collection MongoDB `s2500_worker_cache`
- [x] Implementar cache automático no `save_s2500_draft`
- [x] Criar endpoint `GET /api/s2500/cache/{cpf}`
- [ ] Integrar cache no formulário S-2501 (futuro)
- [ ] Converter formatos de data automaticamente
- [ ] Exibir dados em cache com indicador visual

---

## 📊 ESTATÍSTICAS

| Métrica | Valor |
|---------|-------|
| Total campos S-2500 | ~70 |
| Total campos S-2501 | ~70 |
| Campos compartilhados (idênticos) | 8 |
| Campos relacionados (parcial) | 2 |
| Campos para cache interno | 5 |
| **Taxa de compartilhamento** | **~11%** |

---

*Documento gerado para integração S-2500 → S-2501*
*RealizandoPrev - Janeiro 2026*
