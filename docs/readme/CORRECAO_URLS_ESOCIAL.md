# Correção URLs eSocial - Erro 102

## Problema Identificado

O sistema estava gerando o erro **102 - "O Evento informado não foi reconhecido pelo sistema"** mesmo com:
- ✅ Schema correto: `v_S_01_03_00`
- ✅ CNPJ completo: 14 dígitos
- ✅ tpAmb correto no XML: `<tpAmb>2</tpAmb>` (homologação)

## Causa Raiz

As URLs do webservice eSocial estavam **INCORRETAS**:

### URLs Antigas (ERRADAS)
```python
'homologacao': {
    'envio': 'https://webservices.envio.esocial.gov.br/...',
    'consulta': 'https://webservices.consulta.esocial.gov.br/...'
}
```

**Problema**: Esses subdomínios `webservices.envio` e `webservices.consulta` **NÃO EXISTEM** na infraestrutura do eSocial. Quando o sistema tentava conectar, era redirecionado para o ambiente de **PRODUÇÃO**, causando a rejeição dos eventos de teste.

## Solução Implementada

### URLs Corretas por Ambiente

```python
URLS = {
    'producao': {
        'envio': 'https://webservices.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc',
        'consulta': 'https://webservices.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc'
    },
    'producao_restrita': {
        'envio': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc',
        'consulta': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc'
    },
    'homologacao': {
        'envio': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc',
        'consulta': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc'
    }
}
```

### Diferenças Entre Ambientes

| Ambiente | Subdomínio | Uso |
|----------|------------|-----|
| **Produção** | `webservices.esocial.gov.br` | Ambiente de produção oficial (dados reais) |
| **Produção Restrita** / **Homologação** | `webservices.producaorestrita.esocial.gov.br` | Ambiente de testes (dados fictícios) |

**IMPORTANTE**: No eSocial, "Produção Restrita" e "Homologação" usam a **MESMA URL**, mas diferenciam-se pelo valor de `tpAmb` no XML:
- `tpAmb=1`: Produção
- `tpAmb=2`: Produção Restrita (homologação)

## Arquivos Alterados

1. `python-backend/esocial/esocial_client.py`
   - Linha 22-34: Correção das URLs dos webservices

## Como Verificar

### 1. Verificar Configuração Atual
```powershell
cd python-backend
py config.py
```

Deve mostrar:
```
ESOCIAL_AMBIENTE: homologacao
ESOCIAL_TP_AMB: 2
```

### 2. Gerar Novo XML
- Acesse o frontend
- Selecione um CPF
- Gere o XML S-2501
- Verifique que contém `<tpAmb>2</tpAmb>`

### 3. Assinar e Enviar
- Assine o XML com o certificado digital
- Envie para o eSocial
- Aguarde o scheduler verificar o S-5501

### 4. Verificar Resposta
O arquivo `debug_esocial_response_*.xml` deve mostrar:
```xml
<recepcao>
    <tpAmb>2</tpAmb>  <!-- DEVE SER 2, não 1! -->
    <dhRecepcao>...</dhRecepcao>
</recepcao>
```

## Ações Necessárias

1. ✅ **FEITO**: Corrigir URLs em `esocial_client.py`
2. ✅ **FEITO**: Reiniciar backend
3. ⚠️ **PENDENTE**: Limpar registros antigos (IDs 31, 32, 33) com URLs erradas
4. ⚠️ **PENDENTE**: Gerar novos XMLs e testar envio

## Comandos para Limpeza

```powershell
cd python-backend
py deletar_registros.py
```

Confirme a exclusão dos registros com URLs incorretas.

## Próximos Passos

1. Deletar registros antigos (IDs 31, 32, 33)
2. Gerar novo XML S-2501 com as URLs corretas
3. Assinar e enviar
4. Aguardar scheduler processar S-5501
5. Verificar que não há mais erro 102

## Referências

- [Documentação Oficial eSocial](https://www.gov.br/esocial)
- Manual de Orientação eSocial - v_S_01_03_00
- Tabela 9: Tipos de Arquivo do eSocial
