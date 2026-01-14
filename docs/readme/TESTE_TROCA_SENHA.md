# Guia de Teste - Fluxo de Troca de Senha

## Objetivo
Validar o fluxo completo de force_password_change, onde usuários são obrigados a trocar a senha no primeiro login.

## Pré-requisitos
✅ Backend rodando em http://localhost:8001
✅ Frontend rodando em http://localhost:3000
✅ Usuário de teste criado: `admin_test` com `force_password_change=True`

## Credenciais de Teste
```
Username: admin_test
Senha: senha123
Role: admin
Force Password Change: TRUE
```

## Passos do Teste

### 1. Login com Usuário que Precisa Trocar Senha

**Passos:**
1. Acesse http://localhost:3000/login
2. Digite as credenciais:
   - Username: `admin_test`
   - Password: `senha123`
3. Clique em "Login"

**Resultado Esperado:**
- Login bem-sucedido
- Token armazenado no localStorage
- `force_password_change` flag detectada
- Redirecionamento automático para página de troca de senha

**Validação:**
- [ ] Login executado sem erros
- [ ] Mensagem "Login successful!" exibida
- [ ] Redirecionamento ocorreu automaticamente
- [ ] Não houve acesso direto ao dashboard

---

### 2. Validação da Tela de Troca de Senha

**Passos:**
1. Após redirecionamento, verificar a página de troca de senha

**Resultado Esperado:**
- Tela com formulário de troca de senha exibida
- Campos:
  - Senha Atual
  - Nova Senha
  - Confirmar Nova Senha
- Mensagem informando que é obrigatório trocar a senha

**Validação:**
- [ ] Formulário exibido corretamente
- [ ] Todos os campos presentes
- [ ] Mensagem de obrigatoriedade visível
- [ ] Botão "Salvar" ou "Alterar Senha" presente

---

### 3. Tentativa de Troca com Senha Incorreta

**Passos:**
1. Preencher:
   - Senha Atual: `senhaErrada`
   - Nova Senha: `novaSenha123`
   - Confirmar Nova Senha: `novaSenha123`
2. Clicar em "Alterar Senha"

**Resultado Esperado:**
- Erro retornado do backend
- Mensagem: "Senha atual incorreta"
- Usuário permanece na tela de troca de senha

**Validação:**
- [ ] Erro exibido corretamente
- [ ] Mensagem clara sobre o problema
- [ ] Usuário não foi deslogado
- [ ] Formulário ainda acessível

---

### 4. Troca de Senha com Sucesso

**Passos:**
1. Preencher:
   - Senha Atual: `senha123`
   - Nova Senha: `NovaSenha456!`
   - Confirmar Nova Senha: `NovaSenha456!`
2. Clicar em "Alterar Senha"

**Resultado Esperado:**
- Requisição POST para `/users/me/password` bem-sucedida
- Backend atualiza `force_password_change` para `False`
- Backend atualiza a senha do usuário
- Mensagem de sucesso exibida
- `force_password_change` removida do localStorage
- Redirecionamento para dashboard ou página principal

**Validação:**
- [ ] Senha alterada com sucesso no backend
- [ ] Mensagem de sucesso clara
- [ ] Flag `force_password_change` removida
- [ ] Redirecionamento automático para dashboard
- [ ] Usuário pode acessar sistema normalmente

---

### 5. Validação de Acesso Pós-Troca

**Passos:**
1. Verificar acesso ao dashboard
2. Tentar acessar funcionalidades do sistema
3. Fazer logout
4. Fazer login novamente com a nova senha

**Resultado Esperado:**
- Dashboard acessível
- Todas as funcionalidades disponíveis conforme role (admin)
- Logout funcional
- Login com nova senha bem-sucedido
- Não há mais redirecionamento forçado para troca de senha

**Validação:**
- [ ] Dashboard carregado completamente
- [ ] Menu de navegação visível
- [ ] Acesso a "Admin Users", "Settings", etc.
- [ ] Logout executado
- [ ] Login com `NovaSenha456!` bem-sucedido
- [ ] Não há flag `force_password_change` no token
- [ ] Acesso direto ao sistema sem redirecionamento

---

### 6. Teste de Segurança - Tentativa de Bypass

**Passos:**
1. Fazer login com `admin_test` e senha antiga (resetar se necessário)
2. Após login, tentar acessar diretamente:
   - http://localhost:3000/
   - http://localhost:3000/settings
   - http://localhost:3000/admin-users

**Resultado Esperado:**
- Sistema detecta `force_password_change=true` no localStorage
- Redirecionamento automático para `/change-password`
- Não é possível acessar outras páginas até trocar senha

**Validação:**
- [ ] Tentativa de acesso a `/` redirecionou
- [ ] Tentativa de acesso a `/settings` redirecionou
- [ ] Tentativa de acesso a `/admin-users` redirecionou
- [ ] Única página acessível é `/change-password`

---

## Endpoint Backend - Verificação Manual

### Verificar flag no banco de dados

**Antes da troca:**
```bash
cd python-backend
py -c "from database import SessionLocal; from models import User; db = SessionLocal(); user = db.query(User).filter(User.username == 'admin_test').first(); print(f'Force Password Change: {user.force_password_change}'); db.close()"
```

**Esperado:** `Force Password Change: True`

**Depois da troca:**
```bash
cd python-backend
py -c "from database import SessionLocal; from models import User; db = SessionLocal(); user = db.query(User).filter(User.username == 'admin_test').first(); print(f'Force Password Change: {user.force_password_change}'); db.close()"
```

**Esperado:** `Force Password Change: False`

---

## Endpoint API - Teste Manual com cURL

### 1. Login
```bash
curl -X POST "http://localhost:8001/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin_test&password=senha123"
```

**Resposta esperada:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "force_password_change": true
}
```

### 2. Alterar Senha
```bash
curl -X POST "http://localhost:8001/users/me/password" \
  -H "Authorization: Bearer <TOKEN_AQUI>" \
  -H "Content-Type": application/json" \
  -d '{"current_password":"senha123","new_password":"NovaSenha456!"}'
```

**Resposta esperada:**
```json
{
  "message": "Password updated successfully"
}
```

### 3. Login com Nova Senha
```bash
curl -X POST "http://localhost:8001/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin_test&password=NovaSenha456!"
```

**Resposta esperada:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "force_password_change": false
}
```

---

## Checklist Final

### Funcionalidades Validadas
- [ ] Login detecta `force_password_change`
- [ ] Redirecionamento automático para troca de senha
- [ ] Validação de senha atual
- [ ] Atualização de senha no backend
- [ ] Flag `force_password_change` atualizada para `false`
- [ ] Remoção da flag do localStorage após troca
- [ ] Acesso liberado ao sistema após troca
- [ ] Impossível acessar outras páginas sem trocar senha
- [ ] Logout e novo login com nova senha funcionais

### Problemas Encontrados
_Descrever aqui qualquer problema encontrado durante os testes_

---

## Resetar Usuário de Teste

Se precisar resetar o usuário para novos testes:

```bash
cd python-backend
py create_test_admin.py
```

Isso vai resetar:
- Senha para: `senha123`
- `force_password_change` para: `True`
