# 📋 Pesquisa 4 - Envio XML ao WebService eSocial

**Data:** 25/01/2026  
**Status:** 🔬 PESQUISA COMPLETA  
**Objetivo:** Documentar como o sistema S-2501 já envia XMLs e como adaptar para S-2500

---

## 🎯 Resumo Executivo

O sistema **JÁ TEM** toda a infraestrutura para envio ao eSocial funcionando no S-2501. Precisamos apenas:
1. Validar que o XML S-2500 está conforme XSD
2. Reusar os mesmos componentes (esocial_client, xml_signer)
3. Criar endpoint de envio específico para S-2500

---

## 📁 Arquitetura Existente (S-2501)

### Arquivos Principais

```
python-backend/esocial/
├── esocial_client.py     → Cliente SOAP para webservice eSocial
├── xml_signer.py         → Assinador digital XMLDSig
├── xml_generator.py      → Gerador XML S-2501
├── xml_validator.py      → Validador contra XSD
├── certificate_manager.py → Gerenciador de certificados
└── __init__.py
```

---

## 🌐 URLs do WebService eSocial

### Já Configuradas em `esocial_client.py` (linhas 22-34):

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
        # Igual a produção restrita
    }
}
```

---

## 🔐 Fluxo de Assinatura Digital

### xml_signer.py - XMLSignatureManager

```python
# Assinatura com padrão XMLDSig (linhas 16-99)
def sign_xml(xml_path: str, cert_path: str, cert_password: str) -> str:
    """
    1. Carrega certificado .pfx
    2. Extrai private_key e certificate
    3. Parse do XML
    4. Encontra elemento do evento (evtProcTrab para S-2500)
    5. Adiciona atributo Id se não existir
    6. Assina com RSA-SHA256
    7. Salva arquivo _ASSINADO.xml
    """
```

### Padrões de Assinatura:
- **Algoritmo:** `rsa-sha256`
- **Digest:** `sha256`
- **C14N:** `http://www.w3.org/TR/2001/REC-xml-c14n-20010315`
- **Tipo:** `enveloped`

---

## 📤 Fluxo de Envio

### esocial_client.py - ESocialClient.enviar_lote()

```python
def enviar_lote(
    xml_assinado_path,      # Caminho do XML assinado
    cert_path,              # Certificado .pfx
    cert_password,          # Senha do certificado
    grupo='1',              # Grupo 1 = eventos não periódicos
    tp_insc_empregador='1', # 1=CNPJ, 2=CPF
    nr_insc_empregador='',  # Número da inscrição
    tp_insc_transmissor='1',# Tipo do transmissor (certificado)
    nr_insc_transmissor=''  # Nr do transmissor
):
    """
    1. Lê XML assinado
    2. Monta envelope de lote eSocial
    3. Monta envelope SOAP
    4. Envia via HTTPS com certificado
    5. Parseia resposta
    6. Retorna protocolo/erros
    """
```

### Estrutura do Lote (linhas 269-317):

```xml
<eSocial xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1">
    <envioLoteEventos grupo="1">
        <ideEmpregador>
            <tpInsc>1</tpInsc>
            <nrInsc>12345678000190</nrInsc>
        </ideEmpregador>
        <ideTransmissor>
            <tpInsc>1</tpInsc>
            <nrInsc>12345678000190</nrInsc>
        </ideTransmissor>
        <eventos>
            <evento Id="ID1...">
                <!-- XML do evento S-2500 assinado -->
            </evento>
        </eventos>
    </envioLoteEventos>
</eSocial>
```

### Envelope SOAP (linhas 179-197):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" 
                  xmlns:v1="http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:EnviarLoteEventos>
         <v1:loteEventos>{LOTE_XML}</v1:loteEventos>
      </v1:EnviarLoteEventos>
   </soapenv:Body>
</soapenv:Envelope>
```

---

## 📥 Resposta do WebService

### Códigos de Retorno (cdResposta):

| Código | Significado |
|--------|-------------|
| 201 | Lote recebido com sucesso |
| 202 | Lote em processamento |
| 301 | Erro na estrutura do lote |
| 401 | Certificado inválido |
| 402 | Certificado expirado |
| 403 | CNPJ não habilitado |

### Campos da Resposta:
- `cdResposta` - Código numérico
- `descResposta` - Descrição
- `protocoloEnvio` - Número do protocolo (se sucesso)
- `dhRecepcao` - Data/hora de recebimento
- `ocorrencias` - Lista de erros (se houver)

---

## 🔧 Como Usar para S-2500

### 1. XML Gerado no Frontend (Step8XMLGeneration.js)

O frontend já gera o XML S-2500 completo com:
- `evtProcTrab` com Id
- Todos os elementos conforme XSD
- Armazena em `formData.xmlGerado`

### 2. Salvar XML e Assinar

```python
# Endpoint a criar: POST /api/s2500/sign
from esocial.xml_signer import XMLSignatureManager

# Salvar XML bruto
xml_path = f"Repositorio_XML/S2500_{cpf}_{processo}.xml"
with open(xml_path, 'w') as f:
    f.write(xml_content)

# Assinar
signer = XMLSignatureManager()
signed_path = signer.sign_xml(
    xml_path=xml_path,
    cert_path=certificado.caminho_pfx,
    cert_password=senha_certificado
)
```

### 3. Enviar ao eSocial

```python
# Endpoint a criar: POST /api/s2500/send
from esocial.esocial_client import ESocialClient

