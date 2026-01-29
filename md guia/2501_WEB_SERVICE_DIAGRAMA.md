# 🔷 S-2501 Web Service - Diagrama Completo

> **Análise Técnica Completa do Sistema de Tributos Decorrentes de Processo Trabalhista**  
> Data: 29/01/2026 | Branch: `feature/repositorio-s2500`

---

## 📊 VISÃO GERAL DA ARQUITETURA

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           SISTEMA S-2501 - eSocial                               │
│               Informações de Tributos Decorrentes de Processo Trabalhista        │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌─────────────┐ │
│  │   FRONTEND   │────▶│   BACKEND    │────▶│   ESOCIAL    │────▶│   RETORNO   │ │
│  │   React 18   │◀────│   FastAPI    │◀────│   WEBSERVICE │◀────│   S-5501    │ │
│  └──────────────┘     └──────────────┘     └──────────────┘     └─────────────┘ │
│         │                    │                    │                     │        │
│         │                    ▼                    ▼                     ▼        │
│         │            ┌──────────────┐     ┌──────────────┐     ┌─────────────┐  │
│         │            │   SQLite     │     │  Repositório │     │  Scheduler  │  │
│         │            │   s2501.db   │     │     XML      │     │   S-5501    │  │
│         └───────────▶└──────────────┘     └──────────────┘     └─────────────┘  │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 FLUXO PRINCIPAL DO SISTEMA

