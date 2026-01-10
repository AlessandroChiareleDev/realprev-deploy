# Perguntas para o Sistema S-2500

Estou configurando o sistema S-2501 e preciso das informações de integração com SERPRO que vocês já têm funcionando.

## 1. Credenciais SERPRO

Por favor, informe:

- **SERPRO_CONSUMER_KEY**: Qual é a consumer key usada?
- **SERPRO_CONSUMER_SECRET**: Qual é a consumer secret usada?

## 2. URLs da API SERPRO

- Qual URL de autenticação (token) vocês usam?
- Qual URL base da API SERPRO vocês usam?

## 3. Configuração

- Onde essas credenciais estão configuradas no sistema S-2500? (arquivo .env, variáveis de ambiente, banco de dados?)
- Existe alguma configuração adicional necessária?

## 4. Tipo de Credencial

- É credencial de **produção** ou **trial/sandbox**?
- Qual plano/contrato do SERPRO está sendo usado? (Consulta Básica CNPJ, CPF Light, etc.)

---

**Contexto**: O S-2501 está dando erro `invalid_client` ao tentar autenticar no SERPRO, indicando que as credenciais que estou usando não são válidas.
