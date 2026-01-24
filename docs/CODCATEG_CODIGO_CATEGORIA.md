# 📋 CÓDIGO DE CATEGORIA (codCateg) - Documentação Completa

> **Documento de Referência Técnica para Sistema eSocial S-2500/S-2501**
> Última atualização: Janeiro 2026

---

## 📌 O QUE É O CÓDIGO DE CATEGORIA?

O **codCateg** (Código de Categoria do Trabalhador) é um campo **OBRIGATÓRIO** no eSocial que identifica a **natureza do vínculo** entre o trabalhador e o empregador.

### Definição Oficial
- **Campo**: `codCateg`
- **Tipo**: Numérico (3 dígitos)
- **Tabela de Referência**: **Tabela 01 do eSocial** - Categorias de Trabalhadores
- **Obrigatoriedade**: **OBRIGATÓRIO** em eventos S-2500 e S-2501

### Onde é Usado
| Evento | Localização no XML | Obrigatoriedade |
|--------|-------------------|-----------------|
| **S-2500** | `evtProcTrab/infoTrab/infoContr/codCateg` | OC (Obrigatório Condicional) |
| **S-2501** | Herdado do S-2500 | Via cache |
| **S-1200** | `evtRemun/dmDev/infoPerApur/ideEstabLot/remunPerApur` | Obrigatório |
| **S-2200** | `evtAdmissao/vinculo/infoContrato` | Obrigatório |

---

## 🗂️ TABELA COMPLETA DE CATEGORIAS

### Grupo 1XX - Empregados

| Código | Descrição | Uso Comum |
|--------|-----------|-----------|
| **101** | Empregado - Geral, inclusive o empregado público da administração direta ou indireta contratado pela CLT | ✅ Mais comum |
| **102** | Empregado - Trabalhador Rural por Pequeno Prazo da Lei 11.718/2008 | Rural temporário |
| **103** | Empregado - Aprendiz | Jovem aprendiz |
| **104** | Empregado - Doméstico | Trabalho doméstico |
| **105** | Empregado - contrato a termo firmado nos termos da Lei 9.601/98 | Contrato especial |
| **106** | Empregado - contrato por prazo determinado nos termos da Lei 6.019/74 | Trabalho temporário |
| **107** | Trabalhador não vinculado ao RGPS com direito à GFIP/SEFIP | Casos especiais |
| **108** | Empregado - contrato de trabalho intermitente | Lei 13.467/2017 |
| **109** | Empregado - contrato verde e amarelo | Lei 13.874/2019 (extinto) |
| **110** | Empregado - Trabalhador Rural por Prazo Indeterminado | Rural permanente |
| **111** | Empregado - Contrato de trabalho intermitente | Reforma trabalhista |

### Grupo 2XX - Trabalhadores Avulsos

| Código | Descrição | Uso Comum |
|--------|-----------|-----------|
| **201** | Trabalhador Avulso Portuário | Portos |
| **202** | Trabalhador Avulso Não Portuário | Outros avulsos |

### Grupo 3XX - Servidores Públicos

| Código | Descrição | Regime |
|--------|-----------|--------|
| **301** | Servidor Público Titular de Cargo Efetivo - RPPS | Estatutário |
| **302** | Servidor Público Ocupante de Cargo exclusivo em comissão - RPPS | Comissionado |
| **303** | Exercente de Mandato Eletivo | Eletivo |
| **304** | Servidor Público Contratado por Tempo Determinado - Sujeito a regime especial | CLT público |
| **305** | Servidor Público indicado para conselho ou órgão representativo | Conselho |
| **306** | Servidor Público Contratado por Tempo Determinado - Legislação Federal | CLT federal |
| **307** | Militar Efetivo | Forças armadas |
| **308** | Conscrito | Serviço militar |
| **309** | Agente Político | Cargos políticos |

### Grupo 7XX - Contribuintes Individuais (TSVE)

