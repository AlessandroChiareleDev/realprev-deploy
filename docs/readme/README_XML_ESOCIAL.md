# 📄 Geração de XML eSocial - S-2501

## Visão Geral

Este módulo implementa a geração de arquivos XML para o evento **S-2501 (Informações de Tributos Decorrentes de Processo Trabalhista)** do eSocial, com salvamento automático no repositório e registro no banco de dados.

## 🎯 Fase Atual: FASE 2 - CONCLUÍDA ✅ + MELHORIAS ESTRUTURAIS ✨

### ✅ FASE 1 - MVP Completo

- ✅ Geração de XML S-2501 a partir dos dados do banco
- ✅ Validação básica da estrutura do XML
- ✅ Salvamento automático em arquivo (pasta `Repositorio_XML`)
- ✅ Registro na tabela `repos_web_service` com colunas `xml_path` e `evento_id`
- ✅ Download do arquivo XML
- ✅ Visualização (preview) do XML gerado
- ✅ Interface frontend com seleção de trabalhadores e processos
- ✅ Filtro de busca por CPF do trabalhador
- ✅ Endpoints `/api/workers` e `/api/processes` para listagem
- ✅ Autenticação JWT em todos os endpoints XML

### ✅ FASE 2 - Assinatura e Envio CONCLUÍDA

**Backend:**
- ✅ Modelo de dados `Certificado` no banco de dados
- ✅ `CertificateManager` - validação e armazenamento de certificados A1 (.pfx)
- ✅ `XMLSignatureManager` - assinatura digital com XMLDSig (RSA-SHA256)
- ✅ `ESocialClient` - cliente SOAP para webservice eSocial
- ✅ Endpoints de certificado: upload, consulta, exclusão
- ✅ Endpoints de assinatura: assinar XML, verificar assinatura
- ✅ Endpoints eSocial: enviar lote, consultar protocolo
- ✅ Suporte para e-CPF e e-CNPJ
- ✅ Atualização de status (P/A/S/R) e protocolo no banco

**Frontend:**
- ✅ Componente `CertificadoManager` - upload e gerenciamento de certificados
- ✅ Integração na aba "Repositório WebService"
- ✅ Modal de assinatura com senha do certificado
- ✅ Modal de envio com seleção de ambiente (homologação/produção)
- ✅ Botões condicionais: ✍️ (assinar) e 📤 (enviar)
- ✅ Visualização de status e protocolo
- ✅ Autenticação JWT em todas as requisições

**Bibliotecas Adicionadas:**
- ✅ `zeep` - Cliente SOAP
- ✅ `signxml` - Assinatura XMLDSig
- ✅ `cryptography` - Manipulação de certificados PKCS#12

### ✨ MELHORIAS ESTRUTURAIS - CONCLUÍDAS (05/01/2026)

**5 Melhorias Implementadas na Geração do XML S-2501:**

1. ✅ **nrInsc do Empregador**: Usa apenas os primeiros 8 dígitos do CNPJ (raiz)
2. ✅ **Elemento nrProc**: Mudado para `<nrProcTrab>` + adicionados `<perApurPgto>` e `<obs>`
3. ✅ **Estrutura calcTrib**: Atributos `perRef`, `vrBcCp13`, `vrBcCpMensal` com filhos `infoCRContrib`
4. ✅ **CPF do Trabalhador**: Movido para atributo do elemento `ideTrab`
5. ✅ **infoCRIRRF Completa**: Estrutura com `infoIR`, `infoRRA`, `despProcJud` e `ideAdv`

📄 **Documentação Completa:** Ver [MELHORIAS_S2501.md](MELHORIAS_S2501.md)

**Script de Teste:** `python-backend/test_s2501_melhorias.py`

### 🔄 FASE 3 - Próximas Implementações

- 📊 S-5501 - Consulta de eventos enviados
- ❌ S-3500 - Exclusão de eventos
- 🧪 Testes em ambiente de homologação
- 📝 Validação completa com schemas XSD

---

## 📁 Estrutura de Arquivos

