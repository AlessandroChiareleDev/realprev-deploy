# 📋 Contexto de Aplicação Real - Evento S-2501 do eSocial

## 🎯 O que é o Evento S-2501?

O **S-2501 - Informações de Contribuições Decorrentes de Processo Trabalhista** é um evento do eSocial utilizado para informar os valores de tributos (contribuições previdenciárias e imposto de renda) decorrentes de decisões condenatórias ou homologatórias proferidas pela Justiça do Trabalho.

### Quando é utilizado?

- Após decisão judicial trabalhista (sentença ou acordo)
- Quando há condenação ao pagamento de verbas com incidência tributária
- Para regularizar contribuições previdenciárias (INSS) e IRRF de processos trabalhistas
- Substituiu a antiga GFIP 650/660 para processos trabalhistas

---

## 📊 Estrutura do Evento S-2501

O evento S-2501 possui a seguinte hierarquia de informações:

```
S-2501
├── ideEmpregador (Identificação do Empregador)
│   ├── tpInsc (Tipo: CNPJ ou CPF)
│   ├── nrInsc (Número da inscrição)
│   └── Dados complementares (CNAE, Natureza Jurídica)
│
├── ideProc (Identificação do Processo)
│   ├── nrProcTrab (Número do processo trabalhista)
│   ├── perApurPgto (Período de apuração do pagamento)
│   ├── obs (Observações)
│   └── Período de abrangência do processo
│
├── ideTrab (Identificação do Trabalhador)
│   └── cpfTrab (CPF do trabalhador reclamante)
│
├── calcTrib (Cálculo dos Tributos)
│   ├── perRef (Período de referência - competência)
│   ├── vrBcCpMensal (Base de cálculo INSS mensal)
│   ├── vrBcCp13 (Base de cálculo INSS 13º)
│   ├── infoCRContrib (Códigos de Receita - contribuições)
│   │   ├── tpCR (Tipo do código de receita)
│   │   └── vrCR (Valor da contribuição)
│   └── Outros campos de base de cálculo
│
├── infoCRIRRF (Imposto de Renda)
│   ├── tpCR (Código de receita IRRF)
│   ├── vrCR (Valor IRRF mensal)
│   └── vrCR13 (Valor IRRF 13º)
│
├── infoIR (Informações complementares IR)
│   ├── Rendimentos tributáveis
│   ├── Deduções
│   └── Dependentes
│
├── infoRRA (Rendimentos Recebidos Acumuladamente)
│   ├── descRRA (Descrição do RRA)
│   └── qtdMesesRRA (Quantidade de meses)
│
└── despProcJud (Despesas Processuais)
    ├── vlrDespCustas (Custas processuais)
    └── vlrDespAdvogados (Honorários advocatícios)
```

---

## 🔧 Como Nosso Sistema Implementa o S-2501

### 1. Identificação do Empregador (`ideEmpregador`)

**No sistema:**
- Aba "Empregador" no formulário
- Campo `tpInsc`: Tipo de inscrição (1=CNPJ, 2=CPF)
- Campo `nrInsc`: Número formatado automaticamente
- Campo `codCNAE`: Código de atividade econômica (formato 0000-0/00)
- Campo `natJur`: Natureza jurídica
- Campo `fae_id`: Vinculação com alíquota FAE (Fundo de Acidente de Trabalho)

**Funcionalidade:**
```javascript
// Formatação automática baseada no tipo
if (formData.ideEmpregador.tplnsc === '1') {
    // CNPJ: 00.000.000/0000-00
    formattedValue = formatCNPJ(value);
} else {
    // CPF: 000.000.000-00
    formattedValue = formatCPF(value);
}
```

### 2. Identificação do Processo (`evtContProc`)

**No sistema:**
- Aba "Processo" no formulário
- Campo `tpProc`: Tipo do processo (1=Judicial, 2=Administrativo)
- Campo `nrProcTrab`: Número do processo com formatação judicial
- Campo `perApurPgto`: Período de apuração (MM/YYYY)
- Campo `perprocini` / `perprocfim`: Período de abrangência

**Funcionalidade:**
```javascript
// Formato do número do processo judicial
// 0000000-00.0000.0.00.0000
formatProcessoJudicial(value);
```