client = ESocialClient(ambiente='homologacao')  # ou 'producao'

resultado = client.enviar_lote(
    xml_assinado_path=signed_path,
    cert_path=cert_path,
    cert_password=senha,
    grupo='1',  # Eventos não periódicos
    tp_insc_empregador='1',
    nr_insc_empregador=cnpj_empresa,
    tp_insc_transmissor='1',
    nr_insc_transmissor=cnpj_certificado
)

if resultado['sucesso']:
    protocolo = resultado['protocolo']
    # Salvar protocolo no MongoDB
else:
    erro = resultado['erro']
    ocorrencias = resultado['ocorrencias']
```

---

## 📝 Endpoints Existentes (S-2501)

### main.py - Referência de Implementação

```python
# Assinar XML - linha 3609
@app.post("/api/xml/assinar")
async def assinar_xml(...)

# Enviar ao eSocial - linha 4502  
@app.post("/api/enviar-esocial/{record_id}")
async def enviar_esocial(...)

# Consultar protocolo - linha 4692
@app.post("/api/consultar-esocial/{record_id}")
async def consultar_esocial(...)
```

---

## 🚀 O Que Falta para S-2500

### 1. ✅ Já Existe
- [x] Cliente SOAP (`esocial_client.py`)
- [x] Assinador (`xml_signer.py`)
- [x] Geração XML no frontend (`Step8XMLGeneration.js`)
- [x] Certificado Digital gerenciado (`CertificadoManager.js`)
- [x] MongoDB para drafts (`s2500_drafts`)

### 2. ⏳ Precisa Adaptar

| Item | Arquivo | O Que Fazer |
|------|---------|-------------|
| **Endpoint Assinar S-2500** | main.py | Criar `POST /api/s2500/sign/{draft_id}` |
| **Endpoint Enviar S-2500** | main.py | Criar `POST /api/s2500/send/{draft_id}` |
| **Validar XSD S-2500** | xml_validator.py | Adicionar schema `evtProcTrab.xsd` |
| **Armazenar Protocolo** | mongodb | Atualizar `s2500_drafts.protocolo` |
| **Status do Evento** | frontend | Mostrar PENDING/SIGNED/SENT/ERROR |

### 3. 📁 XSD S-2500

O arquivo XSD `evtProcTrab.xsd` precisa estar disponível para validação:

```
python-backend/esocial/schemas/
├── evtProcTrab_v_S_01_03_00.xsd    ← S-2500
├── evtInfoComplPer_v_S_01_03_00.xsd ← S-2501 (já existe)
└── tipos/
    └── tipos_v_S_01_03_00.xsd
```

---

## 🔍 Diferenças S-2500 vs S-2501

| Aspecto | S-2500 | S-2501 |
|---------|--------|--------|
| **Evento** | evtProcTrab | evtInfoComplPer |
| **Grupo** | 1 (não periódico) | 1 (não periódico) |
| **Namespace** | `.../evtProcTrab/v_S_01_03_00` | `.../evtInfoComplPer/v_S_01_03_00` |
| **Geração XML** | Frontend (JS) | Backend (Python) |
| **Armazenamento** | MongoDB s2500_drafts | SQLite ReposWebService |

---

## 📊 Exemplo de XML S-2500 Gerado

```xml
<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtProcTrab/v_S_01_03_00">
  <evtProcTrab Id="ID112345678000190202501251230001234">
    <ideEvento>
      <indRetif>1</indRetif>
      <tpAmb>2</tpAmb>
      <procEmi>1</procEmi>
      <verProc>1.0.0</verProc>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>1</tpInsc>
      <nrInsc>12345678000190</nrInsc>
    </ideEmpregador>
    <infoProcesso>
      <origem>1</origem>
      <nrProcTrab>0001234...</nrProcTrab>
      <dadosCompl>
        <infoProcJud>
          <dtSent>2025-01-15</dtSent>
          <ufVara>SP</ufVara>
          <codMunic>3550308</codMunic>
          <idVara>1</idVara>
        </infoProcJud>
      </dadosCompl>
    </infoProcesso>
    <ideTrab>
      <cpfTrab>12345678901</cpfTrab>
      <nmTrab>NOME DO TRABALHADOR</nmTrab>
      <infoContr>
        <tpContr>1</tpContr>
        <indContr>S</indContr>
        <codCateg>101</codCateg>
        <ideEstab>
          ...
        </ideEstab>
      </infoContr>
    </ideTrab>
  </evtProcTrab>
</eSocial>
```

---

## ✅ Próximos Passos

1. **Validar XSD** - Baixar evtProcTrab.xsd oficial e testar
2. **Criar endpoints** - /api/s2500/sign e /api/s2500/send
3. **Testar homologação** - Enviar XML de teste
4. **UI de status** - Mostrar protocolo/erros no frontend

---

## 📚 Referências

- [Manual Orientação Desenvolvedor eSocial v1.15](https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/manualorientacaodesenvolvedoresocialv1-15.pdf)
- Código existente: `python-backend/esocial/esocial_client.py`
- Código existente: `python-backend/esocial/xml_signer.py`
- Frontend: `frontend/src/components/wizard/Step8XMLGeneration.js`

---

**Pesquisa concluída!** O sistema já tem tudo pronto, só precisa conectar os pontos. 🎯
