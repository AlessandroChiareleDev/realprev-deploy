# 📖 Instruções Passo a Passo - Registro no INPI

**Guia Completo para Registro de Software**  
**Sistema eSocial S-2500/S-2501**

---

## 🎯 Visão Geral do Processo

```
┌─────────────────────────────────────────────────────────────┐
│                    FLUXO COMPLETO                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  1. PREPARAR DOCUMENTOS (1-2 horas)                         │
│     └─> Reunir RG, CPF, comprovantes                       │
│                                                             │
│  2. PREPARAR CÓDIGO-FONTE (2-3 horas)                       │
│     └─> Limpar, organizar, remover credenciais             │
│                                                             │
│  3. GERAR PACOTE (30 minutos)                               │
│     └─> Criar ZIP e calcular hash                          │
│                                                             │
│  4. PREENCHER FORMULÁRIOS (1-2 horas)                       │
│     └─> Completar arquivos .md desta pasta                 │
│                                                             │
│  5. PAGAR TAXA (15 minutos)                                 │
│     └─> Gerar GRU e pagar R$ 195,00 ou R$ 390,00           │
│                                                             │
│  6. PROTOCOLAR (30 minutos)                                 │
│     └─> Upload no sistema e-Processo do INPI               │
│                                                             │
│  7. AGUARDAR ANÁLISE (7 dias úteis em média)                │
│     └─> Acompanhar por e-mail e sistema                    │
│                                                             │
│  8. RECEBER CERTIFICADO (instantâneo após aprovação)        │
│     └─> Download do certificado digital                    │
│                                                             │
└─────────────────────────────────────────────────────────────┘

⏱️ TEMPO TOTAL DE TRABALHO: ~6-9 horas
⏱️ PRAZO TOTAL (com análise): ~10-15 dias
```

---

## 📋 PASSO 1: Preparar Documentos do Titular

### 🕐 Tempo estimado: 1-2 horas

### 1.1 - Pessoa Física

#### Documentos Necessários:
```
✅ RG ou CNH (frente e verso)
✅ CPF (documento ou comprovante online)
✅ Comprovante de endereço (máx. 90 dias)
```

#### Como Obter:

**CPF (Comprovante de Situação Cadastral):**
1. Acesse: https://servicos.receita.fazenda.gov.br/servicos/cpf/consultasituacao/consultapublica.asp
2. Digite seu CPF
3. Digite a data de nascimento
4. Resolva o CAPTCHA
5. Clique em "Consultar"
6. Tire um print ou salve em PDF (Ctrl+P → Salvar como PDF)

**Comprovante de Endereço:**
- Conta de luz, água, telefone, internet
- Extrato bancário
- Correspondência oficial (máx. 90 dias)
- Se não tiver em seu nome, adicionar declaração de residência

#### Digitalizar Documentos:
```powershell
# Salvar em alta qualidade
# Formato: PDF ou JPG
# Resolução: mínimo 300 DPI
# Tamanho máximo por arquivo: 5 MB
# Nomenclatura sugerida:
#   - RG-frente.pdf
#   - RG-verso.pdf
#   - CPF-comprovante.pdf
#   - comprovante-endereco.pdf
```

### 1.2 - Pessoa Jurídica

#### Documentos Necessários:
```
✅ Contrato Social atualizado
✅ Última Alteração Contratual (se houver)
✅ Comprovante de inscrição no CNPJ (Cartão CNPJ)
✅ RG ou CNH do representante legal
✅ CPF do representante legal
✅ Comprovante de endereço da empresa
```

#### Como Obter Cartão CNPJ:
1. Acesse: https://solucoes.receita.fazenda.gov.br/servicos/cnpjreva/cnpjreva_solicitacao.asp
2. Digite o CNPJ da empresa
3. Resolva o CAPTCHA
4. Clique em "Consultar"
5. Salve em PDF

#### Organizar em Pasta:
```
C:\Dev\Projeto\Registro no INPI\documentacao\
├── titular\
│   ├── RG-titular-frente.pdf
│   ├── RG-titular-verso.pdf
│   ├── CPF-comprovante.pdf
│   └── comprovante-endereco.pdf
└── empresa\ (se PJ)
    ├── contrato-social.pdf
    ├── alteracao-contratual.pdf
    ├── cartao-cnpj.pdf
    ├── RG-representante-frente.pdf
    └── RG-representante-verso.pdf
```