### 🖥️ INTERFACE DO USUÁRIO - 13 ABAS DO S-2501

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                    FORMULÁRIO S-2501 - 13 ABAS (MainForm.js)                     │
│                              5.683 linhas de código                              │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │ [1]Empregador [2]Processo [3]Trabalhador [4]Cálculos [5]IR [6]RRA [7]...   ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                                                                  │
│  ABA 1️⃣ EMPREGADOR                  ABA 2️⃣ PROCESSO                            │
│  ┌──────────────────────────┐       ┌──────────────────────────────────────────┐│
│  │ • Tipo de Inscrição      │       │ • Tipo de Processo                       ││
│  │   (CNPJ/CPF)             │       │ • Número do Processo Trabalhista         ││
│  │ • Número de Inscrição    │       │ • Período de Apuração Pagamento          ││
│  │ • Código CNAE            │       │ • Identificação Sequência Processo       ││
│  │ • Natureza Jurídica      │       │ • Observação                             ││
│  │ • FAE (Fator Acident.)   │       │ • Período Processo Início/Fim            ││
│  └──────────────────────────┘       └──────────────────────────────────────────┘│
│                                                                                  │
│  ABA 3️⃣ TRABALHADOR                 ABA 4️⃣ CÁLCULOS DE TRIBUTOS ⭐             │
│  ┌──────────────────────────┐       ┌──────────────────────────────────────────┐│
│  │ • CPF do Trabalhador     │       │ 🔹 LANÇAMENTOS MANUAIS (SIM/NÃO)         ││
│  │ • Observação             │       │ 🔹 PARCELAMENTO (SIM/NÃO)                ││
│  │                          │       │ 🔹 GRID DE PERÍODOS:                     ││
│  │ [Buscar CPF no SERPRO]   │       │   - Base Cálculo Mensal/13º              ││
│  │ [Carregar Trabalhador]   │       │   - INSS Mensal/13º/Total                ││
│  │                          │       │   - GILRAT                               ││
│  │                          │       │   - Contribuição Patronal                ││
│  │                          │       │   - Sal.Educação, INCRA                  ││
│  │                          │       │   - SENAI, SESI, SEBRAE, SENAC...        ││
│  │                          │       │   (com códigos de receita para cada)     ││
│  │                          │       │                                          ││
│  │                          │       │ [CALCULAR TRIBUTOS]                      ││
│  │                          │       │ [PREVIEW CÁLCULO]                        ││
│  └──────────────────────────┘       └──────────────────────────────────────────┘│
│                                                                                  │
│  ABA 5️⃣ IMPOSTO DE RENDA           ABA 6️⃣ RRA (Rend. Recebidos Acumul.)       │
│  ┌──────────────────────────┐       ┌──────────────────────────────────────────┐│
│  │ • Código de Receita      │       │ • Descrição RRA                          ││
│  │ • Valor IRRF             │       │ • Quantidade de Meses RRA                ││
│  │ • Valor IRRF 13º         │       │                                          ││
│  │ • Rend. Tributáveis      │       │ DESPESAS PROCESSUAIS:                    ││
│  │ • Rend. Moléstia Grave   │       │ • Valor Despesas Custas                  ││
│  │ • Rend. Isentos 65+      │       │ • Valor Despesas Advogados               ││
│  │ • Juros de Mora          │       │                                          ││
│  │ • Previdência Oficial    │       │ ADVOGADOS:                               ││
│  └──────────────────────────┘       │ • Tipo Inscrição, Número, Valor          ││
│                                     └──────────────────────────────────────────┘│
│                                                                                  │
│  ABA 7️⃣ RENDIMENTOS ISENTOS        ABA 8️⃣ DEDUÇÕES                             │
│  ┌──────────────────────────┐       ┌──────────────────────────────────────────┐│
│  │ • Valor Diárias          │       │ • Tipo de Rendimento                     ││
│  │ • Valor Ajuda de Custo   │       │ • CPF Dependente                         ││
│  │ • Valor Ind. Rescisória  │       │ • Valor Dedução                          ││
│  │ • Valor Abono Pecuniário │       │                                          ││
│  │ • Valor Auxílio Moradia  │       │ [+ Adicionar Dedução]                    ││
│  └──────────────────────────┘       └──────────────────────────────────────────┘│
│                                                                                  │
│  ABA 9️⃣ PENSÃO ALIMENTÍCIA         ABA 🔟 PROC. NÃO RETENÇÃO                   │
│  ┌──────────────────────────┐       ┌──────────────────────────────────────────┐│
│  │ • Tipo de Rendimento     │       │ • Tipo Processo Retenção                 ││
│  │ • CPF Beneficiário       │       │ • Número Processo Retenção               ││
│  │ • Valor Pensão           │       │ • Código Suspensão                       ││
│  │                          │       │                                          ││
│  │ [+ Adicionar Pensão]     │       │ VALORES:                                 ││
│  │                          │       │ • Indicador Apuração                     ││
│  │                          │       │ • Valor Não Retido                       ││
│  │                          │       │ • Valor Depósito Judicial                ││
│  │                          │       │ • Valor Compensação Ano Calendário       ││
│  │                          │       │ • Valor Compensação Anos Anteriores      ││
│  │                          │       │ • Valor Rendimento Suspenso              ││
│  └──────────────────────────┘       └──────────────────────────────────────────┘│
│                                                                                  │
│  ABA 1️⃣1️⃣ DEPENDENTES              ABA 1️⃣2️⃣ CERTIFICADO DIGITAL               │
│  ┌──────────────────────────┐       ┌──────────────────────────────────────────┐│
│  │ • Data do Laudo (mol.gr.)│       │ 🔐 Upload certificado A1 (.pfx)          ││
│  │                          │       │ • Visualizar certificado ativo           ││
│  │ LISTA DE DEPENDENTES:    │       │ • Validade                               ││
│  │ • CPF Dependente         │       │ • Status                                 ││
│  │ • Data Nascimento        │       │                                          ││
│  │ • Nome                   │       │ [Fazer Upload]                           ││
│  │ • Dependente IRRF (S/N)  │       │ [Excluir Certificado]                    ││
│  │ • Tipo Dependente        │       │                                          ││
│  │ • Descrição              │       │                                          ││
│  └──────────────────────────┘       └──────────────────────────────────────────┘│
│                                                                                  │
│  ABA 1️⃣3️⃣ REPOSITÓRIO WEBSERVICE                                               │
│  ┌──────────────────────────────────────────────────────────────────────────────┐│
│  │ LISTA DE ENVIOS S-2501:                                                      ││
│  │ ┌────────┬───────────┬───────────┬──────────┬─────────┬─────────┬─────────┐ ││
│  │ │ ID     │ CPF       │ Processo  │ Data     │ Status  │ Recibo  │ Ações   │ ││
│  │ ├────────┼───────────┼───────────┼──────────┼─────────┼─────────┼─────────┤ ││
│  │ │ 1      │ 808.047...│ 0000389...│ 27/01/26 │ ✅ S    │ 1.2.... │ 📥 🔍   │ ││
│  │ │ 2      │ 838.334...│ 0000755...│ 27/01/26 │ ⏳ G    │ -       │ ✉️ 📥   │ ││
│  │ └────────┴───────────┴───────────┴──────────┴─────────┴─────────┴─────────┘ ││
│  │                                                                              ││
│  │ AÇÕES DISPONÍVEIS:                                                           ││
│  │ • 📄 Gerar XML S-2501         • ✉️ Enviar para eSocial                      ││
│  │ • 🔏 Assinar XML              • 🔍 Consultar Protocolo                      ││
│  │ • 📥 Baixar S-5501            • 👁️ Visualizar XML                          ││
│  └──────────────────────────────────────────────────────────────────────────────┘│
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 📊 FLUXO DE PROCESSAMENTO COMPLETO

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         FLUXO DE PROCESSAMENTO S-2501                            │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  1️⃣ ENTRADA VIA FORMULÁRIO (13 abas)                                            │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │ MainForm.js (5.683 linhas)                                                │   │
│  │                                                                           │   │
│  │ Aba 1: Empregador  ──────────▶  IdeEmpregador (SQLite)                   │   │
│  │ Aba 2: Processo    ──────────▶  EvtContProc (SQLite)                     │   │
│  │ Aba 3: Trabalhador ──────────▶  IdeTrab (SQLite)                         │   │
│  │ Aba 4: Cálculos    ──────────▶  POST /calculate/{cpf} ou                 │   │
│  │                                 POST /evtcontproc/ (lançamento manual)   │   │
│  │                              ──────────▶  ResultCalc / CalcTrib          │   │
│  │ Aba 5-11: IR, RRA, etc ─────▶  InfoCRIRRF, InfoIR, InfoRRA, etc         │   │
│  │ Aba 12: Certificado ────────▶  Upload .pfx via /api/certificado/upload   │   │
│  │ Aba 13: Repositório ────────▶  ReposWebService (histórico)               │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  2️⃣ CÁLCULO AUTOMÁTICO DE TRIBUTOS                                              │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │ calculation_logic.py                                                      │   │
│  │                                                                           │   │
│  │ Busca configuração do empregador:                                         │   │
│  │ • CNAE → FPAS → Alíquotas                                                │   │
│  │ • FAE (Fator Acidentário de Prevenção)                                   │   │
│  │ • Código de Terceiros                                                     │   │
│  │                                                                           │   │
│  │ Calcula por período:                                                      │   │
│  │ • INSS Segurado (8%, 9%, 11%)                                            │   │
│  │ • INSS Patronal (20%)                                                     │   │
│  │ • GILRAT (1%, 2%, 3% × FAP)                                              │   │
│  │ • Terceiros (SENAI, SESI, SEBRAE, etc)                                   │   │
│  │ • Salário-Educação, INCRA                                                │   │
│  │                                                                           │   │
│  │ Resultado → ResultCalc / parcelamento                                     │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  3️⃣ GERAÇÃO XML                         4️⃣ ASSINATURA                           │
│  ┌────────────────────────────┐         ┌──────────────────────────────┐        │
│  │ xml_generator.py           │         │ xml_signer.py                │        │
│  │                            │────────▶│                              │        │
│  │ generate_s2501_xml()       │         │ XMLSigner (signxml lib)      │        │
│  │ generate_s2501_xml_        │         │ • RSA-SHA256                 │        │
│  │   parcelado()              │         │ • Certificado A1 (.pfx)      │        │
│  └────────────────────────────┘         └──────────────┬───────────────┘        │
│                                                        │                         │
│  5️⃣ ENVIO eSocial                       6️⃣ RETORNO                              │
│  ┌────────────────────────────┐         ┌──────────────────────────────┐        │
│  │ esocial_client.py          │         │ Protocolo eSocial            │        │
│  │                            │────────▶│                              │        │
│  │ enviar_lote() - SOAP 1.1   │         │ 1.2.YYYYMM.XXXXXXXXXXXXXXXX  │        │
│  │ consultar_lote()           │         │ cdResposta: 201              │        │
│  └────────────────────────────┘         └──────────────┬───────────────┘        │
│                                                        │                         │
│  7️⃣ S-5501 AUTOMÁTICO                                  │                         │
│  ┌────────────────────────────┐                        │                         │
│  │ scheduler_s5501.py         │◀───────────────────────┘                         │
│  │                            │                                                  │
│  │ APScheduler (15 min)       │                                                  │
│  │ s5501_parser.py            │                                                  │
│  └────────────────────────────┘                                                  │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### ⚠️ DIFERENÇA ENTRE S-2500 E S-2501

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         S-2500 vs S-2501 - SISTEMAS SEPARADOS                    │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌────────────────────────────────┐    ┌────────────────────────────────┐       │
│  │          S-2500                │    │          S-2501                │       │
│  │   Processo Trabalhista         │    │   Tributos Decorrentes         │       │
│  ├────────────────────────────────┤    ├────────────────────────────────┤       │
│  │                                │    │                                │       │
│  │ ENTRADA:                       │    │ ENTRADA:                       │       │
│  │ • Wizard 8 Steps (frontend)    │    │ • Endpoints API (backend)      │       │
│  │ • Dados do processo judicial   │    │ • Tela própria trabalhadores   │       │
│  │                                │    │                                │       │
│  │ BANCO:                         │    │ BANCO:                         │       │
│  │ • MongoDB (s2500_drafts)       │    │ • SQLite (s2501.db)            │       │
│  │                                │    │                                │       │
│  │ CONTEÚDO:                      │    │ CONTEÚDO:                      │       │
│  │ • ideEvento                    │    │ • ideEvento                    │       │
│  │ • ideEmpregador                │    │ • ideEmpregador                │       │
│  │ • ideRespInf                   │    │ • ideProc (simplificado)       │       │
│  │ • ideProc (completo)           │    │ • ideTrab                      │       │
│  │ • ideTrab + infoContr          │    │ • calcTrib (tributos)          │       │
│  │ • mudCategAtiv                 │    │ • infoCRContrib                │       │
│  │ • unicContr                    │    │ • infoCRIRRF                   │       │
│  │ • ideEstab                     │    │ • infoIRComplem                │       │
│  │ • infoVlr                      │    │                                │       │
│  │                                │    │                                │       │
│  │ SAÍDA:                         │    │ SAÍDA:                         │       │
│  │ • XML S-2500 completo          │    │ • XML S-2501 (tributos)        │       │
│  │ • Retorno eSocial              │    │ • Retorno S-5501               │       │
│  └────────────────────────────────┘    └────────────────────────────────┘       │
│                                                                                  │
│  ⚠️ O S-2501 NÃO depende do Wizard S-2500!                                      │
│     São sistemas com bancos de dados e fluxos completamente separados.          │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📡 ENDPOINTS DA API (93 endpoints totais)