| Código | Descrição | Tipo |
|--------|-----------|------|
| **701** | Contribuinte individual - Autônomo em geral | Autônomo |
| **711** | Contribuinte individual - Transportador autônomo | Transporte |
| **712** | Contribuinte individual - Transportador autônomo passageiros | Taxi/app |
| **721** | Contribuinte individual - Diretor não empregado com FGTS | Diretor |
| **722** | Contribuinte individual - Diretor não empregado sem FGTS | Diretor s/ FGTS |
| **723** | Contribuinte individual - Empresário, sócio e membro de conselho | Empresário |
| **731** | Contribuinte individual - MEI | Microempreendedor |
| **734** | Contribuinte individual - Transportador cooperado | Cooperativa |
| **738** | Contribuinte individual - Cooperado de produção | Cooperativa |
| **741** | Contribuinte individual - Microempresário | ME |
| **751** | Contribuinte individual - Magistrado | Judiciário |
| **761** | Contribuinte individual - Associado eleito para cargo de direção | Associação |
| **771** | Contribuinte individual - Membro de conselho tutelar | Conselho tutelar |

### Grupo 9XX - Outros (TSVE)

| Código | Descrição | Uso |
|--------|-----------|-----|
| **901** | Estagiário | Estágio |
| **902** | Médico Residente | Residência |
| **903** | Bolsista (Lei 8.958/94, Art. 4) | Bolsa pesquisa |
| **904** | Participante de Programa de Educação/Treinamento | Treinamento |
| **905** | Beneficiário de auxílio-acidentário | INSS |

---

## 🔗 RELAÇÃO COM OUTROS CAMPOS

### Campos que Dependem de codCateg

```
codCateg → Define validação de:
├── natAtividade (1=urbano, 2=rural)
│   └── Obrigatório se codCateg = 1XX, 2XX, 3XX, 721, 722
├── infoAgNocivo (agente nocivo)
│   └── Obrigatório se codCateg = 1XX, 2XX, 3XX, 731, 734, 738
├── infoInterm (trabalho intermitente)
│   └── Obrigatório se codCateg = 111 (intermitente)
├── mtvDeslig (tabela 19 - CLT)
│   └── Se codCateg = 1XX, 3XX com CLT
└── mtvDesligTSV (tabela 25 - TSVE)
    └── Se codCateg = 7XX, 9XX
```

### Fluxo de Validação

```
1. Usuário seleciona codCateg
2. Sistema valida:
   - Se 1XX-3XX: natAtividade obrigatório
   - Se 111: infoInterm obrigatório
   - Se 7XX/9XX: usar mtvDesligTSV (não mtvDeslig)
3. XML gerado com codCateg
4. Cache atualizado para S-2501
```

---

## 💾 ARMAZENAMENTO NO SISTEMA

### No S-2500 (MongoDB - s2500_drafts)

```javascript
{
  "formData": {
    "infoContr": {
      "codCateg": "101",      // <- AQUI
      "tpContr": "1",
      "indContr": "S",
      // ...
    }
  }
}
```

### Cache S-2500 → S-2501 (MongoDB - s2500_worker_cache)

```javascript
{
  "cpf": "12345678901",
  "company_id": 1,
  "codCateg": "101",            // <- Principal campo do cache
  "matricula": "EMP001",
  "nmTrab": "João Silva",
  "nrProcTrab": "0001234-20.2025.5.02.0001",
  "cached_at": ISODate("2025-01-24"),
  "expires_at": ISODate("2025-04-24"), // 90 dias
  "source": "S-2500"
}
```

---

## 📤 INTEGRAÇÃO S-2500 → S-2501

### Por que o Cache é Necessário?

1. **S-2500**: Processo trabalhista com dados contratuais
2. **S-2501**: Tributos do mesmo processo
3. **codCateg** é informado no S-2500 mas **necessário** para cálculos no S-2501
4. Cache evita redigitação e garante consistência

### Fluxo de Dados