---

## 🧹 PASSO 2: Preparar Código-Fonte

### 🕐 Tempo estimado: 2-3 horas

### 2.1 - Remover Arquivos Desnecessários

**Execute manualmente ou use o script (próximo passo):**

```powershell
# Navegar até pasta do projeto
cd C:\Dev\Projeto

# Remover node_modules (frontend)
Remove-Item -Recurse -Force .\frontend\node_modules -ErrorAction SilentlyContinue

# Remover __pycache__ (backend)
Get-ChildItem -Recurse -Filter "__pycache__" | Remove-Item -Recurse -Force

# Remover .venv (ambientes virtuais)
Remove-Item -Recurse -Force .\python-backend\.venv -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force .\python-backend\venv -ErrorAction SilentlyContinue

# Remover builds
Remove-Item -Recurse -Force .\frontend\dist -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force .\frontend\build -ErrorAction SilentlyContinue

# Remover logs
Get-ChildItem -Recurse -Filter "*.log" | Remove-Item -Force
```

### 2.2 - Remover Dados Sensíveis

**⚠️ CRÍTICO: Verificar e Remover**

#### Arquivos Comuns com Credenciais:
```
❌ .env
❌ .env.local
❌ .env.production
❌ config.json (se tiver senhas)
❌ credentials.json
❌ secrets.json
❌ *.pfx (certificados digitais)
❌ *.pem (chaves privadas)
```

#### Script de Verificação:
```powershell
# Buscar por possíveis senhas no código
cd C:\Dev\Projeto
Select-String -Path .\**\*.py,.\**\*.js,.\**\*.jsx -Pattern "password|senha|token|secret|api_key" -CaseSensitive:$false | Select-Object Path, LineNumber, Line | Format-Table

# Revisar resultados manualmente!
```

#### O que Fazer:
1. Abra cada arquivo encontrado
2. Substitua valores reais por exemplos:

```javascript
// ❌ ANTES (NÃO ENVIAR!)
const API_KEY = "AIzaSyC9x1X2Y3Z4W5V6U7T8S9R0Q1P2O3N4M5L6";
const DB_PASSWORD = "minhaSenha123!";

// ✅ DEPOIS (SEGURO)
const API_KEY = "SUA_API_KEY_AQUI";
const DB_PASSWORD = "senha_do_banco_de_dados";
```

```python
# ❌ ANTES
DATABASE_URL = "sqlite:///C:/Dev/Projeto/python-backend/s2501.db"
SERPRO_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOi..."

# ✅ DEPOIS
DATABASE_URL = "sqlite:///caminho/para/banco.db"
SERPRO_TOKEN = "SEU_TOKEN_SERPRO_AQUI"
```

### 2.3 - Criar Arquivo .gitignore para Referência

Mesmo que o INPI não use Git, é bom ter para documentar o que foi excluído:

```bash
# .gitignore-inpi (criar como referência)
# Este arquivo documenta o que foi excluído do pacote INPI

# Dependências
node_modules/
__pycache__/
*.pyc
.venv/
venv/
env/

# Builds
dist/
build/
*.egg-info/

# Logs
*.log
logs/

# Configurações sensíveis
.env
.env.*
config/secrets.json
credentials.json

# Certificados
*.pfx
*.pem
*.key

# Dados de teste
database/
*.db
*.sqlite

# IDEs
.vscode/
.idea/
*.swp
```

---

## 📦 PASSO 3: Gerar Pacote para INPI

### 🕐 Tempo estimado: 30 minutos

### 3.1 - Executar Script de Geração

```powershell
# Abrir PowerShell na pasta
cd "C:\Dev\Projeto\Registro no INPI"

# Executar script
.\gerar-pacote-inpi.ps1
```

**O script fará:**
1. Criar pasta temporária com código limpo
2. Copiar apenas arquivos essenciais
3. Excluir automaticamente:
   - node_modules, __pycache__, .venv
   - Arquivos .env
   - Builds e logs
   - .git (histórico de versão não é necessário)
4. Criar arquivo ZIP
5. Informar tamanho do arquivo

### 3.2 - Verificar Tamanho

**Limite do INPI: 50 MB**

```powershell
# Ver tamanho do ZIP
Get-Item .\sistema-esocial-s2500-s2501.zip | Select-Object Name, @{Name="SizeMB";Expression={($_.Length/1MB).ToString("F2")}}
```

