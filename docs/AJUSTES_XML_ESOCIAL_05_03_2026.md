# 🔧 Ajustes XML eSocial — 05 de Março de 2026

> **Sessão de correções para aceitação dos eventos S-2500 e S-2501 na Produção Restrita (tpAmb=2)**  
> Trabalhador de teste: CPF 12754380833 (SILVIO), Matrícula SILVIO20180205, worker_id=7

---

## 📋 Resumo dos Ajustes

| # | Evento | Erro eSocial | Arquivo Modificado | Status |
|---|--------|-------------|-------------------|--------|
| 1 | S-2501 | Erro 632 — Grupo duplicado `infoCRContrib` | `xml_generator.py` | ✅ Corrigido |
| 2 | S-2501 | Erro 2 — Campo `vrRendTrib13` não pode ser preenchido | `xml_generator.py` | ✅ Corrigido |
| 3 | S-2501 | NoneType em `dtenvio` | `comparador_dados.py` | ✅ Corrigido |
| 4 | S-2500/S-2501 | "Código não catalogado" no modal de debug | `ReposWebService.js`, `ReposWebServiceS2500.js` | ✅ Corrigido |
| 5 | S-2500 | Tabela do Repositório excedendo largura da tela | `ReposWebServiceS2500.js`, `WizardS2500.js` | ✅ Corrigido |

**Resultado final:** Ambos S-2500 e S-2501 aceitos pelo eSocial (Processado com Sucesso).

---

## 1. ✅ Erro 632 — Grupos Duplicados `infoCRContrib` no S-2501

### Problema
O eSocial retornou **erro 632**: *"Já existe no evento um grupo com mesma chave de identificação"*.

Dentro de cada `<calcTrib>`, os elementos `<infoCRContrib>` estavam duplicados — o mesmo `tpCR` aparecia duas vezes porque o código adicionava dados de **duas fontes** simultaneamente:
- Tabela `ResultCalc` (cálculo automático)
- Tabela `InfoCRContrib` (lançamento manual)

### Regra de Negócio Adotada

As três fontes de dados para `infoCRContrib` são **mutuamente exclusivas** por CPF:

| Prioridade | Fonte | Descrição | Cenário |
|-----------|-------|-----------|---------|
| 1ª | `parcelamento` | Cálculo automático parcelado | Gera múltiplos XMLs (parcelas) |
| 2ª | `ResultCalc` | Cálculo automático 100% | XML único, sem parcelamento |
| 3ª | `InfoCRContrib` | Lançamento manual | Quando não há cálculo automático |

### Correção

**Arquivo:** `python-backend/esocial/xml_generator.py` (~linha 632)

```python
# Determinar fonte de dados: cálculo automático (ResultCalc) tem prioridade
# sobre lançamento manual (InfoCRContrib). São mutuamente exclusivos.
usa_result_calc = db.query(models.ResultCalc).filter(
    models.ResultCalc.cpf == cpf_trab,
    models.ResultCalc.proceso == processo
).first() is not None

if usa_result_calc:
    # Usar APENAS ResultCalc
    result_calc = db.query(models.ResultCalc).filter(...)
    for rc in result_calc:
        etree.SubElement(calc_trib_elem, "infoCRContrib", 
                         tpCR=str(rc.tpCR), vrCR=format_decimal(rc.vrCR))
else:
    # Usar APENAS InfoCRContrib (manual)
    for info_cr in info_cr_contribs:
        etree.SubElement(calc_trib_elem, "infoCRContrib",
                         tpCR=str(info_cr.tpCR), vrCR=format_decimal(info_cr.vrCR))
```

### Verificação
- SILVIO: `has_installment=0`, `ResultCalc` count=42 → Usa ResultCalc exclusivamente
- Nenhum `tpCR` duplicado no XML gerado

---

## 2. ✅ Erro 2 — Campo `vrRendTrib13` com Valor Zero

### Problema
O eSocial retornou **erro 2**: *"O campo não pode ser preenchido: Valor do rendimento tributável do Imposto de Renda referente ao 13º salário - Tributação exclusiva."*

No bloco `<infoIR>`, campos com valor `0.00` estavam sendo incluídos no XML porque a condição usava `is not None` ao invés de `> 0`. O eSocial rejeita campos de IR preenchidos com zero.

### Correção

**Arquivo:** `python-backend/esocial/xml_generator.py` (~linha 800)

**Antes:**
```python
if info_ir.vrRendTrib13 is not None:
    info_ir_elem.set("vrRendTrib13", format_decimal(...))
```

**Depois:**
```python
if info_ir.vrRendTrib13 is not None and float(info_ir.vrRendTrib13) > 0:
    info_ir_elem.set("vrRendTrib13", format_decimal(...))
```

Campos afetados (todos no bloco `infoIR` da seção sem parcelamento):
- `vrJurosMora`, `vrJurosMora13`
- `vrPrevOficial`, `vrPrevOficial13`
- `vrRendTrib`, `vrRendTrib13`
- `vrRendMoleGrave`, `vrRendMoleGrave13`
- `vrRendIsen65`, `vrRendIsen65Dec`
- `vrRendIsenNTrib`

