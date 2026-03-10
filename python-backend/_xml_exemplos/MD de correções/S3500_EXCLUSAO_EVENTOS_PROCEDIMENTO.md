# S-3500 — Exclusão de Eventos do Processo Trabalhista

**Data:** 10/03/2026  
**Autor:** Assistente IA  
**Versão eSocial:** S-1.3 (leiaute simplificado)

---

## 1. O que é o S-3500

O evento **S-3500 (evtExcProcTrab)** é usado para **excluir** eventos já aceitos pelo eSocial referentes a processos trabalhistas. Ele pode excluir:

| tpEvento | Descrição |
|----------|-----------|
| `S-2500` | Processo Trabalhista |
| `S-2501` | Informações de Tributos Decorrentes de Processo Trabalhista |
| `S-2555` | (futuro) |

### Regra fundamental de dependência

> **Para excluir um S-2500, é OBRIGATÓRIO excluir primeiro o S-2501 vinculado.**  
> Caso contrário o eSocial rejeita com erro de dependência.

Ordem correta de exclusão:
```
1º → Excluir S-2501 (tributos)
2º → Excluir S-2500 (processo)
```

---

## 2. Estrutura do XML S-3500

```xml
<?xml version='1.0' encoding='UTF-8'?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtExcProcTrab/v_S_01_03_00"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <evtExcProcTrab Id="ID1059690710000002026031012215831396">
    <ideEvento>
      <tpAmb>2</tpAmb>           <!-- 1=Produção, 2=Produção Restrita -->
      <procEmi>1</procEmi>       <!-- 1=Aplicação do empregador -->
      <verProc>1.0</verProc>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>1</tpInsc>         <!-- 1=CNPJ -->
      <nrInsc>05969071</nrInsc>  <!-- 8 primeiros dígitos do CNPJ -->
    </ideEmpregador>
    <infoExclusao>
      <tpEvento>S-2500</tpEvento>
      <nrRecEvt>1.2.0000000000303602933</nrRecEvt>  <!-- RECIBO do evento a excluir -->
      <ideProcTrab>
        <nrProcTrab>10029168720245020221</nrProcTrab>  <!-- Nº processo sem pontuação -->
        <cpfTrab>52495005870</cpfTrab>                  <!-- CPF do trabalhador -->
      </ideProcTrab>
    </infoExclusao>
  </evtExcProcTrab>
</eSocial>
```

### Campos obrigatórios por tipo de exclusão

| Campo | S-2500 | S-2501 |
|-------|--------|--------|
| `tpEvento` | `S-2500` | `S-2501` |
| `nrRecEvt` | Recibo do S-2500 | Recibo do S-2501 |
| `nrProcTrab` | ✅ obrigatório | ✅ obrigatório |
| `cpfTrab` | ✅ obrigatório | — |
| `perApurPgto` | — | ✅ obrigatório (YYYY-MM) |

---

## 3. Como encontrar o Recibo (nrRecEvt) correto

O campo `nrRecEvt` é o **número do recibo** retornado pelo eSocial quando o evento original foi aceito. **NÃO confundir com o protocolo de envio.**

| Conceito | Formato | Exemplo |
|----------|---------|---------|
| **Protocolo** | `1.2.AAAAMM.0000000000XXXXXXXXX` | `1.2.202603.0000000000202209635` |
| **Recibo** | `1.2.0000000000XXXXXXXXX` | `1.2.0000000000303602933` |

### Onde encontrar o recibo

1. **Repositório XML local** — Verificar o arquivo `*_RETORNO_*.xml` do envio original e consultar o protocolo
2. **Consultar protocolo via API** — Usar o endpoint de consulta de lote do eSocial com o protocolo de envio
3. **Banco de dados** — Campo `nr_recibo` na tabela `processo_trabalhista`

### Procedimento para consultar protocolo → recibo

```python
from esocial.esocial_client import ESocialClient

client = ESocialClient(ambiente='producao_restrita')
result = client.consultar_lote(
    protocolo='1.2.202603.0000000000202209635',
    cert_path='certificados/cert_None_5514E3FA72D29DA3.pfx',
    cert_password='<senha>'
)
# result['recibos'] → ['1.2.0000000000303602933']
```

---

## 4. Fluxo de Exclusão via API do Sistema

### 4.1 Gerar XML S-3500

```
POST /api/esocial/s3500/generate
Content-Type: multipart/form-data

Parâmetros:
  tp_evento        = S-2500           (ou S-2501)
  nr_rec_evt       = 1.2.0000000000303602933
  nr_proc_trab     = 10029168720245020221
  cpf_trab         = 52495005870      (obrigatório para S-2500)
  per_apur_pgto    = 2024-10          (obrigatório para S-2501, formato YYYY-MM)
  assinante_tipo   = procuracao       (ou "titular")
  assinante_tpInsc = 1                (1=CNPJ)
  assinante_nrInsc = 05969071000110   (CNPJ da empresa outorgante)
```

**Resposta:**
```json
{
  "success": true,
  "record_id": 8,
  "xml_path": "s3500_exclusao_S2500_10029168720245020221_20260310_122158.xml"
}
```

### 4.2 Assinar XML

```
POST /api/esocial/assinar/{record_id}
Authorization: Bearer <token>
```

### 4.3 Enviar ao eSocial

```
POST /api/esocial/enviar/{record_id}
Authorization: Bearer <token>
```

**Resposta de sucesso:**
```json
{
  "protocolo": "1.2.202603.0000000000202512676"
}
```