**Se > 50 MB:**
```powershell
# Opção 1: Remover documentação em excesso
# Manter apenas: README.md e arquivos essenciais em /docs

# Opção 2: Remover testes E2E (opcional)
# Nota: É bom manter, mas pode remover se necessário

# Opção 3: Comprimir mais
# Usar 7-Zip com máxima compressão:
7z a -tzip -mx=9 sistema-esocial-s2500-s2501.zip [PASTA]
```

### 3.3 - Calcular Hash SHA-512

```powershell
# Executar script de hash
.\calcular-hash.ps1

# Ou manualmente:
certutil -hashfile sistema-esocial-s2500-s2501.zip SHA512 > hash-sha512.txt

# Ver o hash
Get-Content hash-sha512.txt
```

**Resultado esperado (exemplo):**
```
SHA512 hash de sistema-esocial-s2500-s2501.zip:
a1b2c3d4e5f6...
...
...
CertUtil: -hashfile comando concluído com êxito.
```

### 3.4 - Copiar Hash para Resumo

1. Abra o arquivo `hash-sha512.txt`
2. Copie APENAS o hash (linhas do meio, sem cabeçalho/rodapé)
3. Abra `03-RESUMO-HASH.md`
4. Cole no campo indicado

---

## 📝 PASSO 4: Preencher Formulários

### 🕐 Tempo estimado: 1-2 horas

### 4.1 - Arquivo: 01-INFORMACOES-TITULAR.md

```markdown
# Abrir arquivo
code "01-INFORMACOES-TITULAR.md"

# Preencher TODOS os campos
# Marcar [X] no tipo de titular
# Completar dados pessoais/empresariais
# Listar co-autores (se houver)
# Indicar tipo de desenvolvimento (pessoal/empresarial/acadêmico)
```

### 4.2 - Arquivo: 02-DESCRICAO-TECNICA.md

```markdown
# Abrir arquivo
code "02-DESCRICAO-TECNICA.md"

# O arquivo já está pré-preenchido!
# Revisar e ajustar:
#   - Datas de criação/publicação
#   - Versão do software
#   - Tecnologias (se adicionou alguma biblioteca nova)
#   - Funcionalidades (se implementou algo novo)
#   - Tipo de licença
```

### 4.3 - Arquivo: 03-RESUMO-HASH.md

```markdown
# Abrir arquivo
code "03-RESUMO-HASH.md"

# Preencher:
#   1. Nome do titular (copiar de 01)
#   2. Colar hash SHA-512 (gerado no passo 3)
#   3. Tamanho do arquivo ZIP em MB
#   4. Todas as datas (criação, depósito, etc)
#   5. Ler e aceitar declarações
#   6. Assinar (escrever nome completo)
```

### 4.4 - Converter 03-RESUMO-HASH.md para PDF

**o INPI aceita PDF para o resumo hash**

```powershell
# Opção 1: Usar VS Code
# 1. Abrir 03-RESUMO-HASH.md no VS Code
# 2. Ctrl+Shift+P
# 3. Digitar "Markdown PDF"
# 4. Selecionar "Markdown PDF: Export (PDF)"
# Ou simplesmente Ctrl+P → Salvar como PDF no navegador

# Opção 2: Imprimir como PDF
# 1. Abrir 03-RESUMO-HASH.md em qualquer visualizador Markdown
# 2. Ctrl+P (Imprimir)
# 3. Selecionar "Microsoft Print to PDF"
# 4. Salvar como: 03-RESUMO-HASH.pdf
```

---

## 💰 PASSO 5: Pagar Taxa do INPI

### 🕐 Tempo estimado: 15-30 minutos

### 5.1 - Acessar Portal do INPI

```
URL: https://www.gov.br/inpi/pt-br/servicos/programas-de-computador
```

Ou buscar no Google: **"INPI registro de software"**

### 5.2 - Emitir GRU (Guia de Recolhimento da União)

**Passo a passo:**

1. Clique em **"Emitir GRU Eletrônica"**
2. Selecione:
   - **Tipo de Serviço:** Anotação de Registro de Programa de Computador
   - **Código:** 2103
3. Preencha:
   - **CPF/CNPJ do Depositante:** [SEU CPF/CNPJ]
   - **Nome/Razão Social:** [SEU NOME]
4. Verifique o valor:
   - **Pessoa Física:** R$ 195,00
   - **Pessoa Jurídica:** R$ 390,00
   - **Microempresa/MEI:** R$ 97,50 (selecionar desconto)