### 🎯 ENDPOINTS ESPECÍFICOS S-2501

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           ENDPOINTS S-2501 CORE                                  │
├────────────────────────────────────────┬────────────────────────────────────────┤
│ MÉTODO │ ENDPOINT                      │ DESCRIÇÃO                              │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  POST  │ /api/esocial/s2501/generate   │ 🔹 Gera XML S-2501 (original/retif)   │
│        │                               │   - Suporte a parcelamento            │
│        │                               │   - Comparação de dados               │
│        │                               │   - Validação XSD                     │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  POST  │ /api/esocial/assinar/{id}     │ 🔹 Assina XML com certificado A1      │
│        │                               │   - XMLDSig enveloped                 │
│        │                               │   - RSA-SHA256                        │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  POST  │ /api/esocial/enviar/{id}      │ 🔹 Envia para webservice eSocial      │
│        │                               │   - SOAP 1.1                          │
│        │                               │   - Retorna protocolo                 │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/consultar/{id}   │ 🔹 Consulta status do protocolo       │
│        │                               │   - Verifica processamento            │
│        │                               │   - Retorna nrRecibo                  │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/download/{id}    │ 🔹 Download do XML gerado             │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/preview/{id}     │ 🔹 Preview do XML (primeiros 2000)    │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/retorno/{id}     │ 🔹 Retorno completo do eSocial        │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/verificar-       │ 🔹 Verifica assinatura do XML         │
│        │   assinatura/{id}             │                                        │
└────────┴───────────────────────────────┴────────────────────────────────────────┘
```

### 🔄 ENDPOINTS S-5501 (Retorno de Tributos)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           ENDPOINTS S-5501 RETORNO                               │
├────────────────────────────────────────┬────────────────────────────────────────┤
│  POST  │ /api/esocial/s5501/           │ 🔹 Processa arquivo S-5501 local      │
│        │   processar/{id}              │   - Parseia XML                       │
│        │                               │   - Salva no banco                    │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  POST  │ /api/esocial/s5501/           │ 🔹 Consulta e baixa S-5501 do eSocial │
│        │   baixar-automatico/{id}      │   - Usa protocolo existente           │
│        │                               │   - Download automático               │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/s5501/           │ 🔹 Visualiza retorno processado       │
│        │   visualizar/{id}             │   - Resumo de tributos                │
│        │                               │   - IRRF detalhado                    │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/s5501/           │ 🔹 Download XML S-5501                │
│        │   download/{id}               │                                        │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/s5501/           │ 🔹 Status do scheduler automático     │
│        │   scheduler/status            │   - Próxima execução                  │
│        │                               │   - Última execução                   │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/s5501/           │ 🔹 Logs do scheduler (usuário)        │
│        │   scheduler/logs              │                                        │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /api/esocial/s5501/           │ 🔹 Log técnico detalhado              │
│        │   scheduler/log-tecnico       │   - Últimas 100 linhas               │
└────────┴───────────────────────────────┴────────────────────────────────────────┘
```