### 4.4 Consultar resultado

Aguardar ~5 segundos e consultar o protocolo para confirmar o processamento.

---

## 5. Erros Comuns e Soluções

### Erro 157 — "Evento de Exclusão ou Retificação deverá ser do mesmo tipo"

**Causa:** O `nrRecEvt` informado pertence a um evento **de tipo diferente** do `tpEvento` declarado no S-3500. Exemplo: usar recibo de S-2200 para excluir S-2500.

**Solução:**
1. Identificar todos os protocolos de envio nos arquivos `Repositorio_XML/*RETORNO*`
2. Consultar cada protocolo para obter o recibo correto
3. Verificar qual recibo corresponde ao evento S-2500 e qual é de outros eventos

### Erro 411 — "Assinante inválido" (certificado/procuração)

**Causa:** O XML resolveu o empregador errado (ex: TRANSVICON ao invés de APPA).

**Solução:** Usar os parâmetros `assinante_tipo`, `assinante_tpInsc`, `assinante_nrInsc` para forçar a resolução do empregador correto. O `AssinanteSelector` na UI permite selecionar entre Titular e Procuração.

### Erro 106 — "Evento em duplicidade"

**Causa:** Já existe evento do mesmo tipo/objeto aceito no eSocial. Não é possível enviar outro original.

**Solução:** Excluir o evento existente (S-3500) ou retificar (indRetif=2 + nrRecibo).

### Dependência S-2501 → S-2500

O eSocial **não permite excluir S-2500 se existir S-2501 vinculado**. Sempre excluir nesta ordem:
```
1º S-2501 → 2º S-2500
```

---

## 6. Caso Real: Exclusão RAQUEL CRISTINA SANTOS (10/03/2026)

### Contexto
- **Trabalhadora:** RAQUEL CRISTINA SANTOS — CPF 52495005870
- **Empresa:** APPA SERVICOS TEMPORARIOS E EFETIVOS LTDA — CNPJ 05969071000110
- **Processo:** 1002916-87.2024.5.02.0221
- **Certificado:** CYNTHIA MORAES DE CARVALHO (procuração para APPA)
- **Ambiente:** Produção Restrita (tpAmb=2)

### Cronologia

| Hora | Ação | Resultado |
|------|------|-----------|
| 09:38 | 1º envio S-2500 | ❌ Rejeitado (erro 1774 — faltava matrícula) |
| 15:10 | Envio S-2200/S-2299 | ✅ Protocolo `202206610` → Recibo `303601305` |
| 15:15 | 2º envio S-2500 | ✅ Protocolo `202209635` → **Recibo `303602933`** |
| 15:16 | Envio S-2501 | ✅ Protocolo `202209714` → Recibo `303603408` |

### Problema
O usuário anotou o protocolo `202206610` como sendo do S-2500, mas na verdade era do S-2200/S-2299. Isso causou diversas tentativas de exclusão com erro 157.

### Resolução

**1. Exclusão do S-2501** (obrigatório primeiro):
```
Recibo usado: 1.2.0000000000303603408
Resultado: ✅ Sucesso — Protocolo 1.2.202603.0000000000202509988
Recibo exclusão: 1.2.0000000000303836376
```

**2. Exclusão do S-2500** (após S-2501 excluído):
```
Recibo usado: 1.2.0000000000303602933  ← CORRETO (encontrado via Repositorio_XML)
Resultado: ✅ Sucesso — Protocolo 1.2.202603.0000000000202512676
Recibo exclusão: 1.2.0000000000303838555
```

### Como o recibo correto foi encontrado

1. Listados todos os arquivos RETORNO em `Repositorio_XML/S2500/` filtrados por CPF `52495*`
2. Extraídos os protocolos de cada arquivo RETORNO
3. Consultados todos os protocolos S-2500 via API eSocial
4. O protocolo `202209635` retornou recibo `303602933` com sucesso (código 201)

---

## 7. Arquivos de Referência

| Arquivo | Descrição |
|---------|-----------|
| `python-backend/main.py` (linha ~2341) | Endpoint `/api/esocial/s3500/generate` |
| `python-backend/esocial/xml_generator.py` | Função `generate_s3500_xml()` |
| `python-backend/esocial/esocial_client.py` | Função `consultar_lote()` (linha ~562) |
| `frontend/src/components/ReposWebServiceS2500.js` | Modal S-3500 com AssinanteSelector (ambiente S-2500) |
| `frontend/src/components/ReposWebService.js` | Modal S-3500 com AssinanteSelector (ambiente S-2501) |
| `frontend/src/components/AssinanteSelector.js` | Componente reutilizável Titular/Procuração |

### Arquivos XML desta exclusão

```
Repositorio_XML/s3500_exclusao_S2500_10029168720245020221_20260310_122158.xml
Repositorio_XML/S2500/S2500_52495005870_1002916-87-2024-5-02-0221_20260309_151532_RETORNO_*.xml
```

---

## 8. Checklist para Exclusão de Eventos

- [ ] Identificar o **recibo** correto (NÃO o protocolo) — consultar `Repositorio_XML`
- [ ] Se excluir S-2500, verificar se existe S-2501 vinculado
- [ ] Se existir S-2501, excluí-lo **primeiro**
- [ ] Usar `AssinanteSelector` para selecionar a procuração correta (evita erro 411)
- [ ] Confirmar processamento consultando o protocolo retornado (~5s depois do envio)
- [ ] Se erro 157, o recibo provavelmente é de outro tipo de evento — revisar histórico
