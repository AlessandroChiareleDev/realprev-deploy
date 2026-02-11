# Análise: Ambiente Produção Restrita (Homologação) - eSocial

**Data**: 02/02/2026  
**Contexto**: Investigação do erro 401 "Processo trabalhista não localizado" em testes

---

## 📋 O Que É o Ambiente de Produção Restrita?

Segundo a documentação oficial do eSocial:

> **"O ambiente de Produção Restrita é uma infraestrutura criada no âmbito do projeto eSocial para viabilizar a realização de testes pelas empresas, sem qualquer efeito jurídico."**

### Características:

- ✅ **Ambiente de Testes**: Sem efeitos jurídicos
- ✅ **Versão**: S-1.3 (mesma da produção)
- ✅ **URL**: `webservices.producaorestrita.esocial.gov.br`
- ⚠️ **Limite**: 1.000 vínculos por empregador
- ⚠️ **Propósito**: Testes funcionais (NÃO performance/carga)

### URLs dos Web Services:

```
Envio de Lotes:
https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc

Consulta de Lotes:
https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc
```

---

## 🔍 Descoberta Importante

**NÃO EXISTE DOCUMENTAÇÃO ESPECÍFICA** sobre:
- ❌ Dados fictícios aceitos em homologação
- ❌ CPFs/CNPJs de teste pré-cadastrados
- ❌ Processos judiciais fictícios permitidos
- ❌ Varas/municípios válidos apenas para teste

---

## 🎯 Conclusões

### 1. **Produção Restrita ≠ Sandbox Isolado**

A Produção Restrita **NÃO É** um ambiente sandbox com dados fictícios pré-populados. É uma **réplica da produção** para testes SEM efeitos jurídicos, mas com as **MESMAS VALIDAÇÕES**.

### 2. **Validações Aplicadas**

O ambiente valida:
- ✅ **Estrutura XML** (XSD)
- ✅ **Regras de negócio** (semânticas)
- ⚠️ **Provavelmente valida**: Números de processos judiciais contra base CNJ/PJe
- ⚠️ **Provavelmente valida**: Varas e municípios contra tabelas oficiais
- ⚠️ **Provavelmente valida**: CPFs/CNPJs contra base Receita Federal

### 3. **Por Que Erro 401?**

Possíveis causas do erro **"Processo trabalhista não localizado"**:

#### Hipótese 1: Validação contra CNJ/PJe
O eSocial pode estar consultando se o número do processo existe no sistema do CNJ (Conselho Nacional de Justiça) ou PJe (Processo Judicial Eletrônico).

- ❌ Processo fictício: `0000123-01.2025.5.01.0001` não existe
- ✅ Processo real: `0000755-10.2025.5.08.0128` existe, mas:
  - Base de homologação pode não ter acesso ao CNJ/PJe
  - Ou processo já registrado em produção (duplicação)

#### Hipótese 2: Município/Vara Não Cadastrados
O ambiente de teste pode ter cadastro **limitado** de varas:
- Nosso teste: `codMunic=1504208` (Canaã dos Carajás/PA)
- Pode não estar na base de homologação

#### Hipótese 3: CPF/CNPJ Fictícios Bloqueados
- CPF `111.111.111-11` é conhecido como "teste"
- eSocial pode bloquear CPFs/CNPJs obviamente fictícios

---

## ✅ Recomendações

### **OPÇÃO 1: Usar Dados REAIS no Ambiente de Teste** (Recomendado)

**Por que funciona:**
- Produção Restrita aceita dados reais
- Sem efeitos jurídicos (ambiente seguro)
- Validações idênticas à produção

**Como fazer:**
1. Usar CNPJ real da empresa
2. Usar CPF real de um funcionário (com autorização)
3. Usar número de processo FICTÍCIO no formato correto:
   - Formato: `NNNNNNN-DD.AAAA.J.TT.OOOO`
   - Exemplo: `0000001-99.2026.5.09.0001` (número baixo, ano atual, vara comum)
4. Vara comum de cidade grande (ex: São Paulo)

**Configuração:**
```javascript
// Dados para teste em Produção Restrita
{
  "tpInsc": "1",
  "nrInsc": "33890542",  // CNPJ REAL da empresa
  "cpfTrab": "09332337870",  // CPF REAL (certificado)
  "nrProcTrab": "00000019920265090001",  // Processo fictício formato correto
  "ufVara": "SP",
  "codMunic": "3550308",  // São Paulo/SP
  "idVara": "0001"
}
```

### **OPÇÃO 2: Testar em Produção com Retificação**

**Cenário:** Se o processo JÁ EXISTE em produção

1. Enviar com `indRetif = 2` (retificação)
2. Incluir `nrRecibo` do evento original
3. Modificar algo (ex: adicionar período)

### **OPÇÃO 3: Aguardar Orientação Oficial**

Entrar em contato com suporte do eSocial:
- **Central**: 0800 730 0888
- **Fale Conosco**: https://www.gov.br/esocial/pt-br/canais_atendimento

**Perguntar:**
> "Quais dados são aceitos no ambiente de Produção Restrita para teste de eventos S-2500? É possível usar processos judiciais fictícios? Há CPFs/CNPJs de teste pré-cadastrados?"

---

## 🚀 Próximos Passos Imediatos

1. **Testar com dados reais** (CNPJ da empresa + processo fictício bem formatado)
2. **Vara de São Paulo** (maior probabilidade de estar cadastrada)
3. **Número de processo baixo** (ex: `0000001-99.2026.5.09.0001`)
4. **Ano atual** (2026) para evitar validações temporais

---

## 📚 Referências

- [Ambiente de Produção Restrita - eSocial](https://www.gov.br/esocial/pt-br/acesso-ao-sistema/ambiente-de-producao-restrita)
- [Manual de Orientação do Desenvolvedor](https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/manualorientacaodesenvolvedoresocialv1-15.pdf)
- [Documentação Técnica](https://www.gov.br/esocial/pt-br/documentacao-tecnica)

---

**Conclusão:** A Produção Restrita **não é um sandbox isolado**. Recomenda-se usar **dados reais** da empresa com **processos fictícios** bem formatados, em **varas comuns** de cidades grandes.
