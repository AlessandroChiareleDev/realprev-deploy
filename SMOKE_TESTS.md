# Smoke Tests - Sistema S2501

## Usuários de Teste Criados

| Username | Password | Role | Permissões |
|----------|----------|------|------------|
| admin_test | admin123 | admin | Todas (CRUD completo, Admin Users, Settings, Logs) |
| operador_test | operador123 | operador | Criar, Editar, Calcular (sem Delete) |
| consulta_test | consulta123 | consulta | Somente Leitura (View, Calculate Preview) |
| user_test | user123 | user | Básico (View próprios dados) |

---

## Teste 1: Login por Diferentes Perfis

### 1.1 Login como Admin
**URL:** http://localhost:3000/login

**Passos:**
1. Username: `admin_test`
2. Password: `admin123`
3. Clicar em "Login"

**Validações:**
- [ ] Login bem-sucedido
- [ ] Redirecionamento para dashboard
- [ ] Menu lateral exibe: S2501, Configurações, Admin Users, Logs, Repo WebService
- [ ] Botões de ação visíveis: Incluir, Excluir, Consultar, Calcular
- [ ] Botão de fullscreen visível no header
- [ ] Nome do usuário "admin_test" visível
- [ ] Logout disponível

---

### 1.2 Login como Operador
**Passos:**
1. Fazer logout
2. Username: `operador_test`
3. Password: `operador123`
4. Login

**Validações:**
- [ ] Login bem-sucedido
- [ ] Menu lateral: S2501, Configurações, Repo WebService (SEM Admin Users e Logs)
- [ ] Botões visíveis: Incluir, Consultar, Calcular
- [ ] Botão Excluir **OCULTO ou DESABILITADO**
- [ ] Não há acesso a /admin-users
- [ ] Não há acesso a /logs

---

### 1.3 Login como Consulta
**Passos:**
1. Fazer logout
2. Username: `consulta_test`
3. Password: `consulta123`
4. Login

**Validações:**
- [ ] Login bem-sucedido
- [ ] Menu lateral: S2501, Repo WebService (SEM Configurações, Admin, Logs)
- [ ] Botões visíveis: Consultar, Calcular (preview)
- [ ] Botões Incluir e Excluir **OCULTOS**
- [ ] Campos do formulário em modo read-only ou disabled
- [ ] Tentativa de salvar deve ser bloqueada

---

### 1.4 Login como User
**Passos:**
1. Fazer logout
2. Username: `user_test`
3. Password: `user123`
4. Login

**Validações:**
- [ ] Login bem-sucedido
- [ ] Menu lateral: S2501 apenas
- [ ] Acesso limitado
- [ ] Somente visualização de dados próprios

---

## Teste 2: Funcionalidade Configurações

**Login como:** `admin_test` ou `operador_test`

### 2.1 Carregar Configurações
**Passos:**
1. Clicar em "Configurações" no menu
2. Inserir CPF válido (ex: 123.456.789-00)
3. Clicar em "Consultar"

**Validações:**
- [ ] Formulário carrega dados da tabela `evtcontproc`
- [ ] Campos preenchidos corretamente
- [ ] Select de CNAE populado
- [ ] Select de FPAS populado

---

### 2.2 Salvar Configurações
**Passos:**
1. Modificar algum campo (ex: Nome do Trabalhador)
2. Clicar em "Salvar"

**Validações:**
- [ ] Requisição PUT bem-sucedida
- [ ] Mensagem de sucesso exibida
- [ ] Dados persistidos no banco
- [ ] Recarregar mostra dados atualizados

---

### 2.3 RBAC Mode (Admin apenas)
**Login como:** `admin_test`

**Passos:**
1. Ir em Configurações
2. Localizar seção "Modo RBAC"
3. Alternar entre "Strict" e "Flexible"
4. Salvar preferência

**Validações:**
- [ ] Mudança salva no localStorage
- [ ] Mensagem de confirmação
- [ ] Ao recarregar, modo persiste

---

## Teste 3: Cálculos

**Login como:** `operador_test` ou `admin_test`

### 3.1 Calcular Tributos
**Passos:**
1. Na tela S2501, inserir CPF
2. Preencher dados necessários (aba Tributos)
3. Clicar em "Calcular"

**Validações:**
- [ ] Modal de cálculo abre
- [ ] Resultados exibidos em tabela
- [ ] Colunas: Competência, Base Cálculo, INSS, Ajustes, Total
- [ ] Valores calculados corretos
- [ ] Modal pode ser fechado

