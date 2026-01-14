# 📥 Arquivos de Retorno do eSocial

## 📋 Visão Geral

Quando um XML é enviado para o eSocial, o webservice **sempre retorna um arquivo XML** com o resultado do processamento. Este arquivo contém informações essenciais sobre o sucesso ou falha do envio.

---

## 🔄 Implementação Automática

### ✅ Salvamento Automático

A partir de agora, **todos os arquivos de retorno são salvos automaticamente** no diretório `Repositorio_XML/` com o seguinte padrão de nomenclatura:

```
S2501_[CPF]_[PROCESSO]_RETORNO_[PROTOCOLO]_[TIMESTAMP].xml
```

**Exemplo:**
```
S2501_80804799253_0000389-04.2025.5.08.0117_RETORNO_1.2.202601051230000001234_20260105_123456.xml
```

### 📁 Estrutura de Arquivos

Para cada XML enviado, você terá:

```
Repositorio_XML/
├── S2501_80804799253_0000389-04.2025.5.08.0117_20260105_093601_NOVO.xml
├── S2501_80804799253_0000389-04.2025.5.08.0117_20260105_093601_ASSINADO.xml
└── S2501_80804799253_0000389-04.2025.5.08.0117_RETORNO_1.2.202601051230_20260105_122055.xml  ← Novo!
```

---

## 📊 Estrutura do XML de Retorno

### ✅ Retorno de Sucesso (Código 201)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <EnviarLoteEventosResponse xmlns="http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/retorno/v1_1_0">
      <eSocial xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/retornoEnvio/v1_1_1">
        <retornoEnvioLoteEventos>
          <ideEmpregador>
            <tpInsc>1</tpInsc>
            <nrInsc>95591723</nrInsc>
          </ideEmpregador>
          <ideTransmissor>
            <tpInsc>1</tpInsc>
            <nrInsc>95591723</nrInsc>
          </ideTransmissor>
          <status>
            <cdResposta>201</cdResposta>
            <descResposta>Lote recebido com sucesso</descResposta>
          </status>
          <dadosRecepcaoLote>
            <dhRecepcao>2026-01-05T12:30:45</dhRecepcao>
            <nrProtocolo>1.2.202601051230000001234</nrProtocolo>
          </dadosRecepcaoLote>
        </retornoEnvioLoteEventos>
      </eSocial>
    </EnviarLoteEventosResponse>
  </soap:Body>
</soap:Envelope>
```

**Campos Principais:**
- `cdResposta`: **201** = Sucesso
- `descResposta`: Mensagem de confirmação
- `dhRecepcao`: Data/hora de recebimento
- `nrProtocolo`: Número do protocolo para consulta posterior

---

### ❌ Retorno com Erros (Código 4xx)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <EnviarLoteEventosResponse>
      <eSocial>
        <retornoEnvioLoteEventos>
          <status>
            <cdResposta>401</cdResposta>
            <descResposta>Lote incorreto - Erro no preenchimento</descResposta>
            <ocorrencias>
              <ocorrencia>
                <tipo>1</tipo>
                <localizacao>eSocial/evtInfoContribProc/ideProc</localizacao>
                <codigo>609</codigo>
                <descricao>Código inválido</descricao>
              </ocorrencia>
              <ocorrencia>
                <tipo>1</tipo>
                <localizacao>eSocial/evtInfoContribProc/calcTrib/infoCRContrib</localizacao>
                <codigo>610</codigo>
                <descricao>Campo obrigatório não preenchido</descricao>
              </ocorrencia>
            </ocorrencias>
          </status>
        </retornoEnvioLoteEventos>
      </eSocial>
    </EnviarLoteEventosResponse>
  </soap:Body>
</soap:Envelope>
```

**Campos de Erro:**
- `tipo`: Tipo da ocorrência (1=Erro, 2=Aviso)
- `localizacao`: Caminho XPath do erro no XML
- `codigo`: Código do erro (ex: 609)
- `descricao`: Descrição do erro

---

