# Perguntas para o Sistema 2500 - RESPOSTAS

## Integração SERPRO - CPF

1. **Qual é a URL exata da API SERPRO para consulta de CPF?**
   - **RESPOSTA**: `https://gateway.apiserpro.serpro.gov.br/consulta-cpf-df/v2`
   - Endpoint: `/{cpf}` (apenas o CPF, 11 dígitos)

2. **Quais campos são retornados na consulta de CPF?**
   - **RESPOSTA** (conforme sistema2500):
     - `ni` - CPF
     - `nome` - Nome completo
     - `nascimento` - Data de nascimento (formato: DDMMYYYY)
     - `situacao` - Objeto com `codigo` e `descricao`

3. **Como as credenciais SERPRO são configuradas no sistema 2500?**
   - **RESPOSTA**: Variáveis de ambiente:
     - `SERPRO_CNPJ_CONSUMER_KEY` - Consumer Key
     - `SERPRO_CNPJ_SECRET` - Consumer Secret
   - Também suporta MongoDB com criptografia

## Integração SERPRO - CNPJ

4. **Qual é a URL exata da API SERPRO para consulta de CNPJ?**
   - **RESPOSTA**: `https://gateway.apiserpro.serpro.gov.br/consulta-cnpj-df/v2`
   - Endpoint: `/basica/{cnpj}` para dados básicos

5. **Quais campos são extraídos da resposta do CNPJ?**
   - **RESPOSTA** (conforme sistema2500):
     - `ni` - CNPJ
     - `nomeEmpresarial` - Razão Social
     - `nomeFantasia` - Nome Fantasia
     - `dataAbertura` - Data de abertura
     - `tipoEstabelecimento`
     - `porte`
     - `capitalSocial`
     - `situacaoCadastral` - Objeto com status
     - `naturezaJuridica` - Objeto com código e descrição
     - `cnaePrincipal` - CNAE principal
     - `cnaeSecundarias` - Lista de CNAEs secundários
     - `endereco` - Objeto com endereço completo
     - `telefone` - Lista de telefones
     - `correioEletronico` - Email

6. **Como o sistema 2500 mapeia os dados do SERPRO para o modelo de Company/Empresa?**
   - **RESPOSTA**: Mapeamento direto dos campos retornados pela API

## Autenticação

7. **Como funciona o fluxo de autenticação OAuth2 com SERPRO?**
   - **RESPOSTA**:
     - Token endpoint: `https://gateway.apiserpro.serpro.gov.br/token`
     - Grant type: `client_credentials`
     - Headers: `Authorization: Basic {base64(consumer_key:consumer_secret)}`
     - Content-Type: `application/x-www-form-urlencoded`

8. **Como é feito o cache do token?**
   - **RESPOSTA**:
     - Token válido por ~3600 segundos (1 hora)
     - Buffer de segurança de 5 minutos antes de expirar
     - Armazenado em memória ou MongoDB

## Tratamento de Erros

9. **Como são tratados os erros 404 (não encontrado)?**
   - **RESPOSTA**: Lança exceção "CPF/CNPJ não encontrado na base da Receita Federal"

10. **Como são tratados os erros 401 (token expirado)?**
    - **RESPOSTA**: Solicita novo token automaticamente e repete a requisição

11. **Há retry automático em caso de falha?**
    - **RESPOSTA**: Sim, 3 tentativas com backoff exponencial (fator 2.0)

---

## CORREÇÕES APLICADAS NO S-2501:

1. ✅ URL CPF alterada de `v1` para `v2`
2. ✅ Variáveis de ambiente corrigidas para `SERPRO_CNPJ_CONSUMER_KEY` e `SERPRO_CNPJ_SECRET`
3. ✅ Tratamento de erro 404 retorna mensagem amigável

---

**Objetivo**: Sincronizar a implementação do S-2501 com a do S-2500 para garantir que ambos funcionem corretamente com a mesma API SERPRO.
