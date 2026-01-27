# Relatório Técnico - Erro 142 S-2500 eSocial

**Data:** 26/01/2026  
**Evento:** S-2500 (evtProcTrab - Processo Trabalhista)  
**Ambiente:** Produção Restrita (Homologação)  
**Erro Persistente:** Código 142

---

## 📋 Descrição do Problema

Todos os XMLs S-2500 gerados e assinados são **consistentemente rejeitados** pelo eSocial com o erro:

```
142: Assinatura do evento inválida. A assinatura do evento deverá ser 
realizada sobre todo documento Xml (Atributo 'URI' dever ser vazio).
```

**Importante:** O mesmo certificado digital, processo de assinatura e código funcionam **perfeitamente para eventos S-2501**, que são aceitos sem erros.

---

## 🔧 Alterações Realizadas (Tentativas de Correção)

### 1️⃣ **Ajuste de Namespace - xmlns:xsi**
- **Arquivo:** `frontend/src/components/wizard/Step8XMLGeneration.js`
- **Linha:** ~126
- **Alteração:** Adicionado `xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"` ao elemento raiz `<eSocial>`
- **Motivo:** S-2501 aceito possui este namespace; S-2500 inicial não tinha
- **Resultado:** ❌ Erro 142 persistiu

**Antes:**
```xml
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_02_00">
```

**Depois:**
```xml
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_02_00" 
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
```

---

### 2️⃣ **Atualização da Versão do Schema**
- **Arquivo:** `frontend/src/components/wizard/Step8XMLGeneration.js`
- **Linha:** ~126
- **Alteração:** Namespace atualizado de `v_S_01_02_00` para `v_S_01_03_00`
- **Motivo:** Testar versão mais recente do schema para ambiente de homologação
- **Resultado:** ❌ Erro 142 persistiu

**Antes:**
```xml
xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_02_00"
```

**Depois:**
```xml
xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00"
```

---

### 3️⃣ **Tentativa de URI Vazia (Não Implementada)**
- **Arquivo:** `python-backend/esocial/xml_signer.py`
- **Tentativa:** Implementar `reference_uri=''` (vazio) conforme mensagem de erro
- **Resultado:** ❌ Biblioteca `signxml` falha com erro: `"Unable to resolve reference URI: #"`
- **Conclusão:** URI vazia quebra o padrão XMLDSig e não pode ser implementada com a biblioteca atual

---

## 🔍 Análise Técnica Comparativa

### Comparação S-2500 (REJEITADO) vs S-2501 (ACEITO)

Ambos os XMLs foram **assinados com o mesmo certificado** e **mesmo código Python**:

| Aspecto | S-2500 (Rejeitado) | S-2501 (Aceito) |
|---------|-------------------|-----------------|
| **URI Signature** | `URI="#ID1955917230001192026012702004106937"` | `URI="#ID0140075666920260110191727"` |
| **Canonicalização** | `http://www.w3.org/TR/2001/REC-xml-c14n-20010315` | `http://www.w3.org/TR/2001/REC-xml-c14n-20010315` |
| **Algoritmo Assinatura** | `rsa-sha256` | `rsa-sha256` |
| **Algoritmo Digest** | `sha256` | `sha256` |
| **Certificado** | AC SAFEWEB RFB v5 (mesmo) | AC SAFEWEB RFB v5 (mesmo) |
| **Transforms** | Enveloped + C14N | Enveloped + C14N |
| **Namespace xsi** | ✅ Presente | ✅ Presente |
| **Versão Schema** | v_S_01_03_00 | v_S_01_03_00 |
| **Resultado eSocial** | ❌ Erro 142 | ✅ Aceito |

### Estrutura da Assinatura (Idêntica em Ambos)

```xml
<ds:Signature xmlns:ds="http://www.w3.org/2000/09/xmldsig#">
  <ds:SignedInfo>
    <ds:CanonicalizationMethod Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
    <ds:SignatureMethod Algorithm="http://www.w3.org/2001/04/xmldsig-more#rsa-sha256"/>
    <ds:Reference URI="#ID...">  <!-- ⚠️ MESMO FORMATO EM AMBOS -->
      <ds:Transforms>
        <ds:Transform Algorithm="http://www.w3.org/2000/09/xmldsig#enveloped-signature"/>
        <ds:Transform Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
      </ds:Transforms>
      <ds:DigestMethod Algorithm="http://www.w3.org/2001/04/xmlenc#sha256"/>
      <ds:DigestValue>...</ds:DigestValue>
    </ds:Reference>
  </ds:SignedInfo>
  <ds:SignatureValue>...</ds:SignatureValue>
  <ds:KeyInfo>...</ds:KeyInfo>
</ds:Signature>
```

