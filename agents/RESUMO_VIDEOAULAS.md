# 📹 Resumo das Videoaulas - Processos Trabalhistas eSocial

> **Fonte:** https://www.gov.br/esocial/pt-br/empresas/videoaulas-processos-trabalhistas  
> **Responsável:** gov-doc-hunter  
> **Status:** 🟡 EM DOCUMENTAÇÃO

---

## 📚 Estrutura das Videoaulas

As videoaulas estão organizadas em **3 módulos principais**:

---

## 🔷 MÓDULO 1: CONCEITOS GERAIS

### Aula 1.1 - Introdução - Conceitos
- O que são os eventos de processos trabalhistas
- Diferença entre S-2500, S-2501, S-3500, S-5501
- Quando utilizar cada evento

### Aula 1.2 - Introdução - Objetivos e Obrigatoriedade
- Quem é obrigado a enviar
- Prazos de envio
- Multas por não cumprimento

### Aula 1.3 - Visão Geral dos Eventos, Prazos e Fluxos
- Fluxo completo: S-2500 → S-2501 → S-5501
- Cronograma de envio
- Dependências entre eventos

### Aula 1.4 - Substituições das Obrigações Anteriores
- O que o eSocial substitui
- GFIP trabalhista
- SEFIP processo judicial

### Aula 1.5 - Cadastramento de Procurações
- Como cadastrar procuração eletrônica
- Tipos de procuração
- Validade e renovação

---

## 🔷 MÓDULO 2: DETALHAMENTO DOS EVENTOS

### S-2500 - PROCESSO TRABALHISTA

#### Aula 2.1 - Conteúdo Geral dos Eventos
- Estrutura do XML S-2500
- Campos obrigatórios e opcionais
- Regras gerais de preenchimento

#### Aula 2.2 - tpContr 1: Vínculo Formalizado sem Alteração
**Cenário:** Trabalhador com vínculo já registrado no eSocial, sem alterar datas.
- Apenas reconhecimento de verbas
- Não altera S-2200/S-2190/S-2206

#### Aula 2.3 - tpContr 2: Alteração na Data de Admissão
**Cenário:** Processo reconhece data de admissão anterior à registrada.
- Envia retificação do S-2200
- Recalcula todos os períodos

#### Aula 2.4 - tpContr 3: Inclusão/Alteração Data de Desligamento
**Cenário:** Processo altera data de desligamento ou inclui quando não havia.
- Envia retificação do S-2299/S-2200
- Ajusta verbas rescisórias

#### Aula 2.5 - tpContr 4: Alteração Admissão e Desligamento
**Cenário:** Processo altera ambas as datas.
- Combinação dos cenários 2 e 3
- Maior complexidade de cálculo

#### Aulas 2.6.1 e 2.6.2 - tpContr 5: Reconhecimento de Vínculo
**Cenário:** Trabalhador sem registro, processo reconhece vínculo.
- Gera S-2190 retroativo
- Calcula todas as contribuições do período
- **CENÁRIO MAIS COMPLEXO**

#### Aula 2.7 - tpContr 6: TSVE sem Reconhecimento
**Cenário:** Trabalhador Sem Vínculo de Emprego (autônomo, etc.).
- Não gera vínculo
- Apenas tributos sobre verbas pagas

#### Aula 2.8 - tpContr 7: Vínculo Anterior ao eSocial
**Cenário:** Vínculo existiu antes do início do eSocial (antes de 2018/2019).
- Informações cadastrais simplificadas
- Usa CNIS como referência

#### Aula 2.9 - tpContr 8: Responsabilidade Indireta
**Cenário:** Empregador não é o réu original, mas foi responsabilizado.
- Sucessão trabalhista
- Grupo econômico

#### Aulas 2.10.1 e 2.10.2 - tpContr 9: Unificação Contratual
**Cenário:** Múltiplos contratos são unificados em um só.
- Unicidade contratual
- Recálculo de todos os períodos

### OUTRAS AULAS S-2500

#### Aula 2.11 - Informações Cadastrais e Contratuais
- Dados do trabalhador (CPF, nome, endereço)
- Dados do contrato (cargo, função, salário)
- Informações complementares