> **Nota:** A seção de parcelamento já utilizava `> 0` corretamente. A correção alinhou a seção sem parcelamento ao mesmo padrão.

---

## 3. ✅ NoneType em `dtenvio` no Comparador de Dados

### Problema
Ao comparar dados para decidir se o XML precisa ser regenerado, o `comparador_dados.py` chamava `.strftime()` em `ultimo_envio.dtenvio` que poderia ser `None`, gerando `AttributeError`.

### Correção

**Arquivo:** `python-backend/esocial/comparador_dados.py` (linhas 538 e 669)

```python
# Antes
'ultimo_envio': ultimo_envio.dtenvio.strftime('%d/%m/%Y %H:%M')

# Depois
'ultimo_envio': ultimo_envio.dtenvio.strftime('%d/%m/%Y %H:%M') if ultimo_envio and ultimo_envio.dtenvio else 'N/A'
```

Corrigido em dois pontos: retorno de "XML anterior não encontrado" e retorno de resultado da comparação.

---

## 4. ✅ Catálogo de Códigos de Erro eSocial no Frontend

### Problema
O modal de debug do Repositório WebService exibia **"Código não catalogado"** para diversos códigos retornados pelo eSocial, tanto para erros quanto para sucesso.

### Correção

**Arquivos:** `ReposWebService.js` e `ReposWebServiceS2500.js`

Adicionados ao dicionário `catalogoErros`:

| Código | Descrição | Origem |
|--------|-----------|--------|
| `2` | Campo não pode ser preenchido | Retorno S-2501 (vrRendTrib13) |
| `17` | Informações do contribuinte divergentes | Validação cadastral |
| `170` | Já existe evento com igual conteúdo | Duplicidade |
| `553` | Período de apuração inválido | Validação temporal |
| `632` | Grupo com mesma chave já existe | Duplicidade infoCRContrib |
| `1774` | Valor informado diverge do calculado | Validação cálculo |
| `1964` | Processo trabalhista não encontrado | S-2500 não enviado |
| `5501` | Retorno do totalizador S-5501 | Processamento retorno |
| `999` | Processamento genérico com sucesso | Sucesso sem código numérico |

O código `999` foi necessário porque a mensagem de sucesso *"Processado com sucesso"* não contém número, então a regex de extração retorna `'999'` como fallback.

---

## 5. ✅ Layout do Repositório WebService S-2500

### Problema
A tabela do Repositório WebService do S-2500 excedia a largura do formulário (scrollbar horizontal na página inteira), enquanto o S-2501 ficava contido com scrollbar interno.

### Causa Raiz
Duas causas combinadas:

**A) Colunas mais largas que o necessário:**

| Coluna | Antes | Depois |
|--------|-------|--------|
| ID | 60px | 40px |
| CNPJ / CPF | 130px | 110px |
| CPF | 120px | 110px |
| Processo | 160px | 140px |
| Recibo | 120px | 100px |
| **Total** | **~1190px** | **~1100px** |

**B) Componente dentro de `<fieldset>`:**

No Wizard S-2500, o `Step8Repository` (que renderiza `ReposWebServiceS2500`) era colocado dentro de um `<fieldset>`. Nos browsers, `<fieldset>` tem `min-width: min-content` por padrão, impedindo que o conteúdo encolha abaixo do tamanho natural.

No S-2501 (MainForm.js), o `ReposWebService` é renderizado **fora** do fieldset.

### Correção

**Arquivo:** `frontend/src/components/wizard/WizardS2500.js` (~linha 400)

```jsx
{/* Antes: sempre dentro do fieldset */}
<fieldset disabled={!isEditing && currentStep <= 4}>
    <legend>...</legend>
    {renderStep()}    {/* Step8Repository ficava aqui */}
</fieldset>

{/* Depois: Repositório fora do fieldset */}
{currentStep !== 6 ? (
    <fieldset disabled={!isEditing && currentStep <= 4}>
        <legend>...</legend>
        {renderStep()}
    </fieldset>
) : (
    renderStep()    {/* Step8Repository renderizado diretamente */}
)}
```

**Arquivo:** `frontend/src/components/ReposWebServiceS2500.js` (~linha 1366)

Larguras das colunas `<th>` reduzidas conforme tabela acima.

---

## 📁 Arquivos Modificados — Resumo

| Arquivo | Alterações |
|---------|-----------|
| `python-backend/esocial/xml_generator.py` | Lógica de prioridade ResultCalc vs InfoCRContrib; condição `> 0` nos campos infoIR |
| `python-backend/esocial/comparador_dados.py` | Null-check em `ultimo_envio.dtenvio` (2 pontos) |
| `frontend/src/components/ReposWebService.js` | 9 novos códigos no `catalogoErros` |
| `frontend/src/components/ReposWebServiceS2500.js` | 9 novos códigos no `catalogoErros` + larguras de colunas reduzidas |
| `frontend/src/components/wizard/WizardS2500.js` | Renderização do Step8 fora do `<fieldset>` |

---

## 🏁 Status Final

| Evento | Status eSocial | Observação |
|--------|---------------|------------|
| **S-2500** | ✅ Processado com Sucesso | tpContr=1, indContr=S |
| **S-2501** | ✅ Processado com Sucesso | S-5501 (totalizador) baixado automaticamente |
