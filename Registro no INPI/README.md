# 📋 Registro no INPI - Sistema eSocial S-2500/S-2501

**Data de Preparação:** 21/02/2026  
**Status:** 🔄 Em Preparação

---

## 📂 Estrutura desta Pasta

```
Registro no INPI/
├── README.md                          ← Você está aqui
├── 01-INFORMACOES-TITULAR.md          ← Dados do titular (preencher)
├── 02-DESCRICAO-TECNICA.md            ← Descrição técnica do software
├── 03-RESUMO-HASH.md                  ← Template do resumo hash
├── 04-CHECKLIST.md                    ← Checklist de documentos
├── 05-INSTRUCOES-PASSO-A-PASSO.md     ← Guia completo de registro
├── gerar-pacote-inpi.ps1              ← Script para criar ZIP do código
├── calcular-hash.ps1                  ← Script para gerar hash SHA-512
└── documentacao/                      ← Documentos técnicos (PDF/imagens)
```

---

## 🎯 Próximos Passos

### 1️⃣ Preencher Informações do Titular
Edite o arquivo: `01-INFORMACOES-TITULAR.md`
- Complete seus dados pessoais ou da empresa
- Guarde documentos de identidade em formato digital

### 2️⃣ Revisar Descrição Técnica
Edite o arquivo: `02-DESCRICAO-TECNICA.md`
- Ajuste conforme necessário
- Adicione informações específicas do seu projeto

### 3️⃣ Gerar Pacote do Código-Fonte
Execute o script:
```powershell
.\gerar-pacote-inpi.ps1
```
Isso criará o arquivo `sistema-esocial-s2500-s2501.zip`

### 4️⃣ Calcular Hash SHA-512
Execute o script:
```powershell
.\calcular-hash.ps1
```
Isso gerará o arquivo `hash-sha512.txt`

### 5️⃣ Preencher Resumo Hash
Edite o arquivo: `03-RESUMO-HASH.md`
- Cole o hash gerado
- Complete as datas
- Revise as informações

### 6️⃣ Verificar Checklist
Abra o arquivo: `04-CHECKLIST.md`
- Marque cada item conforme completar
- Certifique-se de ter todos os documentos

### 7️⃣ Protocolar no INPI
Siga as instruções em: `05-INSTRUCOES-PASSO-A-PASSO.md`

---

## 💰 Custos Estimados (2026)

| Item | Valor |
|------|-------|
| Taxa de Registro (Pessoa Física) | R$ 195,00 |
| Taxa de Registro (Pessoa Jurídica) | R$ 390,00 |
| Taxa de Registro (Microempresa/MEI) | R$ 97,50 (50% desconto) |

---

## 📞 Contatos INPI

- **Site:** https://www.gov.br/inpi
- **e-Processo:** https://www.gov.br/inpi/pt-br/servicos/programas-de-computador
- **Telefone:** 0800 0160 100
- **E-mail:** cgrec@inpi.gov.br

---

## ⚠️ Avisos Importantes

### Antes de Gerar o Pacote:
✅ Remova TODAS as credenciais, senhas e tokens do código  
✅ Remova arquivos de configuração com dados sensíveis  
✅ Limpe node_modules e __pycache__  
✅ Remova arquivos de build/dist  
✅ Verifique se o ZIP ficará menor que 50 MB  

### Durante o Preenchimento:
✅ Use CPF válido (pessoa física) ou CNPJ válido (pessoa jurídica)  
✅ Endereço completo e atualizado  
✅ E-mail válido para receber notificações  
✅ Telefone de contato ativo  

### Prazo de Análise:
⏱️ Aproximadamente **7 dias úteis** após protocolar

---

## 📚 Documentação de Referência

- [Manual do INPI - Programas de Computador](https://www.gov.br/inpi/pt-br/servicos/programas-de-computador)
- [Lei de Software (Lei nº 9.609/1998)](http://www.planalto.gov.br/ccivil_03/leis/l9609.htm)
- [Resolução INPI/PR nº 158/2016](https://www.gov.br/inpi/pt-br/assuntos/arquivos-dirpa/resolucao_158-2016.pdf)

---

**Dúvidas?** Leia o arquivo `05-INSTRUCOES-PASSO-A-PASSO.md` para orientações detalhadas.