#### Aulas 2.12.1 e 2.12.2 - Mudança de Categoria ou Natureza
- Quando o processo muda a natureza do vínculo
- Conversão de temporário para efetivo
- Mudança de categoria

#### Aula 2.13 - Reintegração
- Trabalhador demitido e reintegrado por decisão judicial
- Como informar o período de afastamento
- Cálculo de verbas retroativas

#### Aula 2.14 - Rescisão Indireta
- Quando o empregado pede demissão por culpa do empregador
- Verbas devidas
- Como informar no S-2500

#### Aula 2.15 - Valores Totais Consolidados
- Como informar o total do processo
- Campos vrBcFgtsProc, vrBcFgtsSefip
- Consolidação de períodos

#### Aula 2.16 - Valores Detalhados por Mês
- Detalhamento por perRef (período de referência)
- Bases de cálculo por competência
- Contribuições específicas

---

### S-2501 - INFORMAÇÕES DE TRIBUTOS

#### Aulas 2.17.1 e 2.17.2 - Evento S-2501
- Informações de tributos decorrentes
- Cálculo de INSS
- Cálculo de IRRF
- Contribuições patronais
- **FOCO DO NOSSO SISTEMA**

---

### S-3500 e S-5501

#### Aula 2.18 - Exclusão e Retorno
- S-3500: Como excluir eventos enviados por engano
- S-5501: Como interpretar o retorno do governo
- Tratamento de erros

---

## 🔷 MÓDULO 3: DEMONSTRAÇÃO PRÁTICA

#### Aula 3.1 - Módulo Web - Conceitos e Acesso
- Como acessar o módulo web
- Navegação na interface
- Certificado digital

#### Aula 3.2 - Exemplo S-2500 com Reconhecimento de Vínculo
- Passo a passo completo
- Preenchimento de todos os campos
- Envio e validação

#### Aula 3.3 - Exemplo S-2500 com Alteração de Desligamento
- Cenário prático
- Ajustes necessários

#### Aula 3.4 - Exemplo S-2500 com Unificação de Vínculos
- Cenário complexo
- Múltiplos contratos

---

## 📊 Matriz de Cenários (tpContr)

| tpContr | Descrição | Complexidade | Frequência |
|---------|-----------|--------------|------------|
| 1 | Sem alteração datas | ⭐ | Alta |
| 2 | Alteração admissão | ⭐⭐ | Média |
| 3 | Alteração desligamento | ⭐⭐ | Média |
| 4 | Alteração ambas | ⭐⭐⭐ | Baixa |
| 5 | Reconhecimento vínculo | ⭐⭐⭐⭐⭐ | Alta |
| 6 | TSVE | ⭐⭐ | Média |
| 7 | Anterior ao eSocial | ⭐⭐⭐ | Média |
| 8 | Responsabilidade indireta | ⭐⭐⭐ | Baixa |
| 9 | Unificação | ⭐⭐⭐⭐ | Baixa |

---

## 🎯 Pontos Críticos Identificados

### Para o Sistema S-2501:
1. **Parcelamento Art. 916 CPC**: 30% + 6 parcelas
2. **Parcelamento Judicial**: N parcelas iguais
3. **Cálculo INSS**: Tabela progressiva por período
4. **Cálculo IRRF**: Tabela por perRef
5. **Códigos de Receita**: CR específicos por tipo
6. **perApurPgto**: Período de apuração do pagamento

### Campos Obrigatórios S-2501:
- `nrProcTrab`: Número do processo (CNJ)
- `perApurPgto`: Período de apuração
- `cpfTrab`: CPF do trabalhador
- `calcTrib`: Cálculos por período
- `infoCRContrib`: Contribuições previdenciárias
- `infoCRIRRF`: Informações de IRRF

---

## 📝 Recomendações

1. **Assistir todas as aulas** antes de implementar
2. **Focar em tpContr 1 e 5** (mais comuns)
3. **Criar testes para cada cenário**
4. **Validar com ambiente de Produção Restrita**

---

*Documento em atualização contínua*  
*Última atualização: 20/01/2026*
