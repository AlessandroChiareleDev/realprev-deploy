# MD2 — Formatação XML e Endpoints de Geração/Envio eSocial

> **Gerado em**: Julho 2025  
> **Revisões**: 3x (xml_generator.py, xml_signer.py, esocial_client.py, main.py)  
> **Foco**: Estrutura completa dos XMLs, endpoints para geração, assinatura, envio e retorno

---

## Sumário

1. [Visão Geral do Ciclo XML](#1-visão-geral-do-ciclo-xml)
2. [Arquivos do Ecossistema XML](#2-arquivos-do-ecossistema-xml)
3. [S-2500 — XML Processo Trabalhista](#3-s-2500--xml-processo-trabalhista)
4. [S-2501 — XML Informações de Tributos](#4-s-2501--xml-informações-de-tributos)
5. [S-3500 — XML Exclusão de Eventos](#5-s-3500--xml-exclusão-de-eventos)
6. [S-2555 — XML Consolidação de Tributos](#6-s-2555--xml-consolidação-de-tributos)
7. [S-5501 — XML de Retorno (Governo)](#7-s-5501--xml-de-retorno-governo)
8. [Assinatura Digital](#8-assinatura-digital)
9. [Envio SOAP ao WebService](#9-envio-soap-ao-webservice)
10. [Validação XSD](#10-validação-xsd)
11. [Endpoints de Dados para Alimentar XML](#11-endpoints-de-dados-para-alimentar-xml)
12. [Mapeamento Completo: Dados → XML](#12-mapeamento-completo-dados--xml)

---

## 1. Visão Geral do Ciclo XML

```
┌─────────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│  GENERATE   │────→│  SIGN    │────→│  SEND    │────→│ QUERY    │────→│  PARSE   │
│  xml_       │     │  xml_    │     │ esocial_ │     │ esocial_ │     │ s5501_   │
│  generator  │     │  signer  │     │ client   │     │ client   │     │ parser   │
└─────────────┘     └──────────┘     └──────────┘     └──────────┘     └──────────┘
  DB/JSON →           lxml +           SOAP 1.1         SOAP 1.1        lxml xpath
  lxml etree          .pfx cert        requests         requests        → DB
  → .xml              RSA-SHA256       mutual TLS       cdResp=201     
```

### Status Lifecycle

**S-2500 Draft**: `draft` → `generated` → `signed` → `sent` → `success` | `error` | `rejected`

**S-2501 Record**: `G` (generated) → signed (`_ASSINADO`) → `S` (sent) | `RJ` (rejected)

---

## 2. Arquivos do Ecossistema XML

| Arquivo | Linhas | Responsabilidade |
|---------|-------:|------------------|
| `esocial/xml_generator.py` | 1376 | Gerar XML S-2500, S-2501, S-3500 |
| `esocial/s2555_generator.py` | 190 | Gerar XML S-2555 |
| `esocial/xml_signer.py` | 242 | Assinatura digital XMLDSig |
| `esocial/xml_validator.py` | 226 | Validação de estrutura XML |
| `esocial/xsd_validator.py` | 160 | Validação contra XSD |
| `esocial/esocial_client.py` | 1101 | Cliente SOAP (envio + consulta) |
| `esocial/s5501_parser.py` | 294 | Parser do retorno S-5501 |
| `esocial/s5501_endpoints.py` | 261 | Endpoints de retorno S-5501 |
| `main.py` | 7995 | Orquestração de endpoints |

---

## 3. S-2500 — XML Processo Trabalhista

### 3.1 Endpoint de Geração

```
POST /api/s2500/generate/{draft_id}
Auth: JWT Bearer Token
Input: draft_id (path param) + opcional ideTransmissor (body JSON)
Output: {"success": true, "xml_path": "..."} | status → "generated"
```

### 3.2 Fonte de Dados

O XML é gerado a partir de `S2500Draft.form_data` (coluna JSON no SQLite).

**Função principal**: `generate_s2500_xml_from_draft()` em `xml_generator.py` L1158

**Extração**: `_get_form_data()` em `main.py` L2809 → parse do JSON form_data

### 3.3 Estrutura XML Completa

**Namespace**: `http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00">
  <evtProcTrab Id="ID{34 dígitos}">
    
    <!-- Identificação do Evento -->
    <ideEvento>
      <indRetif>1</indRetif>           <!-- 1=Original, 2=Retificação -->
      <tpAmb>2</tpAmb>                 <!-- 1=Produção, 2=Produção Restrita -->
      <procEmi>1</procEmi>             <!-- 1=Aplicação do empregador -->
      <verProc>1.0</verProc>           <!-- Versão do processo emissor -->
    </ideEvento>
    
    <!-- Identificação do Empregador -->
    <ideEmpregador>
      <tpInsc>1</tpInsc>               <!-- 1=CNPJ, 2=CPF -->
      <nrInsc>59546515000134</nrInsc>   <!-- CNPJ ou CPF -->
    </ideEmpregador>
    
    <!-- Informações do Processo -->
    <infoProcesso>
      <origem>1</origem>               <!-- 1=Justiça do Trabalho, 2=CCP, 3=NINTER -->
      <nrProcTrab>00001234520245020001</nrProcTrab>  <!-- Nº do processo (20 dígitos) -->
      <dadosCompl>
        <infoProcJud>
          <dtSent>2024-01-15</dtSent>   <!-- Data da sentença (YYYY-MM-DD) -->
          <ufVara>SP</ufVara>           <!-- UF da Vara (2 chars) -->
          <codMunic>3550308</codMunic>  <!-- Código município IBGE (7 dígitos) -->
          <idVara>01</idVara>           <!-- Identificação da Vara -->
          <tpTrib>1</tpTrib>            <!-- 1=Acordo/Sentença com cálculo -->
        </infoProcJud>
      </dadosCompl>
    </infoProcesso>
    
    <!-- Identificação do Trabalhador -->
    <ideTrab>
      <cpfTrab>17453596726</cpfTrab>    <!-- CPF (11 dígitos) -->
      <nmTrab>Alessandro</nmTrab>       <!-- Nome completo -->
      <dtNascto>1990-01-01</dtNascto>   <!-- Data nascimento (YYYY-MM-DD) -->
      
      <!-- Informações Contratuais (pode ter múltiplos) -->
      <infoContr>
        <tpContr>1</tpContr>            <!-- 1=Vínculo CLT, 2=Avulso, 3=Diretor, etc. -->
        <indContr>S</indContr>          <!-- S=Sim trabalhador com vínculo cadastrado -->
        <dtAdmOrig>2018-01-15</dtAdmOrig>  <!-- Data admissão original (opcional) -->
        <indReint>N</indReint>          <!-- Reintegração (opcional) -->
        <indCateg>101</indCateg>        <!-- Categoria do trabalhador (opcional) -->
        <indNatAtiv>1</indNatAtiv>      <!-- Natureza da atividade (opcional) -->
        <indMotDeslig>01</indMotDeslig> <!-- Motivo desligamento (opcional) -->
        <indUnic>S</indUnic>            <!-- Indicador único (opcional) -->
        <matricula>MAT001</matricula>   <!-- Matrícula (opcional) -->
        <codCateg>101</codCateg>        <!-- Código Categoria (opcional) -->
        <dtInicio>2020-01-01</dtInicio> <!-- Só se indReint=S ou tpContr=9 -->
        
        <!-- Estabelecimento -->
        <ideEstab>
          <tpInsc>1</tpInsc>
          <nrInsc>59546515000134</nrInsc>
          
          <!-- Valores -->
          <infoVlr>
            <compIni>2020-01</compIni>    <!-- Competência inicial (YYYY-MM) -->
            <compFim>2024-01</compFim>    <!-- Competência final (YYYY-MM) -->
            <indReperc>1</indReperc>      <!-- 1=Decisão com repercussão tributária -->
            <indenSD>1500.00</indenSD>    <!-- Indenização por despedida (opcional) -->
            <indenAbono>500.00</indenAbono> <!-- Indenização por abono (opcional) -->
            
            <!-- Períodos (múltiplos) -->
            <idePeriodo perRef="2020-01">
              <baseCalculo>
                <vrBcCpMensal>1500.00</vrBcCpMensal>  <!-- Base INSS mensal -->
                <vrBcCp13>0.00</vrBcCp13>              <!-- Base INSS 13° -->
                
                <!-- Agente nocivo (opcional) -->
                <infoAgNocivo>
                  <grauExp>1</grauExp>                  <!-- Grau de exposição -->
                </infoAgNocivo>
              </baseCalculo>
              
              <!-- FGTS (opcional) -->
              <infoFGTS>
                <vrBcFGTSProcTrab>1500.00</vrBcFGTSProcTrab>
                <vrBcFGTSSefip>0.00</vrBcFGTSSefip>
                <vrBcFGTSDecAnt>0.00</vrBcFGTSDecAnt>
              </infoFGTS>
            </idePeriodo>
            
          </infoVlr>
        </ideEstab>
      </infoContr>
    </ideTrab>
    
  </evtProcTrab>
</eSocial>
```

### 3.4 Campos → XML Mapping

| Campo form_data | Tag XML | Pai |
|-----------------|---------|-----|
| `ideEvento.indRetif` | `<indRetif>` | `ideEvento` |
| `ideEvento.tpAmb` | `<tpAmb>` | `ideEvento` |
| `ideEvento.procEmi` | `<procEmi>` | `ideEvento` |
| `ideEvento.verProc` | `<verProc>` | `ideEvento` |
| `ideEmpregador.tpInsc` | `<tpInsc>` | `ideEmpregador` |
| `ideEmpregador.nrInsc` | `<nrInsc>` | `ideEmpregador` |
| `infoProcesso.origem` | `<origem>` | `infoProcesso` |
| `infoProcesso.nrProcTrab` | `<nrProcTrab>` | `infoProcesso` |
| `infoProcesso.dadosCompl.infoProcJud.dtSent` | `<dtSent>` | `infoProcJud` |
| `infoProcesso.dadosCompl.infoProcJud.ufVara` | `<ufVara>` | `infoProcJud` |
| `infoProcesso.dadosCompl.infoProcJud.codMunic` | `<codMunic>` | `infoProcJud` |
| `infoProcesso.dadosCompl.infoProcJud.idVara` | `<idVara>` | `infoProcJud` |
| `infoProcesso.dadosCompl.infoProcJud.tpTrib` | `<tpTrib>` | `infoProcJud` |
| `ideTrab.cpfTrab` | `<cpfTrab>` | `ideTrab` |
| `ideTrab.nmTrab` | `<nmTrab>` | `ideTrab` |
| `ideTrab.dtNascto` | `<dtNascto>` | `ideTrab` |
| `infoContr[].tpContr` | `<tpContr>` | `infoContr` |
| `infoContr[].indContr` | `<indContr>` | `infoContr` |
| `infoContr[].ideEstab[].infoVlr.compIni` | `<compIni>` | `infoVlr` |
| `infoContr[].ideEstab[].infoVlr.compFim` | `<compFim>` | `infoVlr` |
| `infoContr[].ideEstab[].infoVlr.indReperc` | `<indReperc>` | `infoVlr` |
| `infoContr[].ideEstab[].infoVlr.idePeriodo[].perRef` | `perRef` (attr) | `idePeriodo` |
| `infoContr[].ideEstab[].infoVlr.idePeriodo[].baseCalculo.vrBcCpMensal` | `<vrBcCpMensal>` | `baseCalculo` |
| `infoContr[].ideEstab[].infoVlr.idePeriodo[].baseCalculo.vrBcCp13` | `<vrBcCp13>` | `baseCalculo` |

---

## 4. S-2501 — XML Informações de Tributos

### 4.1 Endpoint de Geração

```
POST /api/esocial/s2501/generate
Auth: JWT Bearer Token
Input: Form fields - cpf_trab (str), processo (str), tpInsc? (str), nrInsc? (str)
Output: {"success": true, "record_id": int, "xml_path": "..."} | registro em ReposWebService
```

### 4.2 Fontes de Dados (SQLite)

| Modelo DB | Dados para XML |
|-----------|----------------|
| `IdeTrab` | cpfTrab, has_installment, installment_type |
| `IdeEmpregador` | tpInsc, nrInsc |
| `EvtContProc` | nrProcTrab, perApurPgto, obs |
| `IdeEvento` | indRetif, nrRecibo, tpAmb, procEmi, verProc |
| `CalcTrib` | perRef, vrBcCpMensal, vrBcCp13 (sem parcelamento) |
| `InfoCRContrib` | tpCR, vrCR (sem parcelamento) |
| `ResultCalc` | Resultados calculados (sem parcelamento) |
| `parcelamento` | basecal, basecaldec + 16 contribuições (com parcelamento) |
| `InfoCRIRRF` | tpCR, vrCR, vrCR13 |
| `InfoIR` | vrRendTrib, vrJurosMora, vrPrevOficial, etc. |
| `InfoRRA` | descRRA, qtdMesesRRA |
| `DespProcJud` | vlrDespCustas, vlrDespAdvogados |
| `IdeAdv` | tpInsc, nrInsc, vlrAdv |
| `DedDepen` | tpRend, cpfDep, vlrDeducao |
| `PenAlim` | tpRend, cpfDep, vlrPensao |
| `InfoProcRet` | tpProcRet, nrProcRet, codSusp |
| `InfoValores` | indApuracao, vlrNRetido, etc. |
| `InfoIRComplem` | dtLaudo |
| `InfoDep` | cpfDep, dtNascto, nome, depIRRF, tpDep |
| `ParcelamentoCRIRRF` | Parcelas IRRF (com parcelamento) |
| `ParcelamentoIR` | Parcelas IR (com parcelamento) |

**Funções principais**:
- `generate_s2501_xml_parcelado()` — orquestra (L939)
- `generate_s2501_xml()` — core por parcela (L247)

### 4.3 Estrutura XML Completa

**Namespace**: `http://www.esocial.gov.br/schema/evt/evtInfoContribProc/v_S_01_03_00`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtInfoContribProc/v_S_01_03_00"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <evtInfoContribProc Id="ID{cpf}{timestamp}{P01?}">
    
    <!-- Identificação do Evento -->
    <ideEvento>
      <indRetif>1</indRetif>
      <nrRecibo/>                      <!-- Se retificação: nº recibo anterior -->
      <tpAmb>2</tpAmb>
      <procEmi>1</procEmi>
      <verProc>1.0</verProc>
    </ideEvento>
    
    <!-- Identificação do Empregador -->
    <ideEmpregador>
      <tpInsc>1</tpInsc>
      <nrInsc>59546515000134</nrInsc>
    </ideEmpregador>
    
    <!-- Identificação do Processo -->
    <ideProc>
      <nrProcTrab>00001234520245020001</nrProcTrab>
      <perApurPgto>2025-01</perApurPgto>  <!-- Período apuração pagamento -->
      <obs>Observação do processo</obs>    <!-- Opcional -->
    </ideProc>
    
    <!-- Trabalhador + Cálculos -->
    <ideTrab cpfTrab="17453596726">
      
      <!-- Cálculos tributários por período (múltiplos) -->
      <calcTrib perRef="2020-01" vrBcCp13="0.00" vrBcCpMensal="1500.00">
        <infoCRContrib tpCR="108201" vrCR="150.00"/>  <!-- Múltiplos códigos -->
        <infoCRContrib tpCR="108301" vrCR="75.00"/>
      </calcTrib>
      
      <calcTrib perRef="2020-02" vrBcCp13="0.00" vrBcCpMensal="1600.00">
        <infoCRContrib tpCR="108201" vrCR="160.00"/>
      </calcTrib>
      
      <!-- IRRF (múltiplos códigos) -->
      <infoCRIRRF tpCR="593656" vrCR="500.00" vrCR13="100.00">
        
        <!-- Detalhes IR -->
        <infoIR vrRendTrib="5000.00" vrJurosMora="200.00" vrPrevOficial="300.00"
                vrRendTrib13="500.00" vrJurosMora13="50.00" vrPrevOficial13="0.00"
                vrRendMoleGrave="0.00" vrRendMoleGrave13="0.00"
                vrRendIsen65="0.00" vrRendIsen65Dec="0.00"
                vlrRendIsenNTrib="0.00"/>
        
        <!-- RRA - Rendimentos Recebidos Acumuladamente (só na 1ª parcela) -->
        <infoRRA descRRA="Descrição RRA" qtdMesesRRA="24">
          <despProcJud vlrDespAdvogados="1000.00" vlrDespCustas="500.00"/>
          <ideAdv tpInsc="1" nrInsc="12345678000199" vlrAdv="1000.00"/>
        </infoRRA>
        
        <!-- Dedução dependentes -->
        <dedDepen tpRend="11" cpfDep="11122233344" vlrDeducao="189.59"/>
        
        <!-- Pensão alimentícia -->
        <penAlim tpRend="11" cpfDep="55566677788" vlrPensao="300.00"/>
        
        <!-- Processos de retenção -->
        <infoProcRet tpProcRet="1" nrProcRet="00001234567890" codSusp="12345">
          <infoValores indApuracao="1" vlrNRetido="100.00" vlrDepJud="0.00"
                       vlrCmpAnoCal="0.00" vlrCmpAnoAnt="0.00" vlrRendSusp="0.00">
            <dedSusp indTpDeducao="1" vlrDedSusp="50.00">
              <benefPen cpfDep="11122233344" vlrDepenSusp="25.00"/>
            </dedSusp>
          </infoValores>
        </infoProcRet>
        
      </infoCRIRRF>
      
      <!-- IR Complementar (só na 1ª parcela) -->
      <infoIRComplem dtLaudo="2024-06-15">
        <infoDep cpfDep="11122233344" dtNascto="2010-05-20" nome="João"
                 depIRRF="S" tpDep="03"/>
      </infoIRComplem>
      
    </ideTrab>
    
  </evtInfoContribProc>
</eSocial>
```

### 4.4 Lógica de Parcelamento

Quando `IdeTrab.has_installment = True`:

1. Gera **1 XML por parcela** (P01, P02, P03...)
2. Cada parcela tem seu próprio `perApurPgto` (de `parcelamento.mesano_pagto`)
3. `calcTrib` usa valores de `parcelamento` (16 tipos de contribuição)
4. IRRF dividido pelo total de parcelas (ou de `ParcelamentoCRIRRF`/`ParcelamentoIR`)
5. `infoRRA`, `dedDepen`, `penAlim`, `infoProcRet`, `infoIRComplem` → **somente na 1ª parcela**
6. ID do evento inclui sufixo: `ID{cpf}{timestamp}P01`

### 4.5 Detecção de Retificação

Antes de gerar, `comparar_dados_s2501()` compara dados atuais com o último XML gerado:
- Se houve mudança → gera como retificação (`indRetif=2`, inclui `nrRecibo` anterior)
- Se sem mudança → bloqueia (evita envio duplicado)

---

## 5. S-3500 — XML Exclusão de Eventos

### 5.1 Endpoint

```
POST /api/esocial/s3500/generate
Auth: JWT Bearer Token
Input: Form fields - tp_evento (S-2500|S-2501|S-2555), nr_rec_evt, nr_proc_trab,
       cpf_trab?, per_apur_pgto?, ide_seq_proc?
```

### 5.2 Estrutura XML

**Namespace**: `http://www.esocial.gov.br/schema/evt/evtExcProcTrab/v_S_01_03_00`

```xml
<eSocial xmlns="...evtExcProcTrab/v_S_01_03_00">
  <evtExcProcTrab Id="ID{nrInsc}{timestamp}">
    <ideEvento>
      <tpAmb/> <procEmi/> <verProc/>
    </ideEvento>
    <ideEmpregador>
      <tpInsc/> <nrInsc/>
    </ideEmpregador>
    <infoExclusao>
      <tpEvento>S-2500</tpEvento>       <!-- Tipo do evento a excluir -->
      <nrRecEvt>1.2.34567890</nrRecEvt>  <!-- Nº recibo do evento a excluir -->
      <ideProcTrab>
        <nrProcTrab>00001234520245020001</nrProcTrab>
        <cpfTrab>17453596726</cpfTrab>    <!-- Se S-2500 -->
        <perApurPgto>2025-01</perApurPgto> <!-- Se S-2501 ou S-2555 -->
        <ideSeqProc>1</ideSeqProc>         <!-- Se S-2501 -->
      </ideProcTrab>
    </infoExclusao>
  </evtExcProcTrab>
</eSocial>
```

---

## 6. S-2555 — XML Consolidação de Tributos

### 6.1 Endpoint

```
POST /api/esocial/s2555/generate
Auth: JWT Bearer Token
Input: Form fields - cpf_trab, processo, per_apur_pgto, tp_insc, nr_insc, tp_amb
```

### 6.2 Estrutura XML

**Namespace**: `http://www.esocial.gov.br/schema/evt/evtConsolidContProc/v_S_01_03_00`

```xml
<eSocial xmlns="...evtConsolidContProc/v_S_01_03_00">
  <evtConsolidContProc Id="ID{tpInsc}{nrInsc}{timestamp}00000">
    <ideEvento>
      <tpAmb/> <procEmi/> <verProc/>
    </ideEvento>
    <ideEmpregador>
      <tpInsc/> <nrInsc/>
    </ideEmpregador>
    <ideProc>
      <nrProcTrab/> <perApurPgto/>
    </ideProc>
  </evtConsolidContProc>
</eSocial>
```

Auto-assina se certificado ativo presente.

---

## 7. S-5501 — XML de Retorno (Governo)

**Não é gerado pelo sistema** — é um retorno do eSocial após envio de S-2501.

### 7.1 Obtenção

```
Download via ESocialClient.consultar_e_baixar_s5501() 
→ SOAP query ao WsConsultarLoteEventos.svc
→ Extrai evtTribProcTrab da resposta
```

### 7.2 Estrutura Parseada

**Namespace**: `http://www.esocial.gov.br/schema/evt/evtTribProcTrab/v_S_01_03_00`

```xml
<evtTribProcTrab>
  <ideEvento>
    <nrRecArqBase>...</nrRecArqBase>
  </ideEvento>
  <ideEmpregador>
    <tpInsc/> <nrInsc/>
  </ideEmpregador>
  <ideProc>
    <nrProcTrab/> <perApur/>
  </ideProc>
  <infoTributos perRef="2020-01">
    <infoCRContrib tpCR="108201" vrCR="150.00"/>
    <infoCRIRRF tpCR="593656" vrCR="500.00">
      <infoIR vrJurosMora="..." vrPrevOficial="..." vrRendTrib="..."/>
      <infoRRA descRRA="..." qtdMesesRRA="..." vlrDespAdvogados="..." vlrDespCustas="..."/>
    </infoCRIRRF>
  </infoTributos>
</evtTribProcTrab>
```

### 7.3 Storage no BD

Dados extraídos → `RetornoS5501`, `RetornoS5501Tributo`, `RetornoS5501Contrib`, `RetornoS5501IRRF`

---

## 8. Assinatura Digital

### 8.1 Endpoint S-2500

```
POST /api/s2500/sign/{draft_id}
Auth: JWT Bearer Token
Input: draft_id
Output: {"success": true, "xml_assinado_path": "..."} | status → "signed"
```

### 8.2 Endpoint S-2501

```
POST /api/esocial/assinar/{record_id}
Auth: JWT Bearer Token
Input: record_id (ReposWebService)
Output: {"success": true, "xml_assinado_path": "..."}
```

### 8.3 Processo de Assinatura

**Classe**: `XMLSignatureManager` em `xml_signer.py`

| Parâmetro | Valor |
|-----------|-------|
| **Biblioteca** | `signxml` (Python) |
| **Método** | Enveloped |
| **Algoritmo Assinatura** | RSA-SHA256 |
| **Algoritmo Digest** | SHA256 |
| **Canonicalization** | `http://www.w3.org/TR/2001/REC-xml-c14n-20010315` |
| **Formato Certificado** | `.pfx` (PKCS#12) |
| **Decriptação** | `cryptography.hazmat.primitives.serialization.pkcs12` |

### 8.4 Diferença S-2500 vs S-2501

| Aspecto | S-2500 | S-2501 |
|---------|--------|--------|
| `reference_uri` | Nenhum (assina documento inteiro) | `#` + evento_id |
| Onde fica Signature | Sibling de `evtProcTrab` | Dentro do elemento com Id |
| Atributo Id | `Id` (capital I) | `Id` (capital I) |

### 8.5 Fluxo Interno

```
1. Carregar XML de draft.form_data["xmlGerado"] ou arquivo
2. Validar well-formedness (sem duplicatas, start/end corretos)
3. Salvar XML raw em Repositorio_XML/S2500/ ou S2501/
4. Carregar certificado ativo (.pfx) de models.Certificado
5. Decriptar senha via CertificateManager
6. signxml.XMLSigner.sign() com parâmetros acima
7. Salvar XML assinado como *_ASSINADO.xml
8. Atualizar status do draft/record
```

---

## 9. Envio SOAP ao WebService

### 9.1 Endpoint S-2500

```
POST /api/s2500/send/{draft_id}
Auth: JWT Bearer Token
Query: ambiente? (default: config)
Output: {"success": true, "protocolo": "...", "dh_recepcao": "..."}
```

### 9.2 Endpoint S-2501

```
POST /api/esocial/enviar/{record_id}
Auth: JWT Bearer Token
Query: ambiente?
Output: {"success": true, "protocolo": "...", ...}
```

### 9.3 URLs dos WebServices

| Ambiente | URL |
|----------|-----|
| **Produção** | `https://webservices.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc` |
| **Prod. Restrita** | `https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc` |
| **Consulta** | `...WsConsultarLoteEventos.svc` |

### 9.4 Envelope SOAP

```xml
<!-- 1. LOTE DE ENVIO (envelope eSocial) -->
<eSocial xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1">
  <envioLoteEventos grupo="1">
    <ideEmpregador>
      <tpInsc>1</tpInsc>
      <nrInsc>59546515</nrInsc>         <!-- 8 primeiros dígitos do CNPJ -->
    </ideEmpregador>
    <ideTransmissor>
      <tpInsc>1</tpInsc>
      <nrInsc>59546515</nrInsc>
    </ideTransmissor>
    <eventos>
      <evento Id="ID{max 36 chars}">
        <evtProcTrab Id="..." ...>
          <!-- Conteúdo do evento -->
          <Signature>...</Signature>    <!-- Signature MOVIDA para dentro -->
        </evtProcTrab>
      </evento>
    </eventos>
  </envioLoteEventos>
</eSocial>

<!-- 2. SOAP ENVELOPE -->
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
                  xmlns:v1="http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0">
  <soapenv:Header/>
  <soapenv:Body>
    <v1:EnviarLoteEventos>
      <v1:loteEventos>{lote XML sem declaração}</v1:loteEventos>
    </v1:EnviarLoteEventos>
  </soapenv:Body>
</soapenv:Envelope>
```

### 9.5 Detalhes Técnicos

| Parâmetro | Valor |
|-----------|-------|
| **Protocolo** | SOAP 1.1 sobre HTTPS |
| **Biblioteca** | `requests` (HTTP raw, não zeep) |
| **Auth** | Mutual TLS (certificado PEM) |
| **SSL Verify** | Desabilitado (`verify=False`) |
| **Timeout** | 60 segundos |
| **Content-Type** | `text/xml; charset=utf-8` |
| **SOAPAction (Envio)** | `http://.../ServicoEnviarLoteEventos/EnviarLoteEventos` |
| **SOAPAction (Consulta)** | `http://.../ServicoConsultarLoteEventos/ConsultarLoteEventos` |
| **Batch namespace** | `http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1` |
| **Service namespace** | `http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0` |
| **Código sucesso** | `201` (lote recebido) |
| **Rejeição** | `cdResposta` começando com `4` |

### 9.6 Montagem do Lote (_montar_lote_envio)

**Passo crítico**: Move `<Signature>` de sibling de `evtProcTrab` para **filho** de `evtProcTrab`:
1. Remove namespaces do elemento do evento via regex (`xmlns="..."`)
2. Parse como fragment
3. Move Signature para dentro do elemento evento
4. Encapsula em `<evento Id="...">...</evento>`
5. Embarca no envelope do lote

### 9.7 Resposta SOAP

```xml
<retornoEnvioLoteEventos>
  <status>
    <cdResposta>201</cdResposta>        <!-- 201 = sucesso -->
    <descResposta>Lote recebido</descResposta>
  </status>
  <dadosRecepcaoLote>
    <protocoloEnvio>1.2.2025.1234567890</protocoloEnvio>
    <dhRecepcao>2025-01-15T10:30:00</dhRecepcao>
  </dadosRecepcaoLote>
</retornoEnvioLoteEventos>
```

### 9.8 Pós-Envio

Após envio bem-sucedido:
1. Aguarda 5 segundos
2. Auto-consulta protocolo via `consultar_e_baixar_s5501()`
3. Se retorno disponível, baixa e processa automaticamente

---

## 10. Validação XSD

| Evento | XSD Schema | Localização |
|--------|------------|-------------|
| S-2500 | `evtProcTrab.xsd` | `esocial/schemas/` |
| S-2501 | `evtContProc.xsd` | `docs/layouts/` |
| S-2555 | `evtConsolidContProc.xsd` | `docs/layouts/` |
| S-3500 | `evtExcProcTrab.xsd` | `docs/layouts/` |

**Comportamento**:
- S-2500: validação XSD **desabilitada** no endpoint de assinatura (flag)
- S-2501: valida mas **não bloqueia** (logs warning)
- Todos: `validate_xml_structure()` verifica root element, namespace, atributo `Id`

---

## 11. Endpoints de Dados para Alimentar XML

### 11.1 Dados Necessários para S-2500

Para gerar um XML S-2500 completo, um agente precisa:

| Dado | Endpoint para Obter |
|------|---------------------|
| Empregador (CNPJ) | `GET /api/companies/{id}` |
| Trabalhador (CPF, nome, nascimento) | `GET /api/employees/{id}` |
| Cache trabalhador S-2500 | `GET /api/s2500/cache/{cpf}` |
| Consulta CPF SERPRO | `GET /api/serpro/cpf/{cpf}` |
| Consulta CNPJ SERPRO | `GET /api/serpro/cnpj/{cnpj}` |
| Municipios IBGE | `GET /api/ibge/municipios?uf={uf}` |
| Draft existente | `GET /api/s2500/draft/by-cpf/{cpf}` |
| Salvar draft | `POST /api/s2500/draft` (JSON completo) |
| Gerar XML | `POST /api/s2500/generate/{draft_id}` |
| Assinar | `POST /api/s2500/sign/{draft_id}` |
| Enviar | `POST /api/s2500/send/{draft_id}` |
| Consultar | `GET /api/s2500/consultar/{draft_id}` |
| Baixar retorno | `POST /api/s2500/baixar-retorno/{draft_id}` |

### 11.2 Dados Necessários para S-2501

| Dado | Endpoint para Obter |
|------|---------------------|
| Empregador | `GET /api/companies/{id}` |
| Trabalhador | `GET /api/employees/{id}` |
| Evento S-2501 completo | `GET /evtcontproc/{cpf}` |
| Preview cálculo | `POST /calculate-preview/{cpf}` |
| Calcular e salvar | `POST /calculate/{cpf}` |
| Tabela CR Prev | `GET /tabcrprev/` |
| CNAE → FPAS | `GET /tabelas/cnae/opcoes/{codcnae}` |
| FPAS detalhes | `GET /tabelas/fpas/` |
| FAE | `GET /api/fae/` |
| Tipos dependente | `GET /tipodepen/` |
| Gerar XML | `POST /api/esocial/s2501/generate` |
| Assinar | `POST /api/esocial/assinar/{record_id}` |
| Enviar | `POST /api/esocial/enviar/{record_id}` |
| Consultar | `GET /api/esocial/consultar/{record_id}` |
| Retorno S-5501 | `POST /api/esocial/s5501/baixar-automatico/{record_id}` |
| Visualizar retorno | `GET /api/esocial/s5501/visualizar/{record_id}` |

---

## 12. Mapeamento Completo: Dados → XML

### 12.1 Fluxo de Dados S-2500

```
                    ┌─────────────────────┐
                    │   Frontend Wizard   │
                    │   (8 steps)         │
                    └──────────┬──────────┘
                               │ POST /api/s2500/draft
                               ▼
                    ┌─────────────────────┐
                    │   s2500_drafts      │
                    │   (form_data JSON)  │
                    └──────────┬──────────┘
                               │ POST /api/s2500/generate/{id}
                               ▼
                    ┌─────────────────────┐
                    │   xml_generator.py  │
                    │   generate_s2500_   │
                    │   xml_from_draft()  │
                    └──────────┬──────────┘
                               │ lxml etree → XML string
                               ▼
                    ┌─────────────────────┐
                    │   Repositorio_XML/  │
                    │   S2500/            │
                    │   S2500_{cpf}_{ts}  │
                    └──────────┬──────────┘
                               │ POST /api/s2500/sign/{id}
                               ▼
                    ┌─────────────────────┐
                    │   xml_signer.py     │
                    │   + certificados    │
                    │   RSA-SHA256        │
                    └──────────┬──────────┘
                               │ POST /api/s2500/send/{id}
                               ▼
                    ┌─────────────────────┐
                    │   esocial_client.py │
                    │   SOAP → eSocial    │
                    │   WebService        │
                    └──────────┬──────────┘
                               │ Protocolo
                               ▼
                    ┌─────────────────────┐
                    │   Consulta + S-5501 │
                    │   (retorno governo) │
                    └─────────────────────┘
```

### 12.2 Fluxo de Dados S-2501

```
                    ┌─────────────────────┐
                    │   Frontend MainForm │
                    │   + Cálculos        │
                    └──────────┬──────────┘
                               │ POST /evtcontproc/ + POST /calculate/{cpf}
                               ▼
              ┌────────────────────────────────┐
              │   22 tabelas SQLite            │
              │   (EvtContProc → IdeTrab →     │
              │   CalcTrib → InfoCRContrib →   │
              │   InfoCRIRRF → InfoIR →        │
              │   InfoRRA → DedDepen → etc.)   │
              └────────────────┬───────────────┘
                               │ POST /api/esocial/s2501/generate
                               ▼
              ┌────────────────────────────────┐
              │   xml_generator.py             │
              │   generate_s2501_xml()         │
              │   (ou _parcelado)              │
              └────────────────┬───────────────┘
                               │ 1 XML (ou N parcelas)
                               ▼
              ┌────────────────────────────────┐
              │   Repositorio_XML/S2501/       │
              │   + repos_web_service          │
              └────────────────┬───────────────┘
                               │ assinar → enviar
                               ▼
              ┌────────────────────────────────┐
              │   eSocial WebService → S-5501  │
              └────────────────────────────────┘
```

---

*Documento gerado por varredura completa de xml_generator.py, xml_signer.py, esocial_client.py, s5501_parser.py e main.py.*
*Sistema eSocial S-2500/S-2501 — Branch feature/mongodb-to-sqlite*