### 🗄️ ENDPOINTS REPOSITÓRIO (ReposWebService)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         ENDPOINTS REPOSITÓRIO XML                                │
├────────────────────────────────────────┬────────────────────────────────────────┤
│  POST  │ /repos-webservice/            │ 🔹 Criar novo registro                │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /repos-webservice/            │ 🔹 Listar todos registros             │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  GET   │ /repos-webservice/{cpf}       │ 🔹 Buscar por CPF                     │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  PUT   │ /repos-webservice/{id}        │ 🔹 Atualizar registro                 │
├────────┼───────────────────────────────┼────────────────────────────────────────┤
│  DELETE│ /repos-webservice/{id}        │ 🔹 Deletar registro                   │
└────────┴───────────────────────────────┴────────────────────────────────────────┘
```

---

## 🗃️ MODELO DE DADOS (SQLite)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           BANCO DE DADOS SQLite                                  │
│                              s2501.db                                            │
├─────────────────────────────────────────────────────────────────────────────────┤

┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│ IdeEmpregador   │       │  EvtContProc    │       │    IdeTrab      │
├─────────────────┤       ├─────────────────┤       ├─────────────────┤
│ id (PK)         │◀──────│ ide_empregador_ │       │ id (PK)         │
│ tplnsc          │       │   id (FK)       │───────│ cpfTrab         │
│ nrinsc (CNPJ)   │       │ nrProcTrab      │       │ has_installment │
│ codCNAE         │       │ perApurPgto     │       │ installment_type│
│ natJur          │       │ ideSeqProc      │       │ num_installments│
│ nome            │       │ obs             │       │ company_id (FK) │
│ fae_id (FK)     │       │ perprocini      │       │ user_id (FK)    │
│ coop/ccp/agro   │       │ perprocfim      │       │ evt_cont_proc_  │
│ optante_simples │       └─────────────────┘       │   id (FK)       │
└─────────────────┘                                 └────────┬────────┘
                                                             │
        ┌────────────────────────────────────────────────────┼──────────────┐
        │                                                    │              │
        ▼                                                    ▼              ▼
┌─────────────────┐                                 ┌─────────────────┐  ┌────────────┐
│   CalcTrib      │                                 │  InfoCRIRRF     │  │InfoIRComplem│
├─────────────────┤                                 ├─────────────────┤  ├────────────┤
│ id (PK)         │                                 │ id (PK)         │  │ id (PK)    │
│ perRef          │                                 │ tpCR (código)   │  │ dtLaudo    │
│ vrBcCpMensal    │                                 │ vrCR            │  │ ide_trab_id│
│ vrBcCp13        │                                 │ vrCR13          │  └────────────┘
│ vrinss          │                                 │ ide_trab_id(FK) │
│ vrinss13        │                                 └────────┬────────┘
│ ide_trab_id(FK) │                                          │
└────────┬────────┘                     ┌────────────────────┼────────────────────┐
         │                              │                    │                    │
         ▼                              ▼                    ▼                    ▼
┌─────────────────┐            ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│ InfoCRContrib   │            │    InfoIR       │  │    InfoRRA      │  │   DedDepen      │
├─────────────────┤            ├─────────────────┤  ├─────────────────┤  ├─────────────────┤
│ id (PK)         │            │ vrRendTrib      │  │ descRRA         │  │ tpRend          │
│ tpCR            │            │ vrRendTrib13    │  │ qtdMesesRRA     │  │ cpfDep          │
│ vrCR            │            │ vrRendMoleGrave │  │ info_crirrf_id  │  │ vlrDeducao      │
│ descrRec        │            │ vrJurosMora     │  └────────┬────────┘  └─────────────────┘
│ calc_trib_id(FK)│            │ vlrRendIsenNTrib│           │
└─────────────────┘            │ vrPrevOficial   │           ▼
                               └─────────────────┘  ┌─────────────────┐
                                                    │  DespProcJud    │
                                                    ├─────────────────┤
                                                    │ vlrDespCustas   │
                                                    │ vlrDespAdvogados│
                                                    └────────┬────────┘
                                                             │
                                                             ▼
                                                    ┌─────────────────┐
                                                    │    IdeAdv       │
                                                    ├─────────────────┤
                                                    │ tpInsc          │
                                                    │ nrInsc (CPF/CNPJ)
                                                    │ vlrAdv          │
                                                    └─────────────────┘
```