```
python-backend/
├── esocial/
│   ├── __init__.py                  # Inicialização do módulo
│   ├── xml_generator.py             # Gerador de XML S-2501
│   ├── xml_validator.py             # Validador de XML
│   ├── certificate_manager.py       # ✨ Gerenciamento de certificados A1
│   ├── xml_signature_manager.py     # ✨ Assinatura digital XMLDSig
│   ├── esocial_client.py            # ✨ Cliente SOAP para eSocial
│   └── schemas/                     # Schemas XSD (para validação futura)
├── certificados/                    # ✨ Pasta onde certificados .pfx são salvos
├── Repositorio_XML/                 # Pasta onde os XMLs são salvos
│   ├── S2501_*.xml                  # Arquivos XML gerados
│   └── S2501_*_ASSINADO.xml         # ✨ Arquivos XML assinados
├── create_certificados_table.py     # ✨ Script para criar tabela certificados
├── create_test_data_esocial.py      # Script para criar dados de teste
├── add_xml_columns.py               # Script para adicionar colunas xml_path e evento_id
└── test_xml_generation.py           # Script de teste do endpoint

frontend/src/components/
├── ReposWebService.js               # Interface com geração, assinatura e envio
└── CertificadoManager.js            # ✨ Gerenciamento de certificados digitais
```

---

## 🔧 Configuração Inicial

### 1. Dependências

As seguintes bibliotecas foram adicionadas ao `requirements.txt`:

```txt
lxml          # Manipulação e geração de XML
signxml       # ✅ Assinatura digital XMLDSig
pytz          # Gerenciamento de fusos horários
cryptography  # ✅ Manipulação de certificados PKCS#12
zeep          # ✅ Cliente SOAP para webservice eSocial
requests      # ✅ HTTP client (usado pelo zeep)
```

**Instalar dependências:**
```bash
cd python-backend
pip install -r requirements.txt
```

### 2. Banco de Dados

**Tabela `repos_web_service`** - atualizada com campos XML:

```sql
ALTER TABLE repos_web_service ADD COLUMN xml_path TEXT;
ALTER TABLE repos_web_service ADD COLUMN evento_id TEXT;
```

**✨ Tabela `certificados`** - nova tabela para certificados digitais:

```sql
CREATE TABLE certificados (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cnpj VARCHAR(14),
    nome_titular VARCHAR(255),
    arquivo_path VARCHAR(500),
    senha_hash VARCHAR(255),
    validade DATETIME,
    emissor VARCHAR(255),
    numero_serie VARCHAR(100) UNIQUE,
    ativo BOOLEAN DEFAULT 1,
    data_upload DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Executar scripts de migração:**
```bash
cd python-backend
py add_xml_columns.py           # Adiciona colunas XML
py create_certificados_table.py  # Cria tabela de certificados
```

---

## 🚀 Como Usar

### 1. Iniciar o Servidor

```bash
cd python-backend
py -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

### 2. Criar Dados de Teste (Opcional)

Se você ainda não tem dados no banco, execute:

```bash
cd python-backend
py create_test_data_esocial.py
```

Isso criará:
- ✅ 1 Empregador (CNPJ: 95.591.723/0001-19)
- ✅ 1 Processo (1000348-86.2025.5.02.0052)
- ✅ 1 Trabalhador (CPF: 838.334.479-15)
- ✅ 2 Períodos de cálculo (01/2025 e 02/2025)
- ✅ Códigos de receita INSS e IRRF

### 3. ✨ Upload de Certificado Digital

**Endpoint:** `POST /api/certificado/upload`

```bash
curl -X POST "http://localhost:8001/api/certificado/upload" \
  -H "Authorization: Bearer <seu_token>" \
  -F "file=@certificado.pfx" \
  -F "senha=sua_senha_aqui"
```

**Resposta:**
```json
{
  "message": "Certificado enviado com sucesso",
  "certificado": {
    "id": 1,
    "cnpj": "12345678000190",
    "nome_titular": "EMPRESA EXEMPLO LTDA",
    "validade": "2026-12-31T23:59:59",
    "emissor": "AC Certisign RFB G5",
    "numero_serie": "1234567890ABCDEF"
  }
}
```

### 4. Gerar XML S-2501

**Endpoint:** `POST /api/esocial/s2501/generate`