---

### 3.2 Cálculo Preview (Consulta)
**Login como:** `consulta_test`

**Passos:**
1. Inserir CPF
2. Tentar clicar em "Calcular" (se visível)

**Validações:**
- [ ] Botão "Calcular" visível mas com funcionalidade limitada
- [ ] Não permite salvar cálculos
- [ ] Somente preview/visualização

---

## Teste 4: Parcelamento

**Login como:** `admin_test`

### 4.1 Testar Funcionalidade de Parcelamento
**Passos:**
1. Após cálculo, verificar se há opção de parcelamento
2. Selecionar número de parcelas
3. Calcular parcelamento

**Validações:**
- [ ] Opção de parcelamento disponível
- [ ] Número de parcelas ajustável
- [ ] Valores de parcelas calculados
- [ ] Total conferido

---

## Teste 5: Consultas

### 5.1 Consultar por CPF
**Passos:**
1. Inserir CPF: 123.456.789-00
2. Clicar em "Consultar"

**Validações:**
- [ ] Dados carregados se existirem
- [ ] Mensagem adequada se CPF não encontrado
- [ ] Formulário limpo antes de carregar novos dados

---

### 5.2 Limpar Formulário
**Passos:**
1. Após consulta, clicar em botão "Limpar" (se disponível)

**Validações:**
- [ ] Todos os campos resetados
- [ ] Estado `isEditing` = false
- [ ] CPF limpo
- [ ] Pronto para nova entrada

---

## Teste 6: Comportamento dos Selects

### 6.1 Select de CNAE
**Passos:**
1. Clicar no select de CNAE
2. Digitar para filtrar
3. Selecionar uma opção

**Validações:**
- [ ] Dropdown abre corretamente
- [ ] Filtro funciona (busca)
- [ ] Seleção atualiza o campo
- [ ] Valor persiste após salvar

---

### 6.2 Select de FPAS
**Passos:**
1. Clicar no select de FPAS
2. Selecionar uma opção

**Validações:**
- [ ] Opções carregadas do backend
- [ ] Descrição completa visível
- [ ] Valor correto salvo

---

### 6.3 Select de Tipo Dependente
**Passos:**
1. Na aba de Dependentes, adicionar dependente
2. Abrir select "Tipo Dependente"
3. Selecionar tipo

**Validações:**
- [ ] Tipos carregados
- [ ] Descrição legível
- [ ] Seleção funcional

---

## Teste 7: Navegação entre Abas

**Passos:**
1. Verificar abas disponíveis
2. Clicar em cada aba
3. Usar botões "Anterior" e "Próximo"

**Validações:**
- [ ] Todas as abas acessíveis
- [ ] Botão "Anterior" desabilitado na primeira aba
- [ ] Botão "Próximo" desabilitado na última aba
- [ ] Navegação sequencial funcional
- [ ] Estado dos campos preservado ao trocar abas

---

## Teste 8: CRUD de Dados

### 8.1 Criar (Admin/Operador)
**Passos:**
1. Clicar em "Incluir"
2. Preencher CPF e dados
3. Salvar

**Validações:**
- [ ] Formulário habilitado para edição
- [ ] POST bem-sucedido
- [ ] Registro criado no banco
- [ ] Mensagem de sucesso

---

### 8.2 Editar (Admin/Operador)
**Passos:**
1. Consultar registro existente
2. Modificar campo
3. Salvar

**Validations:**
- [ ] PUT executado
- [ ] Dados atualizados
- [ ] Confirmação exibida

---

### 8.3 Excluir (Admin apenas)
**Login como:** `admin_test`

**Passos:**
1. Consultar registro
2. Clicar em "Excluir"
3. Confirmar exclusão

**Validações:**
- [ ] Modal de confirmação aparece
- [ ] DELETE executado
- [ ] Registro removido
- [ ] Formulário limpo
- [ ] `setIsEditing(true)` para permitir novo cadastro

---

### 8.4 Excluir Bloqueado (Operador)
**Login como:** `operador_test`

**Passos:**
1. Consultar registro
2. Verificar botão "Excluir"

**Validações:**
- [ ] Botão "Excluir" não visível OU desabilitado
- [ ] Tentativa de DELETE via API retorna 403
- [ ] Sistema respeita RBAC

---

## Teste 9: Admin Users (Admin apenas)

**Login como:** `admin_test`