### 3. Identificação do Trabalhador (`ideTrab`)

**No sistema:**
- Aba "Trabalhador" no formulário
- Campo `cpfTrab`: CPF do reclamante (formatado)
- Campo `observacao`: Observações sobre o trabalhador
- Modal de seleção de trabalhadores já cadastrados

**Funcionalidade:**
- Consulta por CPF no banco de dados
- Lista de trabalhadores para seleção rápida
- Formatação automática do CPF

### 4. Cálculo de Tributos (`calculoTributos`)

**No sistema:**
- Aba "Cálculos de Tributos" no formulário
- Array dinâmico de períodos (adicionar/remover)
- Cada período contém:
  - `perRef`: Competência (MM/YYYY)
  - `vrBcCpMensal`: Base INSS mensal
  - `vrinss`: Valor INSS calculado
  - `vrBcCp13`: Base INSS 13º
  - `vrinss13`: Valor INSS 13º calculado
  - `infoCRContrib`: Códigos de receita

**Funcionalidade principal - Cálculo automático:**
```python
# Backend: calculation_logic.py
def calculate_contributions(base_mensal, base_13, aliquota_fae):
    # Calcula INSS patronal (20%)
    inss_patronal = base_mensal * 0.20
    
    # Calcula RAT/GILRAT ajustado
    rat_ajustado = base_mensal * aliquota_fae
    
    # Calcula outras entidades (Sistema S)
    outras_entidades = base_mensal * aliquota_terceiros
    
    # Total de contribuições
    return inss_patronal + rat_ajustado + outras_entidades
```

### 5. Imposto de Renda (`infoCRIRRF` e `infoIR`)

**No sistema:**
- Aba "Imposto de Renda / Moléstia Grave"
- Código de receita IRRF
- Valores mensais e de 13º
- Suporte a isenção por moléstia grave (CID)
- Data do laudo médico

**Campos especiais:**
- `indMolesGrave`: Indicador de moléstia grave
- `dtLaudo`: Data do laudo médico
- Deduções específicas

### 6. RRA - Rendimentos Recebidos Acumuladamente

**No sistema:**
- Aba "RRA" no formulário
- `descRRA`: Natureza do rendimento
- `qtdMesesRRA`: Quantidade de meses para cálculo

**Importância:**
O RRA permite tributação diferenciada quando o trabalhador recebe valores referentes a múltiplos meses de uma só vez, evitando tributação excessiva.

### 7. Rendimentos Isentos (`rendIsen0561`)

**No sistema:**
- Aba "Rendimentos Isentos"
- Valores que não sofrem tributação
- Classificação por tipo de isenção

### 8. Deduções (`dedDepen` e `dedSusp`)

**No sistema:**
- Aba "Deduções"
- Deduções por dependentes
- Deduções suspensas por decisão judicial
- Vinculação com CPF do dependente

### 9. Pensão Alimentícia (`penAlim` e `benefPen`)

**No sistema:**
- Aba "Pensão Alimentícia"
- Valor da pensão
- CPF do beneficiário
- Tipo de rendimento afetado

### 10. Processo de Não Retenção (`infoProcRet`)

**No sistema:**
- Aba "Proc. Não Retenção"
- Número do processo de suspensão
- Código de suspensão
- Valores com retenção suspensa

### 11. Dependentes (`infoIRComplem.infoDep`)

**No sistema:**
- Aba "Dependentes"
- Array dinâmico de dependentes
- CPF, nome, data de nascimento
- Tipo de dependente (cônjuge, filho, etc.)
- Descrição do dependente

---

## 💡 Funcionalidades Especiais do Sistema

### 1. Cálculo Automático de Tributos

O sistema calcula automaticamente:

| Tributo | Base de Cálculo | Alíquota |
|---------|-----------------|----------|
| INSS Patronal | Remuneração | 20% |
| RAT/GILRAT | Remuneração | Variável (FAE) |
| Terceiros | Remuneração | Conforme FPAS |
| INSS Segurado | Remuneração | Tabela progressiva |

### 2. Tabelas de Referência Importadas