### 📋 TABELAS DE RESULTADO/PARCELAMENTO

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                      TABELAS DE CÁLCULO E PARCELAMENTO                          │
├─────────────────────────────────────────────────────────────────────────────────┤

┌───────────────────────────────────────┐       ┌───────────────────────────────────────┐
│           ResultCalc                   │       │           parcelamento                │
├───────────────────────────────────────┤       ├───────────────────────────────────────┤
│ cpf (PK)                              │       │ parcela (PK)                          │
│ proceso (PK)                          │       │ mesano_pagto (PK)                     │
│ periodo (PK)                          │       │ cpf (PK, FK)                          │
│ codfpas                               │       │ proceso (PK)                          │
│ cod_terc                              │       │ periodo (PK)                          │
│ basecal                               │       │ basecal / basecaldec                  │
│ basecaldec                            │       │ insscal / inssdec / insstotal         │
│ insscal / inssdec / insstotal         │       │ gilrat / contribpatronal              │
│ codreceitainss                        │       │ saleduc / incra / senai / sesi        │
│ gilrat / codreceitagilrat             │       │ sebrae / senac / sesc / dpc           │
│ contribpatronal                       │       │ fundaerov / sest / senat              │
│ saleduc / incra / senai / sesi        │       │ senar / sescoop                       │
│ sebrae / senac / sesc / dpc           │       │ (+ todos os códigos de receita)       │
│ fundaerov / sest / senat / senar      │       └───────────────────────────────────────┘
│ sescoop                               │
│ (+ códigos de receita para cada)      │
└───────────────────────────────────────┘

                                ▲                           ▲
                                │                           │
                     SEM PARCELAMENTO               COM PARCELAMENTO
                   (has_installment=False)       (has_installment=True)
```

### 📊 TABELAS DE RETORNO S-5501

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          TABELAS RETORNO S-5501                                  │
├─────────────────────────────────────────────────────────────────────────────────┤

┌─────────────────────┐       ┌─────────────────────┐       ┌─────────────────────┐
│   RetornoS5501      │       │ RetornoS5501Tributo │       │ RetornoS5501Contrib │
├─────────────────────┤       ├─────────────────────┤       ├─────────────────────┤
│ id (PK)             │───────│ id (PK)             │───────│ id (PK)             │
│ repos_webservice_id │       │ retorno_s5501_id(FK)│       │ tributo_id (FK)     │
│ nr_rec_arq_base     │       │ per_ref             │       │ tp_cr               │
│ tp_insc             │       └─────────────────────┘       │ vr_cr               │
│ nr_insc             │                                     └─────────────────────┘
│ nr_proc_trab        │
│ per_apur            │       ┌─────────────────────┐
│ total_periodos      │───────│  RetornoS5501IRRF   │
│ total_contribuicoes │       ├─────────────────────┤
│ total_irrf          │       │ id (PK)             │
│ valor_total_contrib │       │ retorno_s5501_id(FK)│
│ valor_total_irrf    │       │ tp_cr               │
│ valor_total_geral   │       │ vr_cr               │
│ xml_path            │       │ vr_juros_mora       │
│ dt_processamento    │       │ vr_rend_trib        │
└─────────────────────┘       │ desc_rra            │
                              │ qtd_meses_rra       │
                              │ vlr_desp_advogados  │
                              │ vlr_desp_custas     │
                              └─────────────────────┘
```

---

## 🔧 COMPONENTES DO SISTEMA

### 📂 Estrutura de Arquivos

