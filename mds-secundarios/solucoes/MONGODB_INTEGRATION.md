# 🗄️ Integração MongoDB - Perguntas

## 1. Conexão

1. **Qual é a URI de conexão do MongoDB?**
   - Local: `mongodb://localhost:27017`?
   - Atlas (cloud): `mongodb+srv://...`?
   - Com autenticação: `mongodb://user:password@host:port/database`?

2. **Qual porta está rodando?** (padrão: 27017)

3. **Requer autenticação?**
   - Username:
   - Password:
   - AuthSource (database de autenticação):

---

## 2. Banco de Dados

4. **Qual o nome do banco de dados?**
   - Ex: `s2500_db`, `esocial_db`, etc.

5. **Já existe ou precisa criar?**

---

## 3. Collections Existentes

6. **Quais collections já existem no banco?**
   - Ex: `drafts`, `users`, `empresas`, `trabalhadores`

7. **Posso ver a estrutura de um documento de exemplo?**
   - Principalmente a collection de rascunhos/drafts S-2500

---

## 4. Estrutura dos Documentos

8. **Como é a estrutura do documento S-2500 salvo?**
   ```json
   {
     "_id": "...",
     "formData": { ... },
     "status": "draft",
     "createdAt": "...",
     // outros campos?
   }
   ```

9. **Quais campos são obrigatórios?**

10. **Há índices criados?** (para performance)

---

## 5. Ambiente

11. **O MongoDB está:**
    - [ ] Rodando localmente (mesmo PC)
    - [ ] Em outro servidor na rede
    - [ ] Na nuvem (Atlas, AWS, etc.)

12. **Como está sendo iniciado?**
    - Serviço Windows?
    - Docker?
    - Manual?

---

## 6. Outro Sistema

13. **Qual é o outro sistema que usa esse MongoDB?**
    - Nome do projeto:
    - Caminho/pasta:

14. **Posso ver o arquivo de configuração de conexão dele?**
    - Ex: `config.js`, `.env`, `database.py`

15. **Usa alguma biblioteca específica?**
    - Python: `pymongo`, `motor` (async)?
    - Node.js: `mongoose`, `mongodb`?

---

## 7. Permissões

16. **Posso criar novas collections?**
    - Para o S-2501 precisamos de: `s2500_drafts`, `s2501_events`

17. **Posso modificar documentos existentes?**

18. **Há alguma restrição de acesso?**

---

## 📋 Resumo do que Preciso

Para integrar o MongoDB ao sistema S-2500/S-2501, preciso:

| Item | Informação Necessária |
|------|----------------------|
| URI | String de conexão completa |
| Database | Nome do banco |
| Collections | Lista das existentes |
| Estrutura | Exemplo de documento S-2500 |
| Credenciais | User/Pass (se aplicável) |

---

## 🔧 Próximos Passos

Após responder essas perguntas:

1. Configurar conexão no backend Python
2. Adaptar os endpoints de draft S-2500
3. Criar collection para eventos S-2501
4. Testar integração
5. Atualizar testes FASE 7

---

**Cole as respostas abaixo ou me mostre os arquivos de configuração do outro sistema!**