O sistema possui importação de tabelas oficiais:
- **CNAE**: Classificação de atividades econômicas
- **FPAS**: Fundo de Previdência e Assistência Social
- **FAE/GILRAT**: Alíquotas de acidente de trabalho
- **Códigos de Receita**: CR para INSS e IRRF
- **Tipos de Dependente**: Classificação oficial

### 3. Códigos de Receita (CR) Suportados

**Contribuições Previdenciárias:**
- CR 1138 - INSS Patronal
- CR 1141 - RAT
- CR 1170 - Terceiros
- CR 1099 - Segurado

**Imposto de Renda:**
- CR 0561 - IRRF sobre rendimentos
- CR 0588 - IRRF sobre RRA
- CR 1889 - IRRF sobre 13º

### 4. Exportação e Repositório WebService

**No sistema:**
- Aba "Repositório WebService"
- Armazenamento de XMLs gerados
- Histórico de envios
- Status de processamento

---

## 📈 Fluxo de Trabalho Típico

```
1. CADASTRO DO EMPREGADOR
   └── Informar CNPJ/CPF, CNAE, Natureza Jurídica
   └── Selecionar alíquota FAE apropriada

2. CADASTRO DO PROCESSO
   └── Informar número do processo trabalhista
   └── Definir período de apuração
   └── Informar período de abrangência

3. CADASTRO DO TRABALHADOR
   └── Informar CPF do reclamante
   └── Adicionar observações relevantes

4. LANÇAMENTO DOS CÁLCULOS
   └── Adicionar períodos (competências)
   └── Informar bases de cálculo
   └── Sistema calcula automaticamente os tributos

5. INFORMAÇÕES DE IRRF
   └── Verificar se há moléstia grave
   └── Informar valores de IR
   └── Cadastrar RRA se aplicável

6. DEDUÇÕES E DEPENDENTES
   └── Cadastrar dependentes
   └── Informar deduções legais
   └── Pensão alimentícia se houver

7. CÁLCULO E VALIDAÇÃO
   └── Executar cálculo completo
   └── Revisar resultados no modal
   └── Validar valores

8. SALVAR E EXPORTAR
   └── Salvar no banco de dados
   └── Gerar XML para envio ao eSocial
   └── Armazenar no repositório
```

---

## 🎯 Benefícios do Sistema

| Benefício | Descrição |
|-----------|-----------|
| **Automatização** | Cálculos complexos feitos automaticamente |
| **Conformidade** | Estrutura alinhada com leiaute oficial do eSocial |
| **Produtividade** | Interface intuitiva com formatação automática |
| **Rastreabilidade** | Histórico de cálculos e logs de auditoria |
| **Segurança** | RBAC com controle de acesso por perfil |
| **Validação** | Verificação de campos obrigatórios e formatos |

---

## 📚 Referências Legais

- **Leiaute eSocial versão S-1.2** (ou superior)
- **IN RFB nº 2110/2022** - Contribuições previdenciárias
- **Manual de Orientação do eSocial (MOS)**
- **Tabelas do eSocial** - Códigos e classificações

---

## 🔄 Integração com eSocial

O sistema prepara os dados no formato esperado pelo eSocial:

```xml
<!-- Estrutura simplificada do XML S-2501 -->
<eSocial>
  <evtContProc>
    <ideEvento>...</ideEvento>
    <ideEmpregador>
      <tpInsc>1</tpInsc>
      <nrInsc>12345678000199</nrInsc>
    </ideEmpregador>
    <ideProc>
      <nrProcTrab>0001234-56.2024.5.01.0001</nrProcTrab>
      <perApurPgto>2024-12</perApurPgto>
    </ideProc>
    <ideTrab>
      <cpfTrab>12345678901</cpfTrab>
      <calcTrib>
        <perRef>2024-01</perRef>
        <vrBcCpMensal>5000.00</vrBcCpMensal>
        <infoCRContrib>
          <tpCR>1138</tpCR>
          <vrCR>1000.00</vrCR>
        </infoCRContrib>
      </calcTrib>
    </ideTrab>
  </evtContProc>
</eSocial>
```

---

*Documentação do contexto de aplicação do S-2501*
*Sistema de Gestão de Processos Trabalhistas Previdenciários*
*Janeiro/2026*