```bash
curl -X POST "http://localhost:8001/api/esocial/s2501/generate" \
  -H "Authorization: Bearer <seu_token>" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "cpf_trab=83833447915&processo=1000348-86.2025.5.02.0052"
```

### 5. ✨ Assinar XML

**Endpoint:** `POST /api/esocial/assinar/{record_id}`

```bash
curl -X POST "http://localhost:8001/api/esocial/assinar/1" \
  -H "Authorization: Bearer <seu_token>" \
  -F "senha_certificado=sua_senha"
```

**Resposta:**
```json
{
  "success": true,
  "message": "XML assinado com sucesso",
  "signed_file": "S2501_83833447915_1000348-86.2025.5.02.0052_20251223_103500_ASSINADO.xml"
}
```

### 6. ✨ Enviar ao eSocial

**Endpoint:** `POST /api/esocial/enviar/{record_id}`

```bash
curl -X POST "http://localhost:8001/api/esocial/enviar/1" \
  -H "Authorization: Bearer <seu_token>" \
  -F "senha_certificado=sua_senha" \
  -F "ambiente=homologacao"
```

**Ambientes disponíveis:**
- `homologacao` - Ambiente de testes
- `producao_restrita` - Produção restrita
- `producao` - Produção (ainda não implementado)

**Resposta (Sucesso):**
```json
{
  "success": true,
  "message": "Lote enviado com sucesso",
  "protocolo": "1.2.202512231035000001234",
  "data_recepcao": "2025-12-23T10:35:00"
}
```

### 7. ✨ Consultar Protocolo

**Endpoint:** `GET /api/esocial/consultar/{record_id}`

```bash
curl -X GET "http://localhost:8001/api/esocial/consultar/1?senha_certificado=sua_senha" \
  -H "Authorization: Bearer <seu_token>"
```

**Resposta:**
```json
[
  {
    "cpfTrab": "83833447915",
    "observacao": "Trabalhador Teste"
  }
]
```

### 7. Listar Processos (NOVO)

**Endpoint:** `GET /api/processes`

```bash
curl -H "Authorization: Bearer <seu_token>" "http://localhost:8001/api/processes"
```

**Resposta:**
```json
[
  {
    "nrProc": "1000348-86.2025.5.02.0052",
    "tpProc": "1"
  }
]
```

---

## 🖥️ Interface Frontend

### Geração de XML via Interface Web

1. Acesse a seção **Repositório WebService** no sistema
2. Clique no botão **📄 Gerar XML S-2501**
3. Use o campo de busca para filtrar trabalhadores por CPF ou nome
4. Selecione o trabalhador no dropdown
5. Selecione o processo no dropdown
6. Clique em **Gerar XML**
7. Use os botões **👁️ Ver XML** ou **⬇️ Baixar XML** para acessar o arquivo gerado

### Recursos da Interface

**Aba "Repositório WebService":**
- ✅ Listagem de todos os registros XML gerados
- ✅ Busca/filtro por CPF do trabalhador
- ✅ Modal de geração com seleção de trabalhador e processo
- ✅ Visualização (preview) do XML
- ✅ Download do XML
- ✅ ✨ Botão de assinatura (✍️) para XMLs não assinados
- ✅ ✨ Botão de envio (📤) para XMLs assinados
- ✅ ✨ Exibição de status (P/A/S/R) e protocolo
- ✅ Feedback visual de carregamento

**✨ Aba "Certificado Digital":**
- ✅ Upload de certificado A1 (.pfx)
- ✅ Validação automática (tipo, validade, integridade)
- ✅ Exibição de informações (titular, CNPJ, validade, emissor)
- ✅ Exclusão de certificado
- ✅ Suporte para e-CPF e e-CNPJ

**✨ Modais Interativos:**
- ✅ Modal de assinatura com campo de senha
- ✅ Modal de envio com seleção de ambiente
- ✅ Validação de formulários
- ✅ Mensagens de erro detalhadas

---

## 📊 Estrutura do XML Gerado

O XML segue o layout oficial do eSocial para o evento S-2501:

