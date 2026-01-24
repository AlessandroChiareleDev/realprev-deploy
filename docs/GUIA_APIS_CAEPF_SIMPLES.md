# 🔑 GUIA: Como Obter APIs para CAEPF e Simples Nacional

**Data:** 24/01/2026

---

## 📌 RESUMO RÁPIDO

Temos **3 opções** de APIs:

| Opção | API | Gratuito? | Complexidade | Recomendação |
|-------|-----|-----------|--------------|--------------|
| **1** | **CNPJá (open.cnpja.com)** | ✅ SIM | Fácil | **RECOMENDADO para começar** |
| **2** | **CNPJ.ws** | ✅ Gratuito (3/min) | Fácil | Alternativa |
| **3** | **SERPRO BCadastros** | ❌ Pago + Convênio | Complexo | Produção oficial |

---

## 🚀 OPÇÃO 1: CNPJá API Pública (RECOMENDADO)

### ✅ Por que usar?
- **100% Gratuito**
- **Sem cadastro necessário**
- **Inclui Simples Nacional e MEI**
- 5 consultas/minuto
- Dados atualizados (máx 45 dias)

### 📡 Endpoint
```
GET https://open.cnpja.com/office/{cnpj}
```

### 🧪 Testar agora (copie e cole no navegador):
```
https://open.cnpja.com/office/07526557011659
```

### 📋 Dados retornados:
- ✅ Dados cadastrais da empresa
- ✅ **Simples Nacional** (se é optante)
- ✅ **MEI** (se é enquadrado)
- ✅ CNAEs
- ✅ Sócios
- ✅ Endereço

### ⚠️ Limitação:
- Consulta por **CNPJ**, não por CPF diretamente
- Para MEI, precisamos calcular o CNPJ a partir do CPF

---

## 🔧 OPÇÃO 2: CNPJ.ws

### 📡 Endpoint
```
GET https://comercial.cnpj.ws/{cnpj}
```

### 🧪 Testar:
```
https://comercial.cnpj.ws/07526557011659
```

### 📋 Planos:
| Plano | Limite | Preço |
|-------|--------|-------|
| Gratuito | 3/min | R$ 0 |
| Basic | 1.000/mês | R$ 29 |
| Pro | 10.000/mês | R$ 99 |

### 📚 Documentação:
- https://docs.cnpj.ws/

---

## 🏛️ OPÇÃO 3: SERPRO BCadastros (Oficial)

### ⚠️ Quando usar:
- Produção com dados oficiais da Receita Federal
- Necessidade de CAEPF (produtor rural)
- Volume alto de consultas

### 📋 Bases disponíveis:
- **Cadastro PF** (CPF)
- **Cadastro PJ** (CNPJ)
- **CAEPF** (Cadastro Atividade Econômica PF)
- **Simples Nacional**
- **CNO** (Cadastro Nacional de Obras)
- **Dívida Ativa**

### 🔐 Como contratar:

#### Passo 1: Autorização da Receita Federal
1. Empresa precisa ter **convênio/autorização da RFB**
2. Verificar se sua empresa se enquadra na [Portaria RFB nº 34/2021](http://normas.receita.fazenda.gov.br/sijut2consulta/link.action?naoPublicado=&idAto=117598&visao=compilado)

#### Passo 2: Contato com SERPRO
1. Acesse: https://loja.serpro.gov.br/
2. Procure por "Cadastro Compartilhado" ou "BCadastros"
3. Entre em contato: css.serpro@serpro.gov.br ou 0800 728 2323

#### Passo 3: Certificado Digital
- Necessário **e-CNPJ** da empresa

### 📚 Documentação BCadastros:
- https://bcadastros.serpro.gov.br/documentacao/
- https://bcadastros.serpro.gov.br/documentacao/contratacao/
- https://bcadastros.serpro.gov.br/documentacao/cadastro_caepf/
- https://bcadastros.serpro.gov.br/documentacao/cadastro_sn/

### 🧪 Ambiente de Teste BCadastros:
O SERPRO disponibiliza um ambiente de teste local com Docker:

```bash
# Instalar ambiente de teste
curl -s -k --connect-timeout 15 "https://bcad-prod-publico.s3.i02.estaleiro.serpro.gov.br/bcadastros-sample/bcadastros_sample.sh" | bash -s -- install

# Credenciais de teste
# user: bcadastros
# password: bcadastros

# Consultar (local)
curl -s -k https://bcadastros:bcadastros@localhost:6984/_all_dbs
```

---

## 📝 PASSO A PASSO RECOMENDADO

### Para TESTAR AGORA (sem credenciais):

1. **Use a API CNPJá pública** - funciona sem cadastro
2. **Já atualizei o código** para usar essa API como fallback

### Para PRODUÇÃO:

1. **Cadastre na CNPJ.ws** (R$ 29/mês) para mais consultas
2. **OU** contrate SERPRO BCadastros para dados oficiais

---

## 🔧 AÇÃO IMEDIATA

Vou atualizar o código do backend para usar a **API CNPJá pública** como fonte primária (gratuita), assim você pode testar agora mesmo!

### O que você precisa fazer:

1. **Nada!** - A API pública não requer credenciais
2. Suba o Docker: `docker-compose up --build`
3. Teste: `GET http://localhost:8001/api/consulta-extra/12345678901`

---

## 📞 Contatos Úteis

| Serviço | Contato |
|---------|---------|
| **SERPRO** | css.serpro@serpro.gov.br / 0800 728 2323 |
| **Loja SERPRO** | https://loja.serpro.gov.br/ |
| **CNPJ.ws** | contato@cnpj.ws |
| **CNPJá** | https://cnpja.com/ |

---

## 🔗 Links Importantes

### CNPJá (Gratuito)
- API Pública: https://cnpja.com/api/open
- Teste Online: https://open.cnpja.com/office/07526557011659

### CNPJ.ws
- Site: https://www.cnpj.ws/
- Documentação: https://docs.cnpj.ws/

### SERPRO BCadastros
- Documentação: https://bcadastros.serpro.gov.br/documentacao/
- CAEPF: https://bcadastros.serpro.gov.br/documentacao/cadastro_caepf/
- Simples: https://bcadastros.serpro.gov.br/documentacao/cadastro_sn/
- Contratação: https://bcadastros.serpro.gov.br/documentacao/contratacao/

### Receita Federal
- Consulta Simples: https://www8.receita.fazenda.gov.br/simplesnacional/aplicacoes.aspx?id=21

---

*Guia criado em 24/01/2026*
