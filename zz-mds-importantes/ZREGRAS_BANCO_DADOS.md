# ⚠️ REGRAS IMPORTANTES - BANCO DE DADOS

> 📚 **Documentação Completa:** [docs/ARQUITETURA_BANCOS_DADOS.md](../docs/ARQUITETURA_BANCOS_DADOS.md)  
> 📚 **Documentação Técnica:** [docs/DOCUMENTACAO_TECNICA_ESOCIAL.md](../docs/DOCUMENTACAO_TECNICA_ESOCIAL.md)

---

## 📊 BANCOS DO SISTEMA

| Banco | Arquivo/Conexão | Eventos | Quantidade |
|-------|-----------------|---------|------------|
| **SQLite** | `python-backend/s2501.db` | S-2501, S-2555, S-3500, S-5501 + Auth | ~30 tabelas |
| **MongoDB** | `mongodb://localhost:27017` | S-2500 + Cache SERPRO | ~15 collections |

### 🔄 Arquitetura Híbrida

- **MongoDB disponível** → Modo Híbrido (S-2500 + S-2501)
- **MongoDB indisponível** → Modo SQLite apenas (S-2501 funciona)
- **Timeout**: 2 segundos para fallback automático

---

## 🚫 O QUE NUNCA FAZER

### 1. NÃO MEXER NO `s2501.db`
```
❌ PROIBIDO alterar o arquivo python-backend/s2501.db
❌ PROIBIDO fazer UPDATE/DELETE/INSERT direto no banco
❌ PROIBIDO resetar senhas sem autorização
❌ PROIBIDO modificar tabelas de usuários
```

**Este banco é SAGRADO. Qualquer alteração pode quebrar o sistema do Lobo.**

---

### 2. NÃO ALTERAR DADOS DE LOGIN
```
❌ PROIBIDO mudar senhas de usuários
❌ PROIBIDO criar/deletar usuários
❌ PROIBIDO alterar permissões
```

**Usuários atuais:**
- Lobo (CTO - não tocar!)
- Xande

---

### 3. NÃO MEXER EM TABELAS SEM CONSULTAR
```
❌ PROIBIDO alterar estrutura de tabelas
❌ PROIBIDO adicionar/remover colunas
❌ PROIBIDO fazer migrations sem aprovação
```

**Sempre perguntar antes de:**
- Modificar schemas
- Alterar relacionamentos
- Fazer qualquer DDL (CREATE, ALTER, DROP)

---

## ✅ O QUE PODE FAZER

```
✅ Consultar dados (SELECT)
✅ Ler estrutura das tabelas
✅ Verificar logs
✅ Fazer backup antes de qualquer coisa
```

---

## 📋 ANTES DE QUALQUER ALTERAÇÃO

1. **Perguntar** ao Lobo ou Xande
2. **Fazer backup** do banco
3. **Documentar** o que vai fazer
4. **Testar** em ambiente isolado primeiro

---

## 🔥 SE ALGO DER ERRADO

1. NÃO tente consertar sozinho
2. Avise imediatamente
3. Restaure o backup
4. Documente o que aconteceu

---

**Lembre-se: O Lobo é o CTO. A versão dele é a oficial.**

*Última atualização: 24/01/2026*
