# ✅ Checklist de Registro no INPI

**Data de Início:** ___/___/2026  
**Data Prevista de Protocolo:** ___/___/2026

---

## 📋 Fase 1: Preparação de Documentos

### Documentos do Titular

#### Pessoa Física:
- [ ] RG ou CNH digitalizado (frente e verso)
- [ ] CPF (documento ou comprovante de situação cadastral)
- [ ] Comprovante de endereço atualizado (máx. 90 dias)
- [ ] E-mail válido e ativo
- [ ] Telefone de contato

#### Pessoa Jurídica:
- [ ] Contrato Social ou Estatuto atualizado
- [ ] Última alteração contratual (se houver)
- [ ] Comprovante de inscrição no CNPJ
- [ ] RG ou CNH do representante legal
- [ ] CPF do representante legal
- [ ] Comprovante de endereço da empresa (máx. 90 dias)
- [ ] E-mail institucional válido
- [ ] Telefone de contato da empresa

### Documentos do Software

- [ ] Código-fonte organizado e limpo
- [ ] Arquivo README.md atualizado
- [ ] Documentação técnica (arquivos .md em /docs)
- [ ] Diagramas de arquitetura (se houver)
- [ ] Manual do usuário (se houver)
- [ ] Licença de software definida

---

## 🔧 Fase 2: Preparação do Código-Fonte

### Limpeza do Código

- [ ] Remover pasta `node_modules/` do frontend
- [ ] Remover pasta `__pycache__/` do backend
- [ ] Remover pasta `.venv/` ou `venv/`
- [ ] Remover pasta `dist/` e `build/`
- [ ] Remover arquivos `.env` com credenciais
- [ ] Remover arquivos de log (*.log)
- [ ] Remover arquivos temporários

### Remoção de Dados Sensíveis

- [ ] Senhas e tokens removidos do código
- [ ] URLs de produção substituídas por exemplos
- [ ] Chaves de API removidas
- [ ] Certificados digitais removidos (.pfx, .pem)
- [ ] Dados de teste com CPF/CNPJ fictícios
- [ ] Credenciais de banco de dados/API removidas

### Verificação Final do Código

- [ ] Código compila sem erros
- [ ] Comentários em português adequados
- [ ] Código formatado e padronizado
- [ ] Arquivos de configuração (.json, .yml) revisados
- [ ] Dependências listadas em package. json e requirements.txt

---

## 📦 Fase 3: Geração do Pacote

### Criar Arquivo ZIP

- [ ] Executar script `gerar-pacote-inpi.ps1`
- [ ] Verificar tamanho do ZIP (máx. 50 MB)
- [ ] Se > 50 MB, remover arquivos desnecessários
- [ ] Testar extração do ZIP para validar integridade
- [ ] Renomear para: `sistema-esocial-s2500-s2501.zip`

### Gerar Hash SHA-512

- [ ] Executar script `calcular-hash.ps1`
- [ ] Copiar hash gerado
- [ ] Colar hash no arquivo `03-RESUMO-HASH.md`
- [ ] Salvar arquivo `hash-sha512.txt`
- [ ] Validar hash (executar comando novamente e comparar)

---

## 📝 Fase 4: Preenchimento de Formulários

### Informações do Titular

- [ ] Arquivo `01-INFORMACOES-TITULAR.md` totalmente preenchido
- [ ] Dados conferidos (CPF/CNPJ válidos)
- [ ] Endereço completo e correto
- [ ] E-mail testado (enviar e receber mensagem)
- [ ] Telefone testado

### Descrição Técnica

- [ ] Arquivo `02-DESCRICAO-TECNICA.md` revisado
- [ ] Linguagens de programação listadas
- [ ] Funcionalidades descritas claramente
- [ ] Campo de aplicação definido
- [ ] Datas de criação preenchidas
- [ ] Histórico de versões atualizado

### Resumo Hash

- [ ] Arquivo `03-RESUMO-HASH.md` completamente preenchido
- [ ] Hash SHA-512 colado corretamente
- [ ] Tamanho do arquivo ZIP informado
- [ ] Todas as datas preenchidas
- [ ] Declarações lidas e aceitas
- [ ] Assinatura (física ou digital)

---

## 💰 Fase 5: Pagamento

### Gerar GRU (Guia de Recolhimento da União)

- [ ] Acessar site do INPI
- [ ] Selecionar serviço: "Anotação de Registro de Programa de Computador"
- [ ] Código do serviço: **2103** (Registro de Programa de Computador)
- [ ] Informar tipo de pessoa (física ou jurídica)
- [ ] Verificar valor correto:
  - [ ] Pessoa Física: R$ 195,00
  - [ ] Pessoa Jurídica: R$ 390,00
  - [ ] Microempresa/MEI: R$ 97,50 (50% desconto)
- [ ] Gerar GRU
- [ ] Salvar PDF da GRU

### Realizar Pagamento

- [ ] Pagamento via PIX, boleto ou débito online
- [ ] Guardar comprovante de pagamento
- [ ] Aguardar compensação (até 2 dias úteis)
- [ ] Verificar se pagamento foi confirmado no sistema

---

## 🌐 Fase 6: Protocolo Eletrônico

### Acessar Sistema e-Processo (INPI)

- [ ] Acessar: https://www.gov.br/inpi/pt-br/servicos/programas-de-computador
- [ ] Criar conta no Gov.br (se não tiver)
- [ ] Login com CPF/CNPJ e senha
- [ ] Acessar "Serviços Digitais" → "Programas de Computador"

### Preencher Formulário Online