5. Clique em **"Emitir GRU"**
6. Salve o PDF da GRU

### 5.3 - Realizar Pagamento

**Opções de Pagamento:**

#### A) PIX (Mais Rápido!)
```
1. Abrir app do banco
2. Ler QR Code da GRU
3. Confirmar pagamento
4. Salvar comprovante
```
Compensação: **Imediata a 2 horas**

#### B) Boleto Bancário
```
1. Copiar código de barras da GRU
2. Pagar no app do banco ou internet banking
3. Salvar comprovante
```
Compensação: **1 a 2 dias úteis**

#### C) Débito Online
```
1. Usar sistema de pagamento no site do INPI
2. Pagar com cartão de débito
```
Compensação: **Imediata**

### 5.4 - Aguardar Compensação

**Verificar compensação:**
```
1. Aguardar pelo menos 2 horas (PIX) ou 2 dias (boleto)
2. Acessar: https://gru.inpi.gov.br/pag/
3. Consultar GRU pelo número
4. Status deve estar: "Paga"
```

⚠️ **Importante:** Só protocolar APÓS confirmação de pagamento!

---

## 🌐 PASSO 6: Protocolar no Sistema e-Processo

### 🕐 Tempo estimado: 30-45 minutos

### 6.1 - Criar Conta Gov.br (se não tiver)

```
URL: https://sso.acesso.gov.br/

1. Clicar em "Criar sua conta gov.br"
2. Informar CPF
3. Informar dados pessoais
4. Criar senha forte
5. Validar por:
   - Bancos credenciados (nível prata/ouro)
   - Internet Banking
   - ou reconhecimento facial (app gov.br)
```

**Nível necessário:** Prata ou Ouro (para assinar digitalmente)

### 6.2 - Acessar Sistema e-Processo do INPI

```
URL: https://www.gov.br/inpi/pt-br/servicos/programas-de-computador

1. Clicar em "Acesso ao Sistema"
2. Fazer login com Gov.br
3. Autorizar acesso do INPI aos dados do Gov.br
```

### 6.3 - Iniciar Novo Pedido

**No painel do e-Processo:**

1. Clicar em **"Novo Pedido"**
2. Selecionar: **"Registro de Programa de Computador"**
3. Clicar em **"Iniciar"**

### 6.4 - Preencher Dados do Pedido

#### Tela 1: Dados do Titular
```
Nome/Razão Social: [Copiar de 01-INFORMACOES-TITULAR.md]
CPF/CNPJ: [Informar]
Endereço Completo: [Informar todos os campos]
E-mail: [E-mail válido e ativo!]
Telefone: [Com DDD]
```

#### Tela 2: Dados do Programa
```
Título do Programa: Sistema eSocial S-2500/S-2501

Data de Criação: [Data do primeiro desenvolvimento]

Linguagem de Programação: (selecionar múltiplas)
  ☑ JavaScript
  ☑ Python
  ☑ HTML
  ☑ CSS
  ☑ SQL (SQLite)

Campo de Aplicação: (selecionar)
  ☑ Gestão Empresarial
  ☑ Recursos Humanos
  ☑ Contabilidade
```

#### Tela 3: Tipo de Obra
```
Tipo: [X] Obra Original
```

### 6.5 - Upload de Arquivos

**Arquivos Obrigatórios:**

| Arquivo | Tipo | Tamanho Máx |
|---------|------|-------------|
| Código-Fonte (ZIP) | `sistema-esocial-s2500-s2501.zip` | 50 MB |
| Resumo Hash (PDF) | `03-RESUMO-HASH.pdf` | 5 MB |
| Hash SHA-512 (TXT) | `hash-sha512.txt` | 1 KB |
| RG ou CNH | `RG-titular.pdf` | 5 MB |
| CPF | `CPF-comprovante.pdf` | 5 MB |
| Comprovante Endereço | `comprovante-endereco.pdf` | 5 MB |
| GRU (Comprovante) | `comprovante-pagamento-gru.pdf` | 2 MB |

**Se Pessoa Jurídica, adicionar:**
- Contrato Social
- Cartão CNPJ
- RG do representante legal

**Upload:**
```
1. Clicar em "Anexar Arquivo"
2. Selecionar tipo de documento no dropdown
3. Escolher arquivo
4. Aguardar upload (barra de progresso)
5. Repetir para todos os arquivos
```

