# PERGUNTAS PARA O SISTEMA ORIGINAL (S-2500/S-2501)

## Contexto
Estou implementando a integração de funcionários com processos S-2500 e S-2501. A página de funcionários agora:
1. Mostra lista de empresas
2. Ao clicar em uma empresa, mostra os funcionários dessa empresa
3. Cada funcionário tem botões: **S-2500**, **S-2501**, **Editar**, **Excluir**

## URLs Implementadas
- `/employees` - Lista de empresas
- `/employees/company/:companyId` - Funcionários de uma empresa específica
- `/wizard-s2500/company/:companyId/employee/:employeeId` - Wizard S-2500 para funcionário
- `/s2501/company/:companyId/employee/:employeeId` - Formulário S-2501 (placeholder por enquanto)

## Perguntas

### 1. Sobre o S-2501
No sistema original, como funciona o S-2501? 
- Existe um wizard separado para S-2501?
- Quais são os steps/campos necessários?
- Existe componente já feito para S-2501?

### 2. Sobre a Relação Processo-Funcionário-Empresa
- O processo S-2500 fica vinculado a um funcionário específico?
- Um funcionário pode ter múltiplos processos S-2500 em andamento?
- Existe uma tabela de "rascunhos" ou "processos em andamento"?

### 3. Sobre o Banco de Dados
- Existe tabela `s2500_drafts` ou similar para salvar rascunhos?
- Quais campos são necessários para vincular empresa/funcionário/processo?

### 4. Sobre o Fluxo
- Quando o usuário clica em "S-2500" de um funcionário, ele deve:
  a) Criar automaticamente um rascunho novo?
  b) Ver lista de rascunhos existentes daquele funcionário?
  c) Ambos?

### 5. Arquivos Relevantes
Quais arquivos do sistema original devo consultar para entender:
- Estrutura do S-2501
- Tabelas do banco de dados
- Lógica de rascunhos/processos

## O que já está funcionando
- ✅ Página de Funcionários mostra empresas → funcionários
- ✅ Botões S-2500 e S-2501 navegam para as URLs corretas
- ✅ WizardS2500 recebe `companyId` e `employeeId` da URL
- ✅ WizardS2500 preenche automaticamente dados do empregador e trabalhador
- ✅ Banner mostra empresa e funcionário no wizard

## O que preciso implementar
1. Formulário S-2501 completo
2. Sistema de rascunhos para processos
3. Lista de processos em andamento por funcionário
