# Investigação Erro 102 - S-2501 não reconhecido

## Problema Atual

Após corrigir as URLs do eSocial, o evento S-2501 continua sendo rejeitado com:
- **Código de Resposta**: 402 - "Schema do evento inválido"
- **Ocorrência**: 102 - "O Evento informado não foi reconhecido pelo sistema"
- **Ambiente**: Produção Restrita (tpAmb=2) ✅ CORRETO
- **Schema**: v_S_01_03_00 ✅ CORRETO
- **URL**: `webservices.producaorestrita.esocial.gov.br` ✅ CORRETO

## Análise

### O que está correto
1. ✅ URLs corrigidas para ambiente de homologação
2. ✅ tpAmb=2 no XML
3. ✅ Schema v_S_01_03_00 (versão mais recente)
4. ✅ CNPJ completo (14 dígitos)
5. ✅ Namespace correto do eSocial

### Possíveis causas do erro 102

#### 1. **Evento S-2501 pode não estar disponível no ambiente de Produção Restrita**

O S-2501 (Informações de Tributos decorrentes de Processo Trabalhista) é um evento **NÃO PERIÓDICO** que depende de:
- Evento S-1000 (Informações do Empregador) - TABELA
- Evento S-1005 (Tabela de Estabelecimentos) - TABELA  
- Evento S-2500 (Processo Trabalhista) - DEVE SER ENVIADO ANTES

**IMPORTANTE**: O S-2501 **NÃO PODE** ser o primeiro evento enviado ao eSocial!

#### 2. **Sequência obrigatória de envio**

Para enviar S-2501, você PRECISA ter enviado antes:

```
1º S-1000 (Informações do Empregador)
   ↓
2º S-1005 (Tabela de Estabelecimentos e Obras)
   ↓
3º S-2500 (Processo Trabalhista)
   ↓
4º S-2501 (Informações de Tributos - ESTE É O PROBLEMA!)
```

#### 3. **Validação do eSocial**

O eSocial valida:
- Se o empregador existe (S-1000)
- Se o processo trabalhista foi cadastrado (S-2500)
- Se os tributos fazem referência a um processo válido

**Sem os eventos anteriores, o S-2501 é REJEITADO com código 102!**

## Soluções

### Opção 1: Enviar eventos de tabela primeiro (RECOMENDADO)

1. **S-1000** - Informações do Empregador
   - CNPJ: 95591723000119
   - Razão Social, endereço, contatos
   - Tipo de inscrição

2. **S-1005** - Estabelecimento
   - CNPJ do estabelecimento
   - Informações cadastrais

3. **S-2500** - Processo Trabalhista
   - Número do processo: 0010523-63.2023.5.03.0032
   - CPF do trabalhador: 01400756669
   - Dados do acordo

4. **S-2501** - Tributos (finalmente!)

### Opção 2: Testar com evento mais simples

Para validar que a infraestrutura está funcionando, testar com:
- **S-1000** (Informações do Empregador) - evento básico de tabela
- Não depende de nenhum outro evento anterior
- Mais fácil de validar

### Opção 3: Usar ambiente de produção (NÃO RECOMENDADO)

Se o S-2501 não estiver disponível em homologação:
- Mudar `ESOCIAL_AMBIENTE` para `'producao_restrita'`
- **ATENÇÃO**: Dados enviados em produção são OFICIAIS!

## Implementação Necessária

### 1. Criar gerador de S-1000

Precisamos criar função para gerar XML S-1000:

```python
def generate_s1000_xml(dados_empregador):
    """
    Gera XML S-1000 - Informações do Empregador
    """
    # Estrutura básica do S-1000
    # Muito mais simples que o S-2501
```

### 2. Criar gerador de S-2500

```python
def generate_s2500_xml(dados_processo):
    """
    Gera XML S-2500 - Processo Trabalhista
    """
    # Cadastrar processo antes dos tributos
```

### 3. Modificar fluxo de envio

```
┌─────────────┐
│  S-1000     │ ← Primeiro envio (tabela)
│ (Empregador)│
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  S-1005     │ ← Segundo (estabelecimento)
│(Estabelec.) │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  S-2500     │ ← Terceiro (processo)
│ (Processo)  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  S-2501     │ ← Quarto (tributos) ✅
│ (Tributos)  │
└─────────────┘
```

## Recomendação

**IMPLEMENTAR OPÇÃO 1** - Criar geradores para eventos de tabela:

1. Criar `generate_s1000_xml()` no xml_generator.py
2. Criar `generate_s2500_xml()` no xml_generator.py
3. Adicionar endpoints no backend para estes eventos
4. Enviar sequencialmente: S-1000 → S-1005 → S-2500 → S-2501

**Ou temporariamente OPÇÃO 2** - Testar apenas S-1000 para validar que:
- URLs estão corretas ✅
- Certificado funciona ✅
- Assinatura está ok ✅
- Ambiente está configurado ✅

## Próximos Passos

1. [ ] Confirmar com usuário qual abordagem seguir
2. [ ] Se opção 1: Implementar geradores S-1000, S-2500
3. [ ] Se opção 2: Implementar apenas S-1000 para teste
4. [ ] Testar envio sequencial
5. [ ] Validar retorno S-5501

## Referências

- Manual de Orientação eSocial v_S_01_03_00
- Tabela 9: Tipos de Arquivo do eSocial
- Leiautes S-1000, S-1005, S-2500, S-2501