### 6.6 - Declarações e Termos

**Ler atentamente e marcar:**

```
☑ Declaro ser o autor ou titular dos direitos do programa de computador

☑ Declaro que as informações prestadas são verdadeiras

☑ Declaro que o arquivo depositado contém o código-fonte completo

☑ Estou ciente de que informações falsas configuram crime

☑ Li e aceito os termos de uso do sistema e-Processo
```

### 6.7 - Revisar e Confirmar

**Tela de Revisão:**
```
1. Conferir TODOS os dados preenchidos
2. Verificar lista de arquivos anexados (todos presentes?)
3. Conferir se GRU está paga
4. Se tudo OK, clicar em "Confirmar e Assinar"
```

### 6.8 - Assinatura Digital

```
1. Sistema pedirá autenticação Gov.br novamente
2. Confirmar com senha Gov.br
3. Pode pedir código SMS (se nível prata)
4. Ou reconhecimento facial (se nível ouro via app)
```

### 6.9 - Protocolar

```
1. Após assinar, clicar em "Protocolar Pedido"
2. Aguardar processamento (pode levar 1-2 minutos)
3. Tela de confirmação aparecerá
```

### 6.10 - Salvar Comprovante de Protocolo

```
1. Anotar NÚMERO DO PEDIDO: BR __ ____ ______-_
2. Anotar DATA DO PROTOCOLO: ___/___/2026
3. Baixar PDF do recibo de protocolo
4. Imprimir cópia física
5. Salvar em: C:\Dev\Projeto\Registro no INPI\comprovante-protocolo.pdf
```

---

## 📧 PASSO 7: Acompanhar Processo

### 🕐 Tempo estimado: Aguardar 7-10 dias úteis

### 7.1 - Configurar Notificações

**Imediatamente após protocolar:**

```
1. Acessar configurações do e-Processo
2. Menu: "Meus Dados" → "Notificações"
3. Marcar:
   ☑ Receber e-mails sobre movimentações do processo
   ☑ Receber alertas de exigências
   ☑ Receber confirmação de deferimento
4. Confirmar e-mail cadastrado está correto
```

### 7.2 - Verificar Status Semanalmente

**Como acompanhar:**

```
1. Acessar e-Processo: https://www.gov.br/inpi/pt-br/servicos/programas-de-computador
2. Login com Gov.br
3. Menu: "Meus Pedidos"
4. Localizar pedido pelo número: BR __ ____ ______-_
5. Ver status atual
```

**Status Possíveis:**

| Status | Significado | Ação |
|--------|-------------|------|
| **Protocolado** | Pedido recebido | Aguardar |
| **Em Análise** | Examinador analisando | Aguardar |
| **Exigência** | Falta algo ou precisa corrigir | Responder em 60 dias |
| **Deferido** | Aprovado! | Emitir certificado |
| **Indeferido** | Negado | Ver motivo / Recurso |

### 7.3 - Se Houver Exigência

**Prazo: 60 dias para responder**

```
1. Ler exigência com atenção
2. Verificar o que foi solicitado:
   - Documento faltando?
   - Informação incorreta?
   - Arquivo corrompido?
3. Preparar resposta/documentos
4. Protocolar através do e-Processo (mesma tela do pedido)
5. Aguardar nova análise
```

### 7.4 - Consultar RPI (Revista da Propriedade Industrial)

**Publicações oficiais saem às terças-feiras:**

```
URL: https://revistas.inpi.gov.br/rpi/

1. Acessar toda terça-feira
2. Buscar por número do pedido
3. Ver se houve alguma publicação sobre seu processo
```

---

## 🎉 PASSO 8: Receber Certificado

### 🕐 Tempo estimado: Instantâneo após deferimento

### 8.1 - Download do Certificado

**Quando processo for deferido:**

```
1. Você receberá e-mail do INPI
2. Acessar e-Processo
3. Menu: "Meus Pedidos" → [Seu pedido]
4. Clicar em "Certificado de Registro"
5. Baixar PDF
```

**Certificado conterá:**
- Número de Registro: BR XX XXXX XXXXXX-X
- Título do Programa
- Nome do Titular
- Data de Registro
- Hash SHA-512
- Validade: 50 anos

### 8.2 - Salvar e Guardar