```
┌─────────────────────────────────────────────────────────────────┐
│                        FLUXO DO CACHE                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  [Usuário]                                                      │
│      │                                                          │
│      ▼                                                          │
│  ┌─────────────────┐                                           │
│  │   S-2500 Form   │  Step 5: codCateg = 101                   │
│  │   (8 Steps)     │  CPF = 12345678901                        │
│  └────────┬────────┘                                           │
│           │                                                     │
│           ▼                                                     │
│  ┌─────────────────┐    ┌──────────────────────────┐          │
│  │  POST /draft    │───▶│ MongoDB: s2500_drafts    │          │
│  │  (salva S-2500) │    └──────────────────────────┘          │
│  └────────┬────────┘                                           │
│           │                                                     │
│           ▼                                                     │
│  ┌─────────────────┐    ┌──────────────────────────┐          │
│  │ CACHE AUTOMÁTICO│───▶│ MongoDB: s2500_worker_   │          │
│  │ (codCateg+CPF)  │    │          cache           │          │
│  └────────┬────────┘    └──────────────────────────┘          │
│           │                                                     │
│           │  ... DEPOIS ...                                     │
│           │                                                     │
│           ▼                                                     │
│  ┌─────────────────┐    ┌──────────────────────────┐          │
│  │   S-2501 Form   │◀──│ GET /api/s2500/cache/    │          │
│  │ (Recebe cache)  │    │     {cpf}                │          │
│  └─────────────────┘    └──────────────────────────┘          │
│           │                                                     │
│           ▼                                                     │
│  ┌─────────────────┐                                           │
│  │ codCateg já     │                                           │
│  │ preenchido!     │                                           │
│  └─────────────────┘                                           │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Campos do Cache

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `cpf` | String(11) | CPF do trabalhador (chave) | ✅ |
| `company_id` | Int | ID da empresa no SQL | ✅ |
| `codCateg` | String(3) | Código de categoria | ✅ |
| `matricula` | String | Matrícula do empregado | Não |
| `nmTrab` | String | Nome do trabalhador | Não |
| `dtNascto` | String | Data nascimento | Não |
| `nrProcTrab` | String | Número processo trabalhista | Não |
| `tpContr` | String | Tipo de contrato | Não |
| `indContr` | String | Indicativo contrato | Não |
| `cached_at` | DateTime | Data do cache | ✅ |
| `expires_at` | DateTime | Expira em 90 dias | ✅ |
| `source` | String | "S-2500" | ✅ |

---

## 🖥️ IMPLEMENTAÇÃO NO FRONTEND

### Step 5 - ContractInfo (S-2500)

Localização: `frontend/src/components/wizard/Step5ContractInfo.js`

```jsx
// Campo codCateg com dropdown
<FormControl fullWidth required>
  <InputLabel>Código de Categoria</InputLabel>
  <Select
    name="codCateg"
    value={data.codCateg || ''}
    onChange={handleChange}
  >
    <MenuItem value="101">101 - Empregado Geral CLT</MenuItem>
    <MenuItem value="102">102 - Trabalhador Rural Pequeno Prazo</MenuItem>
    <MenuItem value="103">103 - Aprendiz</MenuItem>
    <MenuItem value="104">104 - Doméstico</MenuItem>
    {/* ... outras opções ... */}
  </Select>
</FormControl>
```

### Validação no WizardContext

```javascript
// WizardContext.js - Validação Step 5
const isStep5Valid = () => {
  return formData.infoContr?.tpContr && formData.infoContr?.codCateg;
};
```

---

## 📑 REFERÊNCIAS

- **Leiaute eSocial S-1.2**: Eventos S-2500 e S-2501
- **Tabela 01 eSocial**: Categorias de Trabalhadores
- **Manual de Orientação do eSocial (MOS)**: Capítulo sobre eventos trabalhistas
- **XSD evtProcTrab**: Schema do evento S-2500

---

## ✅ CHECKLIST DE IMPLEMENTAÇÃO

- [x] Campo codCateg no Step 5 do S-2500
- [x] Dropdown com categorias válidas
- [x] Validação de obrigatoriedade
- [x] Geração correta no XML
- [ ] Cache automático ao salvar S-2500
- [ ] Endpoint GET /api/s2500/cache/{cpf}
- [ ] Integração com S-2501 (busca do cache)

---

*Documento gerado para o Sistema eSocial S-2500/S-2501*
*Projeto RealizandoPrev - Janeiro 2026*
