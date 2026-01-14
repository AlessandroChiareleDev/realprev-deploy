# Evento S-3500 - Exclusão de Eventos - Processo Trabalhista

## Descrição

O evento S-3500 é utilizado para **excluir eventos de processos trabalhistas** previamente enviados ao eSocial. Permite a exclusão dos eventos S-2500, S-2501 e S-2555.

## Quando Usar

- Exclusão de evento S-2500 (Processo Trabalhista)
- Exclusão de evento S-2501 (Informações de Tributos Decorrentes de Processo Trabalhista)
- Exclusão de evento S-2555 (Processo Trabalhista - Tributos Devidos pela Justiça do Trabalho)

## Implementação

### 1. Geração de XML

A função `generate_s3500_xml()` foi implementada no arquivo `esocial/xml_generator.py`:

```python
from esocial.xml_generator import generate_s3500_xml

# Exemplo: Exclusão de evento S-2501
xml_string, dados = generate_s3500_xml(
    tp_evento="S-2501",
    nr_rec_evt="1.1.1234567890123456789",
    nr_proc_trab="00001234520195020001",
    per_apur_pgto="2023-08",
    ide_seq_proc="1",
    db=db
)
```

### 2. Parâmetros da Função

#### Obrigatórios
- **tp_evento**: Tipo de evento a ser excluído (S-2500, S-2501 ou S-2555)
- **nr_rec_evt**: Número do recibo do evento que será excluído (23 caracteres)
- **nr_proc_trab**: Número do processo trabalhista (15 ou 20 caracteres)

#### Condicionais
- **cpf_trab**: CPF do trabalhador (11 dígitos)
  - **Obrigatório** se tp_evento = S-2500
  - Não informar para S-2501 ou S-2555

- **per_apur_pgto**: Período de apuração no formato YYYY-MM
  - **Obrigatório** se tp_evento = S-2501 ou S-2555
  - Não informar para S-2500

- **ide_seq_proc**: Identificador sequencial (1-999)
  - **Opcional** e exclusivo para tp_evento = S-2501
  - Deve ser o mesmo informado no evento S-2501 original

#### Opcional
- **db**: Sessão do banco de dados (busca dados do empregador automaticamente)

### 3. Endpoint da API

**POST** `/api/esocial/s3500/generate`

#### Request (Form Data)
```json
{
  "tp_evento": "S-2501",
  "nr_rec_evt": "1.1.1234567890123456789",
  "nr_proc_trab": "00001234520195020001",
  "per_apur_pgto": "2023-08",
  "ide_seq_proc": "1"
}
```

#### Response
```json
{
  "success": true,
  "message": "XML S-3500 gerado com sucesso para exclusão do evento S-2501",
  "record_id": 123,
  "evento_id": "ID9559172320260106153707",
  "xml_path": "s3500_exclusao_s2501_00001234520195020001_20260106_153707.xml",
  "validacao": {
    "valido": true,
    "erros": []
  },
  "dados": {
    "tp_evento": "S-2501",
    "nr_rec_evt": "1.1.1234567890123456789",
    "nr_proc_trab": "00001234520195020001",
    "cpf_trab": null,
    "per_apur_pgto": "2023-08",
    "ide_seq_proc": "1"
  }
}
```

## Estrutura do XML

### Exemplo: Exclusão de S-2501

```xml
<?xml version='1.0' encoding='UTF-8'?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtExcProcTrab/v_S_01_02_00">
  <evtExcProcTrab Id="ID9559172320260106153707">
    <ideEvento>
      <tpAmb>2</tpAmb>
      <procEmi>1</procEmi>
      <verProc>1.0</verProc>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>1</tpInsc>
      <nrInsc>95591723</nrInsc>
    </ideEmpregador>
    <infoExclusao>
      <tpEvento>S-2501</tpEvento>
      <nrRecEvt>1.1.1234567890123456789</nrRecEvt>
      <ideProcTrab>
        <nrProcTrab>00001234520195020001</nrProcTrab>
        <perApurPgto>2023-08</perApurPgto>
        <ideSeqProc>1</ideSeqProc>
      </ideProcTrab>
    </infoExclusao>
  </evtExcProcTrab>
</eSocial>
```

### Exemplo: Exclusão de S-2500

```xml
<?xml version='1.0' encoding='UTF-8'?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtExcProcTrab/v_S_01_02_00">
  <evtExcProcTrab Id="ID9559172320260106153707">
    <ideEvento>
      <tpAmb>2</tpAmb>
      <procEmi>1</procEmi>
      <verProc>1.0</verProc>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>1</tpInsc>
      <nrInsc>95591723</nrInsc>
    </ideEmpregador>
    <infoExclusao>
      <tpEvento>S-2500</tpEvento>
      <nrRecEvt>1.1.9876543210987654321</nrRecEvt>
      <ideProcTrab>
        <nrProcTrab>00001234520195020002</nrProcTrab>
        <cpfTrab>12345678901</cpfTrab>
      </ideProcTrab>
    </infoExclusao>
  </evtExcProcTrab>
</eSocial>
```

## Validações

A função implementa as seguintes validações:

1. **Tipo de Evento**: Deve ser S-2500, S-2501 ou S-2555
2. **CPF obrigatório**: Para S-2500, o CPF do trabalhador é obrigatório
3. **Período obrigatório**: Para S-2501 e S-2555, o período de apuração é obrigatório
4. **ideSeqProc**: Se informado para S-2501, deve estar entre 1 e 999

## Regras de Negócio (eSocial)

Conforme layout oficial:

- **REGRA_ENVIO_PROC_FECHAMENTO**: Validação de envio em processo fechado
- **REGRA_EXC_RET_2501**: Regras específicas para exclusão/retificação S-2501
- **REGRA_EXISTE_INFO_EMPREGADOR**: Empregador deve existir
- **REGRA_VALIDA_EMPREGADOR**: Dados do empregador devem ser válidos
- **REGRA_VALIDA_ID_EVENTO**: ID do evento deve ser válido

### Validação do Recibo

- O número do recibo (nrRecEvt) deve ser relativo ao mesmo tipo de evento indicado em tpEvento
- O número do processo (nrProcTrab) deve ser o mesmo do evento original
- Para S-2500: o CPF deve ser o mesmo do evento original
- Para S-2501/S-2555: o período deve ser o mesmo do evento original

## Testes

Execute os testes com:

```bash
python test_s3500_exclusao.py
```

Os testes cobrem:
- ✅ Geração de XML para exclusão de S-2501
- ✅ Geração de XML para exclusão de S-2500
- ✅ Geração de XML para exclusão de S-2555
- ✅ Validações de campos obrigatórios
- ✅ Validações de tipo de evento
- ✅ Validações de formato

## Arquivos Relacionados

- `esocial/xml_generator.py`: Função `generate_s3500_xml()`
- `main.py`: Endpoint `/api/esocial/s3500/generate`
- `test_s3500_exclusao.py`: Testes unitários
- `layout_s3500_excl.txt`: Layout oficial do eSocial

## Status

✅ **Implementado e testado**
- [x] Função de geração de XML
- [x] Validações de campos obrigatórios
- [x] Endpoint da API
- [x] Testes unitários
- [x] Documentação

## Próximos Passos

- [ ] Adicionar interface no frontend para exclusão de eventos
- [ ] Implementar integração com webservice do eSocial para envio
- [ ] Adicionar validação XSD conforme schema oficial
- [ ] Implementar assinatura digital do XML