```
python-backend/
├── main.py                    # 🔹 FastAPI (93 endpoints, 7073 linhas)
├── models.py                  # 🔹 SQLAlchemy Models (815 linhas)
├── schemas.py                 # 🔹 Pydantic Schemas
├── database.py                # 🔹 Conexão SQLite
├── config.py                  # 🔹 Configurações (ambiente, JWT, etc)
├── calculation_logic.py       # 🔹 Lógica de cálculo tributos
├── calculation_imposto.py     # 🔹 Cálculo específico impostos
├── validators.py              # 🔹 Validadores de dados
├── scheduler_s5501.py         # 🔹 Scheduler automático S-5501
├── s2501.db                   # 🔹 Banco SQLite
├── Repositorio_XML/           # 🔹 XMLs gerados/retornos
│   ├── S2501_*.xml            
│   ├── S2501_*_ASSINADO.xml   
│   └── S2501_*_RETORNO_*.xml  
│
├── esocial/                   # 🔹 Módulo eSocial
│   ├── xml_generator.py       # Geração XML S-2501 (1084 linhas)
│   ├── xml_signer.py          # Assinatura digital (198 linhas)
│   ├── xml_validator.py       # Validação estrutura XML
│   ├── xsd_validator.py       # Validação contra XSD
│   ├── esocial_client.py      # Cliente SOAP (917 linhas)
│   ├── s5501_parser.py        # Parser retorno S-5501 (294 linhas)
│   ├── s5501_endpoints.py     # Endpoints específicos S-5501
│   ├── comparador_dados.py    # Comparação para retificação (411 linhas)
│   ├── certificate_manager.py # Gerenciamento certificados
│   └── s2555_generator.py     # Gerador S-2555 (exclusão)
│
├── services/                  # 🔹 Serviços externos
│   ├── serpro_service.py      # API SERPRO (CPF/CNPJ/Simples)
│   └── caepf_simples_service.py
│
└── certificados/              # 🔹 Certificados A1 (.pfx)
```

---