```xml
<?xml version='1.0' encoding='UTF-8'?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtInfoContribProc/v_S_01_02_00"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <evtInfoContribProc Id="ID838334479152025122310350">
    <ideEvento>
      <indRetif>1</indRetif>
      <nrRecibo></nrRecibo>
      <tpAmb>2</tpAmb>
      <procEmi>1</procEmi>
      <verProc>1.0</verProc>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>1</tpInsc>
      <nrInsc>95591723000119</nrInsc>
    </ideEmpregador>
    <ideProc>
      <nrProc>1000348-86.2025.5.02.0052</nrProc>
    </ideProc>
    <ideTrab>
      <cpfTrab>83833447915</cpfTrab>
      <observacao>Trabalhador de teste</observacao>
    </ideTrab>
    <infoCRIRRF>
      <!-- Códigos de receita IRRF -->
    </infoCRIRRF>
    <infoContribProc>
      <!-- Cálculo de tributos por período -->
    </infoContribProc>
  </evtInfoContribProc>
</eSocial>
```

---

## 🗂️ Integração com Banco de Dados

### Tabelas Utilizadas

O gerador de XML consulta as seguintes tabelas:

1. **ide_empregadors** - Dados do empregador (CNPJ, CNAE, etc.)
2. **ide_procs** - Dados do processo trabalhista
3. **ide_trabs** - Dados do trabalhador (CPF, observações)
4. **calc_tribs** - Períodos de cálculo (bases de cálculo, INSS)
5. **info_cr_contribs** - Códigos de receita de contribuição
6. **info_crirfs** - Códigos de receita IRRF

### Registro Criado

Ao gerar o XML, um registro é criado automaticamente em `repos_web_service`:

| Campo | Descrição | Exemplo |
|-------|-----------|---------|
| `cnpjEmpr` | CNPJ do empregador | 95.591.723/0001-19 |
| `cpfTrab` | CPF do trabalhador | 838.334.479-15 |
| `processo` | Número do processo | 1000348-86.2025.5.02.0052 |
| `tipo` | Tipo de operação | E (Envio) |
| `status` | Status atual | P (Pendente) |
| `dtenvio` | Data/hora de geração | 2025-12-23 10:35:00 |
| `xml_path` | Nome do arquivo XML | S2501_83833447915_... |
| `evento_id` | ID do evento eSocial | ID838334479152025122310350 |
| `ocorr` | Observação | XML gerado com sucesso |

---

## 🧪 Testes

### Script de Teste Automatizado

Execute o script de teste fornecido:

```bash
cd python-backend
py test_xml_generation.py
```

**Saída esperada:**
```
Testando geração de XML S-2501...
CPF: 83833447915
Processo: 1000348-86.2025.5.02.0052

Enviando requisição...

✅ XML gerado com sucesso!
============================================================
Record ID: 1
Filename: S2501_83833447915_1000348-86.2025.5.02.0052_20251223_103500.xml
Evento ID: ID838334479152025122310350
Mensagem: XML gerado com sucesso
```

### Validação Manual

1. Acesse o arquivo gerado em: `python-backend/Repositorio_XML/`
2. Abra o XML em um editor ou navegador
3. Verifique se todos os dados estão corretos
4. Valide contra o schema XSD do eSocial (opcional)

---

## 🔍 Solução de Problemas

### Erro: "table repos_web_service has no column named xml_path"

**Causa:** Colunas `xml_path` e `evento_id` não existem no banco.

**Solução:**
```bash
cd python-backend
py add_xml_columns.py
```

### ✨ Erro: "table certificados has no such table"

**Causa:** Tabela `certificados` não foi criada.

**Solução:**
```bash
cd python-backend
py create_certificados_table.py
```

### ✨ Erro: 500 Internal Server Error ao listar repositório

**Causa:** Incompatibilidade de tipos datetime/string no schema Pydantic.

**Solução:** Já corrigido com `@field_serializer` no schema `ReposWebService`.

### Erro: "Trabalhador com CPF X não encontrado"

**Causa:** Não há dados do trabalhador no banco.

**Solução:**
```bash
py create_test_data_esocial.py
```

### Erro: "Dados do empregador não encontrados"

**Causa:** Tabela `ide_empregadors` está vazia.

**Solução:** Execute o script de dados de teste ou insira manualmente via formulário.

### Erro: "Processo X não encontrado"

**Causa:** Processo não existe na tabela `ide_procs`.