### 9.1 Criar Usuário
**Passos:**
1. Ir para "Admin Users"
2. Preencher username, password, role
3. Submeter formulário

**Validações:**
- [ ] POST para `/users` bem-sucedido
- [ ] Novo usuário criado
- [ ] Mensagem de confirmação
- [ ] Possível definir `force_password_change`

---

## Teste 10: Auditoria de Logs (Admin apenas)

**Login como:** `admin_test`

### 10.1 Consultar Logs
**Passos:**
1. Ir para "Logs"
2. Filtrar por usuário ou data
3. Clicar em "Buscar"

**Validações:**
- [ ] Tabela de logs exibida
- [ ] Colunas: ID, Username, Action, Description, Timestamp
- [ ] Filtros funcionais
- [ ] Dados corretos

---

### 10.2 Limpar Logs Antigos
**Passos:**
1. Inserir data limite
2. Clicar em "Limpar Logs Antigos"
3. Confirmar ação

**Validações:**
- [ ] Modal de confirmação
- [ ] DELETE para `/user-logs/` executado
- [ ] Logs antigos removidos
- [ ] Logs recentes preservados

---

## Teste 11: Repositório WebService

### 11.1 Listar Registros
**Passos:**
1. Ir para "Repo WebService"
2. Visualizar tabela

**Validações:**
- [ ] Registros carregados
- [ ] Colunas completas
- [ ] Paginação/scroll funcional

---

### 11.2 Filtrar por CPF
**Passos:**
1. Inserir CPF no filtro
2. Clicar em "Filtrar"

**Validações:**
- [ ] Requisição GET com query param
- [ ] Resultados filtrados
- [ ] Botão "Limpar Filtro" funcional

---

### 11.3 Adicionar Registro
**Passos:**
1. Clicar em "+ Novo Registro"
2. Preencher modal
3. Salvar

**Validações:**
- [ ] Modal abre
- [ ] POST bem-sucedido
- [ ] Registro aparece na tabela

---

### 11.4 Editar Registro
**Passos:**
1. Clicar em "Editar" em um registro
2. Modificar dados
3. Salvar

**Validações:**
- [ ] Modal pré-preenchido
- [ ] PUT executado
- [ ] Dados atualizados na tabela

---

### 11.5 Excluir Registro
**Passos:**
1. Clicar em "Excluir"
2. Confirmar

**Validações:**
- [ ] DELETE bem-sucedido
- [ ] Registro removido da lista

---

## Teste 12: Modo Fullscreen

**Passos:**
1. Clicar no botão de fullscreen (⛶)
2. Observar comportamento
3. Pressionar ESC para sair

**Validações:**
- [ ] Aplicação entra em fullscreen
- [ ] Interface responsiva
- [ ] ESC sai do fullscreen
- [ ] Botão toggle funcional

---

## Teste 13: Responsividade Mobile

**Passos:**
1. Redimensionar navegador para 375px de largura
2. Testar funcionalidades

**Validações:**
- [ ] Menu lateral colapsa ou vira hamburguer
- [ ] Botões empilhados verticalmente
- [ ] Formulários responsivos
- [ ] Tabelas com scroll horizontal
- [ ] Texto legível

---

## Resumo de Testes

### Matriz de Permissões RBAC

| Funcionalidade | admin | operador | consulta | user |
|----------------|-------|----------|----------|------|
| View S2501 | ✅ | ✅ | ✅ | ✅ |
| Create | ✅ | ✅ | ❌ | ❌ |
| Edit | ✅ | ✅ | ❌ | ❌ |
| Delete | ✅ | ❌ | ❌ | ❌ |
| Calculate | ✅ | ✅ | ✅ (preview) | ❌ |
| Admin Users | ✅ | ❌ | ❌ | ❌ |
| Settings | ✅ | ✅ | ❌ | ❌ |
| Logs | ✅ | ❌ | ❌ | ❌ |
| Repo WebService | ✅ | ✅ | ✅ | ❌ |

---

## Checklist Final

- [ ] Todos os 4 perfis testados
- [ ] CRUD completo validado
- [ ] Cálculos funcionando
- [ ] Selects populados corretamente
- [ ] Navegação entre abas OK
- [ ] RBAC respeitado em todas as telas
- [ ] Fullscreen funcional
- [ ] Logs de auditoria gravados
- [ ] Responsividade validada

**Data do Teste:** ___/___/____  
**Testador:** _________________  
**Versão:** 1.0