## 🔐 FLUXO DE ASSINATURA DIGITAL

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         ASSINATURA DIGITAL XML                                   │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌─────────────┐ │
│  │ Certificado  │     │   signxml    │     │     XML      │     │    XML      │ │
│  │    .PFX      │────▶│   library    │────▶│   Signed     │────▶│  _ASSINADO  │ │
│  │              │     │              │     │              │     │    .xml     │ │
│  └──────────────┘     └──────────────┘     └──────────────┘     └─────────────┘ │
│        │                     │                     │                            │
│        ▼                     ▼                     ▼                            │
│  ┌──────────────────────────────────────────────────────────────┐              │
│  │ • Extração via cryptography (pkcs12.load_key_and_certificates)│              │
│  │ • Private Key + Certificate + Chain                           │              │
│  │ • Método: XMLSigner (enveloped)                               │              │
│  │ • Algoritmo assinatura: rsa-sha256                            │              │
│  │ • Algoritmo digest: sha256                                    │              │
│  │ • Canonicalization: http://www.w3.org/TR/2001/REC-xml-c14n   │              │
│  └──────────────────────────────────────────────────────────────┘              │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📡 COMUNICAÇÃO SOAP COM eSocial

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        WEBSERVICE eSocial (SOAP 1.1)                             │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  AMBIENTES:                                                                      │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │ PRODUÇÃO:                                                                 │   │
│  │   Envio:    https://webservices.esocial.gov.br/.../WsEnviarLoteEventos  │   │
│  │   Consulta: https://webservices.esocial.gov.br/.../WsConsultarLoteEventos│   │
│  ├──────────────────────────────────────────────────────────────────────────┤   │
│  │ PRODUÇÃO RESTRITA (Homologação):                                         │   │
│  │   Envio:    https://webservices.producaorestrita.esocial.gov.br/...     │   │
│  │   Consulta: https://webservices.producaorestrita.esocial.gov.br/...     │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  ESTRUTURA DO LOTE:                                                              │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │ <soapenv:Envelope>                                                        │   │
│  │   <soapenv:Header/>                                                       │   │
│  │   <soapenv:Body>                                                          │   │
│  │     <v1:EnviarLoteEventos>                                                │   │
│  │       <v1:loteEventos>                                                    │   │
│  │         <eSocial xmlns="...lote/eventos/envio/v1_1_1">                   │   │
│  │           <envioLoteEventos grupo="1">                                    │   │
│  │             <ideEmpregador>                                               │   │
│  │               <tpInsc>1</tpInsc>                                          │   │
│  │               <nrInsc>CNPJ</nrInsc>                                       │   │
│  │             </ideEmpregador>                                              │   │
│  │             <ideTransmissor>...</ideTransmissor>                          │   │
│  │             <eventos>                                                      │   │
│  │               <evento Id="ID...">                                         │   │
│  │                 <!-- XML S-2501 ASSINADO -->                              │   │
│  │               </evento>                                                    │   │
│  │             </eventos>                                                     │   │
│  │           </envioLoteEventos>                                             │   │
│  │         </eSocial>                                                        │   │
│  │       </v1:loteEventos>                                                   │   │
│  │     </v1:EnviarLoteEventos>                                               │   │
│  │   </soapenv:Body>                                                         │   │
│  │ </soapenv:Envelope>                                                       │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  RESPOSTAS:                                                                      │
│  ┌──────────────┬───────────────────────────────────────────────────────────┐   │
│  │ cdResposta   │ Significado                                               │   │
│  ├──────────────┼───────────────────────────────────────────────────────────┤   │
│  │     201      │ ✅ Lote recebido com sucesso                              │   │
│  │     301      │ ⏳ Lote ainda em processamento                            │   │
│  │     401      │ ❌ Erro de validação do lote                              │   │
│  │     402      │ ❌ Erro de validação do evento                            │   │
│  │     501      │ ❌ Erro interno do servidor                               │   │
│  └──────────────┴───────────────────────────────────────────────────────────┘   │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## ⏱️ SCHEDULER AUTOMÁTICO S-5501

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                      SCHEDULER AUTOMÁTICO S-5501                                 │
│                         (APScheduler - 15 min)                                   │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  FLUXO DE EXECUÇÃO:                                                              │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │                                                                           │   │
│  │  ┌──────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────┐ │   │
│  │  │ Startup  │────▶│ Buscar regs  │────▶│  Consultar   │────▶│ Processar│ │   │
│  │  │ Backend  │     │ pendentes    │     │   eSocial    │     │  S-5501  │ │   │
│  │  └──────────┘     └──────────────┘     └──────────────┘     └──────────┘ │   │
│  │       │                  │                    │                    │      │   │
│  │       │                  ▼                    ▼                    ▼      │   │
│  │       │          ReposWebService      ESocialClient        RetornoS5501  │   │
│  │       │          WHERE:               consultar_lote()    + Tributos     │   │
│  │       │          • protocolo != NULL                      + IRRF         │   │
│  │       │          • status = 'S'                                          │   │
│  │       │          • NOT IN RetornoS5501                                   │   │
│  │       │                                                                   │   │
│  │       └──────────────────────────────────────────────────────────────────│   │
│  │                                                                           │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  LOGS:                                                                           │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │ • s5501_scheduler.log        - Log rotativo (100KB, 2 backups)           │   │
│  │ • s5501_scheduler_resumo.json - Últimas 50 execuções (JSON estruturado)  │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  CONFIGURAÇÃO (config.py):                                                       │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │ • SCHEDULER_INTERVAL_MINUTES = 15                                         │   │
│  │ • SCHEDULER_ALERT_DAYS = 7  (alerta após X dias sem retorno)             │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔢 PARCELAMENTO DE TRIBUTOS

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         SISTEMA DE PARCELAMENTO                                  │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  TIPOS SUPORTADOS:                                                               │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │ 1. JUDICIAL          - Parcelamento determinado judicialmente            │   │
│  │ 2. ACORDO (art. 916) - Acordo trabalhista (art. 916 CPC)                 │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  FLUXO DE GERAÇÃO:                                                               │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │                                                                           │   │
│  │  IdeTrab.has_installment = True?                                          │   │
│  │         │                                                                 │   │
│  │    ┌────┴────┐                                                            │   │
│  │    │   SIM   │                                                            │   │
│  │    └────┬────┘                                                            │   │
│  │         ▼                                                                 │   │
│  │  ┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐  │   │
│  │  │ Parcela 1        │     │ Parcela 2        │     │ Parcela N        │  │   │
│  │  │ (1ª parcela)     │     │ (2ª parcela)     │ ... │ (Última)         │  │   │
│  │  ├──────────────────┤     ├──────────────────┤     ├──────────────────┤  │   │
│  │  │ • ideEmpregador  │     │ • ideEmpregador  │     │ • ideEmpregador  │  │   │
│  │  │ • ideProc        │     │ • ideProc        │     │ • ideProc        │  │   │
│  │  │ • ideTrab        │     │ • ideTrab        │     │ • ideTrab        │  │   │
│  │  │ • calcTrib ✅    │     │ • calcTrib ✅    │     │ • calcTrib ✅    │  │   │
│  │  │ • infoCRIRRF ✅  │     │ • infoCRIRRF ✅  │     │ • infoCRIRRF ✅  │  │   │
│  │  │ • infoIRComplem ✅│     │                  │     │                  │  │   │
│  │  └──────────────────┘     └──────────────────┘     └──────────────────┘  │   │
│  │         │                        │                        │              │   │
│  │         ▼                        ▼                        ▼              │   │
│  │  S2501_*_P01.xml          S2501_*_P02.xml          S2501_*_PNN.xml      │   │
│  │                                                                           │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  OBS NO XML (campo observação):                                                  │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │ • Judicial:  "1ª parcela Judicial"                                        │   │
│  │ • Acordo:    "1ª parcela art. 916 CPC"                                    │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 RETIFICAÇÃO DE EVENTOS

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         SISTEMA DE RETIFICAÇÃO                                   │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  DETECÇÃO AUTOMÁTICA:                                                            │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │                                                                           │   │
│  │  1. Verifica se existe envio com status='S' para CPF+Processo            │   │
│  │  2. Se existe → IndRetif=2 (Retificação) + nrRecibo do envio anterior    │   │
│  │  3. Se não existe → IndRetif=1 (Original)                                 │   │
│  │                                                                           │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  COMPARAÇÃO DE DADOS (comparador_dados.py):                                      │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │                                                                           │   │
│  │  XML Anterior ◄─────────► Dados Atuais do Banco                          │   │
│  │       │                          │                                        │   │
│  │       ▼                          ▼                                        │   │
│  │  extrair_dados_xml()      coletar_dados_atuais()                         │   │
│  │       │                          │                                        │   │
│  │       └──────────┬───────────────┘                                        │   │
│  │                  ▼                                                        │   │
│  │           COMPARAÇÃO                                                      │   │
│  │                  │                                                        │   │
│  │       ┌──────────┴──────────┐                                             │   │
│  │       ▼                     ▼                                             │   │
│  │  TEM ALTERAÇÕES?       SEM ALTERAÇÕES?                                    │   │
│  │       │                     │                                             │   │
│  │       ▼                     ▼                                             │   │
│  │  ✅ Gera XML           ❌ BLOQUEIA                                        │   │
│  │  com lista de          "Nenhuma alteração                                 │   │
│  │  diferenças             detectada nos dados"                              │   │
│  │                                                                           │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  CAMPOS COMPARADOS:                                                              │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │ • Contribuições por período (tpCR, vrCR)                                  │   │
│  │ • IRRF por código de receita                                              │   │
│  │ • Bases de cálculo (vrBcCp13, vrBcCpMensal)                              │   │
│  │ • Períodos adicionados/removidos                                          │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📊 CÓDIGOS DE RECEITA (Tabela 29 eSocial)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                    CÓDIGOS DE RECEITA PRINCIPAIS                                 │
├────────┬────────────────────────────────────────────────────────────────────────┤
│ CÓDIGO │ DESCRIÇÃO                                                              │
├────────┼────────────────────────────────────────────────────────────────────────┤
│ 108201 │ INSS Segurado Empregado                                                │
│ 108251 │ INSS 13º Salário                                                       │
│ 108301 │ INSS Contribuição Patronal                                             │
│ 108351 │ INSS 13º Patronal                                                      │
│ 108401 │ GILRAT (Acidente de Trabalho)                                          │
│ 108451 │ GILRAT 13º                                                             │
│ 108501 │ Salário Educação                                                       │
│ 108601 │ INCRA                                                                  │
│ 108701 │ SENAI                                                                  │
│ 108702 │ SESI                                                                   │
│ 108703 │ SEBRAE                                                                 │
│ 108704 │ SENAC                                                                  │
│ 108705 │ SESC                                                                   │
│ 108706 │ DPC                                                                    │
│ 108707 │ Fundo Aeroviário                                                       │
│ 108708 │ SEST                                                                   │
│ 108709 │ SENAT                                                                  │
│ 108710 │ SENAR                                                                  │
│ 108711 │ SESCOOP                                                                │
├────────┼────────────────────────────────────────────────────────────────────────┤
│ 056101 │ IRRF - Rendimentos Tributáveis                                         │
│ 056111 │ IRRF - 13º Salário                                                     │
│ 056106 │ IRRF - RRA (Rendimentos Recebidos Acumuladamente)                      │
│ 056107 │ IRRF - RRA 13º                                                         │
└────────┴────────────────────────────────────────────────────────────────────────┘
```

---

## 🏁 RESUMO DAS FUNCIONALIDADES

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                    FUNCIONALIDADES DO WEBSERVICE S-2501                          │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ✅ GERAÇÃO DE XML                                                               │
│     • XML S-2501 completo conforme XSD v_S_01_03_00                             │
│     • Suporte a parcelamento (múltiplos XMLs por trabalhador)                   │
│     • Detecção automática de retificação                                         │
│     • Validação de estrutura e XSD                                               │
│     • Comparação de dados antes de retificação                                   │
│                                                                                  │
│  ✅ ASSINATURA DIGITAL                                                           │
│     • Certificado A1 (.pfx)                                                      │
│     • XMLDSig enveloped (RSA-SHA256)                                             │
│     • Gerenciamento de certificados (upload, ativação, exclusão)                 │
│                                                                                  │
│  ✅ COMUNICAÇÃO eSocial                                                          │
│     • Envio via SOAP 1.1                                                         │
│     • Consulta de protocolo                                                      │
│     • Suporte a produção e homologação                                           │
│     • Tratamento de erros e ocorrências                                          │
│                                                                                  │
│  ✅ RETORNO S-5501                                                               │
│     • Download automático                                                         │
│     • Parser completo do XML                                                      │
│     • Armazenamento estruturado (tributos, IRRF)                                 │
│     • Scheduler automático (15 min)                                              │
│                                                                                  │
│  ✅ REPOSITÓRIO XML                                                              │
│     • Armazenamento local (Repositorio_XML/)                                     │
│     • Histórico de envios/retornos                                               │
│     • Download e preview                                                          │
│                                                                                  │
│  ✅ INTEGRAÇÕES                                                                  │
│     • SERPRO (CPF, CNPJ, Simples Nacional, CAEPF)                               │
│     • MongoDB (S-2500 drafts e processos)                                        │
│     • Cálculo automático de tributos                                             │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📈 ESTATÍSTICAS DO CÓDIGO

| Componente | Linhas | Descrição |
|------------|--------|-----------|
| `main.py` | 7.073 | API FastAPI completa |
| `xml_generator.py` | 1.084 | Geração XML S-2501 |
| `esocial_client.py` | 917 | Cliente SOAP |
| `models.py` | 815 | Models SQLAlchemy |
| `scheduler_s5501.py` | 469 | Scheduler automático |
| `comparador_dados.py` | 411 | Comparação retificação |
| `s5501_parser.py` | 294 | Parser retorno |
| `xml_signer.py` | 198 | Assinatura digital |

**Total: ~11.261 linhas de código Python no backend S-2501**

---

*Documento gerado em 29/01/2026 - Sistema eSocial S-2501*