---

## 📊 Evidências Técnicas

### Arquivo S-2500 Rejeitado (Exemplo)
```
Repositorio_XML/S2500/S2500_37152942803_1001673-62-2024-5-02-0010_20260126_230051_ASSINADO.xml
```

### Arquivo S-2501 Aceito (Exemplo)
```
Repositorio_XML/S2501_01400756669_0010523-63.2023.5.03.0032_20260110_191728_ASSINADO.xml
```

### Código de Assinatura (Mesmo para Ambos)
- **Arquivo:** `python-backend/esocial/xml_signer.py`
- **Biblioteca:** `signxml` (padrão XMLDSig)
- **Método:** `XMLSigner.sign()` com `reference_uri='#' + evento_id`

---

## 🎯 Conclusão

1. **A assinatura está tecnicamente correta** - Segue padrão XMLDSig e funciona para S-2501
2. **A mensagem de erro é contraditória** - Pede URI vazia, mas S-2501 aceito usa URI com ID
3. **Não há diferença técnica** entre as assinaturas S-2500 e S-2501 geradas
4. **URI vazia não pode ser implementada** - Quebra padrão XMLDSig e biblioteca signxml

---

## 🚨 Recomendação: Contatar Suporte Técnico eSocial

### Informações para Fornecer ao Suporte

**1. Descrição do Problema:**
- Evento S-2500 consistentemente rejeitado com erro 142
- Mesmo certificado e processo funcionam para S-2501
- Erro persiste após ajustes de namespace e versão do schema

**2. Exemplos de Arquivos:**
- ✅ S-2501 aceito: `S2501_01400756669_0010523-63.2023.5.03.0032_20260110_191728_ASSINADO.xml`
- ❌ S-2500 rejeitado: `S2500_37152942803_1001673-62-2024-5-02-0010_20260126_230051_ASSINADO.xml`

**3. Certificado Digital:**
- Tipo: A1 (.pfx)
- Autoridade: AC SAFEWEB RFB v5
- Titular: CYNTHIA MORAES DE CARVALHO:09332337870

**4. Ambiente:**
- URL: https://webservices.producaorestrita.esocial.gov.br
- Tipo: Produção Restrita (Homologação)
- Data dos testes: 26/01/2026

**5. Pergunta Específica ao Suporte:**
> "O evento S-2500 está sendo rejeitado com erro 142 (URI deve ser vazio), 
> mas o atributo URI='#ID...' é padrão XMLDSig e funciona perfeitamente para 
> S-2501. Existe alguma diferença de validação específica para S-2500? 
> Como deve ser implementada a assinatura digital para este evento?"

---

## 📁 Arquivos Modificados no Projeto

### Frontend
- `frontend/src/components/wizard/Step8XMLGeneration.js`
  - Linha ~126: Namespace com xmlns:xsi
  - Linha ~126: Versão schema v_S_01_03_00

### Backend
- `python-backend/esocial/xml_signer.py`
  - Mantido: `reference_uri='#' + evento_id` (padrão XMLDSig)

---

## 📞 Canais de Suporte eSocial

1. **Portal eSocial:** https://www.gov.br/esocial
2. **Central de Atendimento:** Através do portal do empregador
3. **Fórum Técnico:** Comunidade de desenvolvedores eSocial

---

**Documento gerado em:** 26/01/2026  
**Responsável técnico:** Sistema eSocial S-2500/S-2501  
**Status:** Aguardando orientação do suporte técnico eSocial

Mensagem de Retorno do S-2500
localhost:3000 diz
X Evento REJEITADO pelo eSocial!
Motivo(s):
142: Assinatura do evento inválida. A assinatura do evento deverá ser
realizada sobre todo documento Xml (Atributo 'URI' dever ser vazio).
OK