```
1. Salvar PDF em local seguro:
   C:\Dev\Projeto\Registro no INPI\certificado-inpi-oficial.pdf

2. Fazer backup em nuvem

3. Imprimir cópia física e guardar em pasta física

4. Criar arquivo de texto com número de registro:
   numero-registro-inpi.txt
   Conteúdo: BR XX XXXX XXXXXX-X
```

### 8.3 - Atualizar Código-Fonte

**Adicionar número de registro ao projeto:**

#### README.md
```markdown
# Sistema eSocial S-2500/S-2501

**Registro INPI:** BR XX XXXX XXXXXX-X  
**Copyright © 2026** [Seu Nome/Empresa]
```

#### Arquivos de Código (Cabeçalho)
```javascript
/**
 * Sistema eSocial S-2500/S-2501
 * 
 * Copyright © 2026 [Seu Nome/Empresa]
 * Todos os direitos reservados.
 * 
 * Registrado no INPI sob nº BR XX XXXX XXXXXX-X
 * 
 * Este software é propriedade de [Seu Nome/Empresa].
 * Uso não autorizado é proibido.
 */
```

#### LICENSE (criar se não existir)
```
LICENÇA DE SOFTWARE PROPRIETÁRIO

Sistema eSocial S-2500/S-2501
Registro INPI: BR XX XXXX XXXXXX-X

Copyright © 2026 [Seu Nome/Empresa]
Todos os direitos reservados.

Este software e sua documentação são protegidos por direitos autorais
e pelo registro no Instituto Nacional da Propriedade Industrial (INPI).

Proibido:
- Uso comercial sem autorização
- Distribuição não autorizada
- Modificação sem permissão
- Engenharia reversa

Para licenciamento comercial, contate: [seu-email@exemplo.com]
```

---

## ✅ Checklist Final

### Após Receber o Certificado:

- [ ] Certificado baixado e salvo
- [ ] Backup em nuvem realizado
- [ ] Cópia física impressa
- [ ] Número de registro anotado
- [ ] README.md atualizado
- [ ] Cabeçalhos de código atualizados
- [ ] Arquivo LICENSE criado/atualizado
- [ ] Cópia do certificado enviada para contador/advogado (se aplicável)

---

## 🎊 Parabéns!

**Seu software está oficialmente registrado no INPI!**

### Benefícios que Você Conquistou:

✅ **Proteção Legal:** 50 anos de direitos autorais  
✅ **Propriedade Industrial:** Reconhecida nacionalmente  
✅ **Valor de Mercado:** Software valorizado para vendas/parcerias  
✅ **Segurança Jurídica:** Prova de autoria e data de criação  
✅ **Diferencial Competitivo:** Certificação oficial do INPI  

### Próximos Passos (Opcional):

1. **Registrar Marca:** Se quiser proteger o nome "Sistema eSocial S-2500/S-2501"
2. **Licenciamento:** Criar contratos de licença para comercialização
3. **Registro Internacional:** Registrar em outros países (via PCT)
4. **Marketing:** Divulgar certificação INPI em materiais de marketing

---

## 📞 Suporte e Dúvidas

### INPI - Instituto Nacional da Propriedade Industrial

```
🌐 Site: https://www.gov.br/inpi
📧 E-mail: cgrec@inpi.gov.br
☎️ Telefone: 0800 0160 100
💬 Horário: Segunda a sexta, 8h às 18h
📍 Endereço: Rua Mayrink Veiga, 9 - Centro, Rio de Janeiro - RJ
```

### FAQ (Perguntas Frequentes)

**P: Quanto tempo demora a análise?**
R: Em média 7 dias úteis, mas pode levar até 15 dias.

**P: E se eu perder o prazo de uma exigência?**
R: O processo será arquivado. Você precisará protocolar novo pedido e pagar novamente.

**P: Posso alterar informações após protocolar?**
R: Não diretamente. Se houver erro, aguarde exigência ou entre em contato com INPI.

**P: O certificado tem validade?**
R: Sim, 50 anos a partir de 1º de janeiro do ano seguinte à criação.

**P: Preciso renovar?**
R: Não, o registro é único e vitalício (50 anos).

**P: Posso registrar atualizações do software?**
R: Sim, você pode registrar novas versões como "Registro de Versão Atualizada".

---

**Documento criado em:** 12/02/2026  
**Versão:** 4.0  
**Última atualização:** 21/02/2026

---

**🚀 Boa sorte com seu registro!**