- [ ] Tipo de pedido: "Registro de Programa de Computador"
- [ ] Preencher dados do titular
- [ ] Preencher dados do programa
- [ ] Informar título: "Sistema eSocial S-2500/S-2501"
- [ ] Informar data de criação
- [ ] Descrever linguagens de programação
- [ ] Descrever campo de aplicação

### Upload de Arquivos

- [ ] Anexar: `sistema-esocial-s2500-s2501.zip` (código-fonte)
- [ ] Anexar: `03-RESUMO-HASH.md` convertido para PDF
- [ ] Anexar: `hash-sha512.txt`
- [ ] Anexar: RG ou CNH do titular
- [ ] Anexar: Comprovante de CPF/CNPJ
- [ ] Anexar: Contrato Social (se pessoa jurídica)
- [ ] Anexar: Comprovante de pagamento da GRU
- [ ] Anexar: Procuração (se aplicável)

### Revisar e Protocolar

- [ ] Revisar todos os dados preenchidos
- [ ] Conferir todos os anexos
- [ ] Aceitar termos de uso
- [ ] Confirmar declaração de autoria
- [ ] Clicar em "Protocolar Pedido"
- [ ] Salvar número do protocolo
- [ ] Salvar recibo de protocolo (PDF)
- [ ] Imprimir comprovante

---

## 📧 Fase 7: Acompanhamento

### Após Protocolar

- [ ] Anotar número do pedido: BR __ ____ ______-_
- [ ] Anotar data do protocolo: ___/___/2026
- [ ] Cadastrar alertas de e-mail (notificações do INPI)
- [ ] Adicionar ao calendário: verificar status semanalmente

### Monitoramento do Processo

- [ ] Acompanhar via sistema e-Processo
- [ ] Verificar RPI (Revista da Propriedade Industrial) semanalmente
- [ ] Responder a eventuais exigências (prazo: 60 dias)
- [ ] Aguardar análise (prazo médio: 7 dias úteis)

### Recebimento do Certificado

- [ ] Certificado emitido (digital)
- [ ] Download do certificado em PDF
- [ ] Salvar em local seguro
- [ ] Imprimir cópia física
- [ ] Registrar número do registro: __________________________
- [ ] Adicionar número de registro ao código-fonte (comentários)

---

## 📂 Fase 8: Organização Final

### Arquivo de Documentos

- [ ] Criar pasta: "INPI - Registro Concluído [DATA]"
- [ ] Mover todos os documentos para a pasta
- [ ] Criar backup em nuvem (Google Drive, OneDrive)
- [ ] Criar backup local (HD externo)

### Arquivo Digital da Pasta

```
INPI - Registro Concluído/
├── 01-Protocolo/
│   ├── recibo-protocolo.pdf
│   ├── comprovante-pagamento.pdf
│   └── numero-pedido.txt
├── 02-Documentos/
│   ├── RG-titular.pdf
│   ├── CPF-comprovante.pdf
│   └── contrato-social.pdf (se PJ)
├── 03-Software/
│   ├── sistema-esocial-s2500-s2501.zip
│   ├── hash-sha512.txt
│   └── resumo-hash.pdf
├── 04-Certificado/
│   ├── certificado-registro-inpi.pdf
│   └── numero-registro.txt
└── README-BACKUP.txt
```

### Atualizar Código-Fonte

- [ ] Adicionar número de registro ao README.md
- [ ] Atualizar arquivo LICENSE com número de registro
- [ ] Adicionar comentário no cabeçalho dos arquivos principais:
```javascript
/**
 * Sistema eSocial S-2500/S-2501
 * Copyright © 2026 [SEU NOME/EMPRESA]
 * Registrado no INPI sob nº BR __ ____ ______-_
 */
```

---

## 🎯 Resumo das Etapas

| Etapa | Status | Data Conclusão |
|-------|--------|----------------|
| 1. Preparar documentos do titular | [ ] | ___/___/2026 |
| 2. Limpar código-fonte | [ ] | ___/___/2026 |
| 3. Gerar arquivo ZIP | [ ] | ___/___/2026 |
| 4. Calcular hash SHA-512 | [ ] | ___/___/2026 |
| 5. Preencher formulários | [ ] | ___/___/2026 |
| 6. Gerar e pagar GRU | [ ] | ___/___/2026 |
| 7. Protocolar no e-Processo | [ ] | ___/___/2026 |
| 8. Receber certificado | [ ] | ___/___/2026 |

---

## ⚠️ Lembretes Importantes

### Antes de Protocolar:
- ✅ Revise TUDO duas vezes
- ✅ Teste o arquivo ZIP (extrair e verificar)
- ✅ Confirme que o hash está correto
- ✅ Valide CPF/CNPJ informados
- ✅ Verifique se o pagamento foi compensado

### Durante o Processo:
- ⏰ Prazo para responder exigências: **60 dias**
- ⏰ Prazo médio de análise: **7 dias úteis**
- ⏰ Verificar e-mail diariamente
- ⏰ Acessar sistema e-Processo semanalmente

### Após Receber o Certificado:
- 🎉 Comemorar!
- 📁 Fazer backup de tudo
- 📝 Atualizar documentação do projeto
- 🔐 Guardar certificado em local seguro

---

## 📞 Necessita Ajuda?

**INPI - Instituto Nacional da Propriedade Industrial**
- 🌐 Site: https://www.gov.br/inpi
- 📧 E-mail: cgrec@inpi.gov.br
- ☎️ Telefone: 0800 0160 100
- 💬 Atendimento: Segunda a sexta, 8h às 18h

---

**Checklist criado em:** 12/02/2026  
**Última atualização:** ___/___/2026  
**Responsável:** _________________________

---

**🎯 Meta: Protocolar até ___/___/2026**
