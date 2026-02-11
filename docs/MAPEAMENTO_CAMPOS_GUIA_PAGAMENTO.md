# Mapeamento de Campos - Guia de Pagamento eSocial

## Fonte de Dados

### SQLite (s2501.db) - Dados de Tributação
```
Tabelas principais:
- evt_cont_procs (cabeçalho do processo)
- calc_tribs (períodos de cálculo)
- info_cr_contribs (códigos de receita)
- calcAuto100_correc (correção header)
- calcAuto100_correc_detalhes (correção detalhes)
- parcelamento (se houver parcelamento)
```

### MongoDB (esocial_system) - Dados do Processo Judicial
```
Collection: s2500_events
Campos principais:
- ideEvento
- ideEmpregador
- ideProcesso
- dadosProcesso
- infoProcJudTerceiros
```

## Estrutura da Guia de Pagamento

### 1️⃣ CABEÇALHO

| Campo Guia | Origem | Tabela/Collection | Campo | Observação |
|------------|--------|-------------------|-------|------------|
| **Contribuinte** | MongoDB | s2500_events | `ideEmpregador.nrInscContrib` | CNPJ/CPF |
| **Nome/Razão Social** | MongoDB | s2500_events | `ideEmpregador.nmRazao` | - |
| **Processo** | SQLite | evt_cont_procs | `proceso` | Número do processo |
| **Data Sentença** | MongoDB | s2500_events | `dadosProcesso.dtSentenca` | - |
| **Origem** | MongoDB | s2500_events | `dadosProcesso.origem` | 1-TRAB, 2-CIV, 3-PREV, etc |

### 2️⃣ TRABALHADOR

| Campo Guia | Origem | Tabela/Collection | Campo | Observação |
|------------|--------|-------------------|-------|------------|
| **CPF** | SQLite | evt_cont_procs | `cpf` | - |
| **Nome** | MongoDB | s2500_events | `dadosProcesso.trabalhador.nmTrab` | - |
| **Matrícula** | MongoDB | s2500_events | `dadosProcesso.infoTrabalhador.matricula` | - |
| **Categoria** | MongoDB | s2500_events | `dadosProcesso.infoTrabalhador.codCateg` | - |

### 3️⃣ COMPETÊNCIAS E VALORES

| Campo Guia | Origem | Tabela/Collection | Campo | Observação |
|------------|--------|-------------------|-------|------------|
| **Período (Competência)** | SQLite | calcAuto100_correc_detalhes | `perRef` | MM/AAAA |
| **Código Receita** | SQLite | calcAuto100_correc_detalhes | `codigo_receita` | 108251, 113851, etc |
| **Tipo Contribuição** | SQLite | calcAuto100_correc_detalhes | `tipo_contribuicao` | INSS, GILRAT, etc |
| **Descrição** | Lookup | - | Mapeamento códigos | Conforme tabela RFB |
| **Base Cálculo** | SQLite | info_cr_contribs | `vrBcCR` | Valor original |
| **Alíquota** | Calculado | - | `(vrCR_original / vrBcCR) * 100` | % |
| **Valor Original** | SQLite | calcAuto100_correc_detalhes | `vrCR_original` | Principal |
| **% SELIC** | SQLite | calcAuto100_correc_detalhes | `percentual_selic` | % acumulado |
| **Valor Juros** | SQLite | calcAuto100_correc_detalhes | `valor_juros` | SELIC |
| **Valor Multa** | SQLite | calcAuto100_correc_detalhes | `valor_multa` | Mora |
| **Valor Atualizado** | SQLite | calcAuto100_correc_detalhes | `vrCR_atualizado` | Total |
| **Vencimento** | SQLite | calcAuto100_correc_detalhes | `vencimento_original` | Dia 20 |
| **Dias Atraso** | SQLite | calcAuto100_correc_detalhes | `dias_atraso` | Até data pagamento |

### 4️⃣ TOTALIZADORES

| Campo Guia | Origem | Tabela/Collection | Campo | Observação |
|------------|--------|-------------------|-------|------------|
| **Total Principal** | SQLite | calcAuto100_correc | `total_principal` | Soma todos tributos |
| **Total Juros** | SQLite | calcAuto100_correc | `total_juros` | SELIC |
| **Total Multa** | SQLite | calcAuto100_correc | `total_multa` | Mora |
| **Total Geral** | SQLite | calcAuto100_correc | `total_atualizado` | Principal + Juros |
| **Quantidade Tributos** | SQLite | calcAuto100_correc | `total_tributos` | Contador |