**Solução:** Verifique o número do processo ou crie via formulário.

### Erro: "Not Found (404)" ao buscar trabalhadores

**Causa:** Endpoints `/api/workers` ou `/api/processes` não carregados.

**Solução:** Reinicie o servidor sem o DB Browser aberto:
```bash
# Feche o DB Browser for SQLite
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
cd python-backend
py -m uvicorn main:app --host 0.0.0.0 --port 8001
```

### Erro: "Not authenticated"

**Causa:** Token JWT expirado ou inválido.

**Solução:** Faça login novamente no sistema.

### XML gerado está incompleto

**Causa:** Faltam dados relacionados (períodos, códigos de receita).

**Solução:** Certifique-se de que o trabalhador possui:
- Pelo menos 1 período em `calc_tribs`
- Códigos de receita vinculados (opcional)

---

## 📚 Referências

- [Manual do eSocial](https://www.gov.br/esocial/pt-br)
- [Layout S-2501](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial)
- [Especificação XMLDSig](https://www.w3.org/TR/xmldsig-core/)

---

## 🛣️ Roadmap

### ✅ Fase 1 - MVP (Concluída - v1.1.0)
- [x] Estrutura de diretórios
- [x] Geração de XML S-2501
- [x] Validação básica
- [x] Salvamento em arquivo
- [x] Endpoints REST
- [x] Interface frontend com filtros
- [x] Autenticação JWT

### ✅ Fase 2 - Assinatura e Envio (Concluída - v2.0.0)
- [x] ✨ Gerenciamento de certificados A1 (e-CPF e e-CNPJ)
- [x] ✨ Assinatura digital XMLDSig (RSA-SHA256)
- [x] ✨ Cliente SOAP para webservice eSocial
- [x] ✨ Tratamento de retorno (protocolo e erros)
- [x] ✨ Atualização de status (P/A/S/R)
- [x] ✨ Interface completa (upload, assinar, enviar)
- [x] ✨ Modais interativos e feedback visual

### 🎯 Fase 3 - Eventos Adicionais (Próxima)
- [ ] S-5501 - Consulta de eventos enviados
- [ ] S-3500 - Exclusão de eventos
- [ ] Validação com schemas XSD
- [ ] Testes em ambiente de homologação
- [ ] Histórico detalhado de envios
- [ ] Relatórios e dashboards

---

## 👨‍💻 Desenvolvido para

**Projeto:** Sistema de Gestão de Processos Trabalhistas  
**Cliente:** [Nome do Cliente]  
**Data:** Dezembro 2025  
**Versão:** 2.0.0 (Fase 2 - Assinatura e Envio Completa)

---

## 📋 Status dos Códigos

**Status dos Registros (campo `status`):**
- `P` - Pendente (XML gerado, aguardando assinatura)
- `A` - Assinado (XML assinado, aguardando envio)
- `S` - Sucesso (Enviado e aceito pelo eSocial)
- `R` - Rejeitado (Enviado mas rejeitado pelo eSocial)

**Ambientes eSocial:**
- `homologacao` - Testes (recomendado)
- `producao_restrita` - Produção restrita (empresas participantes)
- `producao` - Produção (ainda não implementado)

---

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique a seção "Solução de Problemas" acima
2. Consulte os logs do servidor em tempo real
3. Execute os scripts de teste fornecidos
4. Valide os dados no banco de dados (DB Browser for SQLite)

---

**Última atualização:** 23/12/2025

## 🔄 Histórico de Atualizações

### v1.1.0 - 23/12/2025
- ✅ Adicionada interface frontend completa com modal de geração
- ✅ Implementado filtro de busca por CPF do trabalhador
- ✅ Criados endpoints `/api/workers` e `/api/processes`
- ✅ Adicionadas colunas `xml_path` e `evento_id` na tabela repos_web_service
- ✅ Implementada autenticação JWT em todos os endpoints XML
- ✅ Correção do campo `nrinsc` no modelo IdeEmpregador
- ✅ Script `add_xml_columns.py` para migração de banco de dados

### v1.0.0 - 23/12/2025
- ✅ Primeira versão funcional (MVP)
- ✅ Geração, salvamento e download de XML S-2501
- ✅ Endpoints básicos de API
