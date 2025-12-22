# Sistema de Controle de Acesso (RBAC)

## Perfis de Usuário

O sistema possui 4 perfis de usuário com diferentes níveis de permissão:

### 1. **Admin** (Administrador)
- ✅ Salvar/Criar registros
- ✅ Editar registros
- ✅ Consultar registros
- ✅ Excluir registros
- ✅ Realizar cálculos
- ✅ Acessar Configurações
- ✅ Administrar usuários
- ✅ Visualizar e limpar logs de auditoria

### 2. **Operador**
- ✅ Salvar/Criar registros
- ✅ Editar registros
- ✅ Consultar registros
- ❌ Excluir registros
- ✅ Realizar cálculos
- ❌ Acessar Configurações
- ❌ Administrar usuários
- ❌ Visualizar logs de auditoria

### 3. **Consulta**
- ❌ Salvar/Criar registros
- ❌ Editar registros
- ✅ Consultar registros
- ❌ Excluir registros
- ❌ Realizar cálculos
- ❌ Acessar Configurações
- ❌ Administrar usuários
- ❌ Visualizar logs de auditoria

### 4. **User** (Usuário Padrão)
- ✅ Salvar/Criar registros
- ✅ Editar registros
- ✅ Consultar registros
- ❌ Excluir registros
- ✅ Realizar cálculos
- ❌ Acessar Configurações
- ❌ Administrar usuários
- ❌ Visualizar logs de auditoria

## Modos de Operação

### Modo Estrito (RBAC Strict = true)
- As permissões são aplicadas rigidamente conforme a política definida
- Usuários só podem executar ações permitidas para seu perfil
- **Configuração padrão do sistema**

### Modo Flexível (RBAC Strict = false)
- Maioria das ações são permitidas para todos os perfis
- Apenas exclusão permanece restrita (somente admin)
- Configurações e Admin permanecem restritas conforme perfil
- Útil para ambientes de desenvolvimento ou treinamento

## Configuração

### Frontend

As permissões são configuráveis através da página **Configurações** (disponível apenas para admin):

1. **Habilitar/Desabilitar RBAC Estrito**
   - Controla se as políticas são aplicadas rigorosamente

2. **Política por Perfil**
   - Permite customizar permissões individuais para cada perfil
   - As alterações são armazenadas no localStorage do navegador

### Backend

Os perfis são definidos no arquivo `python-backend/models.py`:

```python
class RoleEnum(enum.Enum):
    admin = "admin"
    operador = "operador"
    consulta = "consulta"
    user = "user"
```

As rotas protegidas usam o decorator `get_current_user_with_role()`:

```python
@app.post("/users", response_model=schemas.User)
def create_user_with_role(
    current_user: models.User = Depends(get_current_user_with_role([models.RoleEnum.admin]))
):
    # Apenas administradores podem criar usuários
    ...
```

## Estrutura de Arquivos

### Frontend
- `src/utils/rbac.js` - Módulo centralizado de RBAC
- `src/components/Settings.js` - Interface de configuração RBAC
- `src/App.js` - Proteção de rotas com PolicyRoute
- `src/MainForm.js` - Controle de botões e ações no formulário
- `src/components/DashboardLayout.js` - Controle de itens do menu lateral

### Backend
- `python-backend/models.py` - Definição de roles (RoleEnum)
- `python-backend/main.py` - Proteção de endpoints

## Logs de Auditoria

Todas as ações importantes são registradas na tabela `user_logs`:

- Login de usuários
- Criação/Atualização de registros
- Exclusão de dados
- Execução de cálculos
- Limpeza de logs

Os logs incluem:
- Usuário que executou a ação
- Data e hora (timestamp)
- Tipo de ação
- Descrição detalhada

**Apenas administradores** podem visualizar e limpar os logs através da página **Logs de Auditoria**.

## Boas Práticas

1. **Use o modo estrito em produção** para garantir segurança adequada
2. **Revise periodicamente os logs** para identificar atividades suspeitas
3. **Crie usuários com o perfil mínimo necessário** (princípio do menor privilégio)
4. **Documente mudanças na política RBAC** quando customizar permissões
5. **Teste as permissões** após criar novos usuários ou alterar perfis

## Fluxo de Autenticação

1. Usuário faz login em `/login`
2. Backend valida credenciais e retorna JWT token
3. Token contém role do usuário codificado
4. Frontend decodifica token e armazena role
5. Componentes checam permissões antes de renderizar/executar ações
6. Backend valida permissões em cada requisição

## Alteração de Senha

Usuários com `force_password_change = true` são redirecionados automaticamente para `/change-password` após login.

Após alterar a senha com sucesso:
- Flag `force_password_change` é removida
- Usuário é redirecionado para a tela principal
- Pode usar o sistema normalmente