## 🔍 Códigos de Resposta Comuns

| Código | Descrição | Significado |
|--------|-----------|-------------|
| **201** | Lote recebido com sucesso | ✅ Aceito - aguardar processamento |
| **202** | Lote recebido com ressalvas | ⚠️ Aceito com avisos |
| **401** | Lote incorreto - Erro no preenchimento | ❌ Rejeitado - corrigir XML |
| **402** | Certificado inválido | ❌ Problema no certificado |
| **403** | Empregador não autorizado | ❌ CNPJ não habilitado |
| **404** | Evento já recebido anteriormente | ⚠️ Duplicidade |
| **405** | Versão do leiaute incorreta | ❌ Schema XSD errado |

---

## 🛠️ Como Usar

### 1. **Via API - Endpoint de Visualização**

```bash
GET /api/esocial/retorno/{record_id}
```

**Resposta:**
```json
{
  "success": true,
  "arquivo": "S2501_..._RETORNO_1.2.202601051230_20260105_122055.xml",
  "conteudo": "<?xml version='1.0' ...",
  "informacoes": {
    "codigo_resposta": "201",
    "descricao": "Lote recebido com sucesso",
    "protocolo": "1.2.202601051230000001234",
    "dh_recepcao": "2026-01-05T12:30:45",
    "ocorrencias": []
  }
}
```

### 2. **Via Interface (Frontend)**

No componente `ReposWebService.js`, adicionar botão para visualizar retorno:

```javascript
// Após envio bem-sucedido
if (response.data.retorno_salvo) {
  console.log('Arquivo de retorno:', response.data.retorno_path);
  
  // Botão para visualizar retorno
  <button onClick={() => visualizarRetorno(recordId)}>
    📥 Ver Retorno eSocial
  </button>
}
```

### 3. **Acesso Direto ao Arquivo**

Os arquivos estão salvos em:
```
python-backend/Repositorio_XML/
```

Você pode abri-los diretamente em qualquer editor de texto ou navegador XML.

---

## 📈 Fluxo Completo

```
1. Gerar XML → S2501_CPF_PROCESSO_DATA.xml
           ↓
2. Assinar XML → S2501_CPF_PROCESSO_DATA_ASSINADO.xml
           ↓
3. Enviar ao eSocial
           ↓
4. Receber Retorno → S2501_CPF_PROCESSO_RETORNO_PROTOCOLO_DATA.xml ✨ NOVO
           ↓
5. Analisar Retorno:
   - ✅ Código 201 = Sucesso → Aguardar processamento
   - ❌ Código 4xx = Erro → Corrigir e reenviar
```

---

## 🔎 Análise de Erros

### Exemplo: Erro 609 - Código Inválido

**Retorno:**
```xml
<ocorrencia>
  <tipo>1</tipo>
  <localizacao>eSocial/evtInfoContribProc/calcTrib/infoCRContrib</localizacao>
  <codigo>609</codigo>
  <descricao>Código inválido</descricao>
</ocorrencia>
```

**Interpretação:**
- **Localização**: Campo `infoCRContrib` dentro de `calcTrib`
- **Problema**: Código de receita (tpCR) inválido
- **Solução**: Verificar se códigos estão com 4 dígitos (Tabela 25)

---

## 🎯 Próximas Melhorias

- [ ] Dashboard de análise de retornos
- [ ] Alertas automáticos para erros
- [ ] Histórico de envios e retornos
- [ ] Parser inteligente de erros com sugestões de correção
- [ ] Exportação de relatório de envios

---

## 📚 Referências

- **Manual do eSocial**: Layout do evento S-2501
- **Tabela 25**: Tipos de Valores devidos às Contribuições Sociais
- **Códigos de Retorno**: Documentação oficial do webservice

---

**Implementado em:** 05/01/2026  
**Arquivos Modificados:**
- [esocial_client.py](python-backend/esocial/esocial_client.py) - Salvamento automático
- [main.py](python-backend/main.py) - Novo endpoint `/api/esocial/retorno/{record_id}`