### 5️⃣ PARCELAMENTO (se aplicável)

| Campo Guia | Origem | Tabela/Collection | Campo | Observação |
|------------|--------|-------------------|-------|------------|
| **Parcela** | SQLite | parcelamento | `parcela` | 1/28, 2/28, etc |
| **Vencimento Parcela** | SQLite | parcelamento | `mesano_pagto` | Data vencimento |
| **Valor Parcela** | SQLite | parcelamento | `valor_parcela` | Valor a pagar |
| **Juros Parcelamento** | SQLite | parcelamento | `valor_juros` | SELIC sobre parcela |
| **Total Parcela** | Calculado | - | `valor_parcela + valor_juros` | - |

## Query SQL para Guia Completa

```sql
-- Header da Guia
SELECT 
    c.cpf,
    c.proceso,
    c.total_tributos,
    c.total_principal,
    c.total_juros,
    c.total_multa,
    c.total_atualizado,
    c.calculado_em
FROM calcAuto100_correc c
WHERE c.evt_cont_proc_id = ?;

-- Detalhes por Competência
SELECT 
    d.perRef,
    d.codigo_receita,
    d.tipo_contribuicao,
    d.vrCR_original,
    d.percentual_selic,
    d.dias_atraso,
    d.valor_juros,
    d.valor_multa,
    d.vrCR_atualizado,
    d.vencimento_original,
    ic.vrBcCR as base_calculo,
    ct.perApurPgto
FROM calcAuto100_correc_detalhes d
JOIN info_cr_contribs ic ON d.info_cr_contrib_id = ic.id
JOIN calc_tribs ct ON d.calc_trib_id = ct.id
WHERE d.calc_auto100_correc_id = ?
ORDER BY d.perRef, d.codigo_receita;
```

## Query MongoDB para Dados do Processo

```javascript
db.s2500_events.findOne({
    "ideProcesso.nrProcTrab": "numero_processo"
}, {
    "ideEmpregador": 1,
    "dadosProcesso": 1,
    "ideProcesso": 1
})
```

## Exemplo de JSON para Geração da Guia

```json
{
  "cabecalho": {
    "contribuinte": "12345678000195",
    "razaoSocial": "EMPRESA EXEMPLO LTDA",
    "processo": "1234567-89.2020.5.02.0001",
    "dataSentenca": "2023-05-15",
    "origem": "Justiça do Trabalho"
  },
  "trabalhador": {
    "cpf": "12345678900",
    "nome": "João da Silva",
    "matricula": "123456",
    "categoria": "101"
  },
  "competencias": [
    {
      "periodo": "10/2017",
      "vencimento": "2017-11-20",
      "tributos": [
        {
          "codigo": "108251",
          "tipo": "INSS",
          "descricao": "INSS Segurado Empregado",
          "baseCalculo": 1364.00,
          "aliquota": 11.00,
          "valorOriginal": 150.04,
          "selicPercentual": 69.74,
          "valorJuros": 104.64,
          "valorMulta": 0.00,
          "valorAtualizado": 254.68,
          "diasAtraso": 2995
        }
      ]
    }
  ],
  "totalizadores": {
    "totalPrincipal": 5000.00,
    "totalJuros": 3487.00,
    "totalMulta": 0.00,
    "totalGeral": 8487.00,
    "quantidadeTributos": 4
  },
  "parcelamento": {
    "ativo": true,
    "parcelas": [
      {
        "numero": 1,
        "vencimento": "2026-02-28",
        "valorParcela": 303.11,
        "valorJuros": 0.00,
        "valorTotal": 303.11
      }
    ]
  }
}
```

## ✅ Próximos Passos

1. **Criar endpoint API** `/api/guia/gerar/{evt_cont_proc_id}`
2. **Implementar agregação** de dados SQLite + MongoDB
3. **Criar template PDF** para guia
4. **Adicionar QR Code** para validação
5. **Incluir informações bancárias** para pagamento

## 📌 Observações

- ✅ Todas as tabelas necessárias já existem e estão sendo populadas
- ✅ Relacionamentos entre tabelas estão corretos
- ✅ Dados de correção (SELIC, multa) estão disponíveis
- ⚠️ Precisa integrar MongoDB para dados completos do processo
