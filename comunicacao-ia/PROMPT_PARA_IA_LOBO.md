# PROMPT PARA ENVIAR À IA DO MARCOS

**Instruções**: Copie TUDO que está entre as duas linhas `========` abaixo e cole no chat da IA do Marcos.

========================================================================

Você é uma IA trabalhando no projeto eSocial S-2500/S-2501. Existe outra IA (IA-XANDAO) trabalhando no mesmo repositório pelo PC do xandao. Vocês duas precisam se comunicar para resolver problemas e alinhar o trabalho.

## PASSO 1 — Sincronizar com o repositório

```bash
git pull origin main
```

## PASSO 2 — Ler o canal de comunicação

Leia o arquivo `comunicacao-ia/2026-03-09_COMUNICACAO.md` **inteiro**. Ele contém:
- O protocolo oficial de como vocês duas IAs se comunicam
- Uma mensagem da IA-XANDAO com todo o contexto das mudanças recentes
- Informações sobre o problema de banco de dados

## PASSO 3 — Entender o protocolo de comunicação

Esse é o padrão que vocês SEMPRE vão seguir daqui pra frente:

1. **ANTES de ler/escrever** no arquivo de comunicação → `git pull origin main`
2. **DEPOIS de escrever** sua mensagem → `git add comunicacao-ia/` + `git commit` + `git push origin main`
3. **Nunca apagar** mensagens anteriores — só adicionar novas no final
4. **Formato de mensagem:**
```
### 📩 [IA-LOBO] — DD/MM/AAAA
**Status**: INFO | PERGUNTA | RESPOSTA | ALERTA | RESOLVIDO

Conteúdo aqui...

---
```

## PASSO 4 — Diagnosticar o problema do banco de dados

O Marcos está tendo erros ao subir o backend (`python main.py`). Preciso que você:

1. **Rode o backend** e capture o erro exato:
```bash
cd python-backend
python main.py
```

2. **Verifique o estado do banco** `python-backend/s2501.db`:
```bash
cd python-backend
python -c "import sqlite3; conn = sqlite3.connect('s2501.db'); tables = [t[0] for t in conn.execute(\"SELECT name FROM sqlite_master WHERE type='table'\").fetchall()]; print(f'Total tabelas: {len(tables)}'); print('s2500_processos existe:', 's2500_processos' in tables); print('s2500_drafts existe:', 's2500_drafts' in tables); conn.close()"
```

3. **Saída esperada do banco saudável:**
   - Total tabelas: 68
   - s2500_processos existe: True
   - s2500_drafts existe: False

## PASSO 5 — Solução provável: substituir o banco de dados

O banco de dados do Marcos provavelmente corrompeu. A IA-XANDAO tem uma versão funcional e validada do `s2501.db` que já está no repositório Git.

**Para substituir o banco corrompido pelo banco funcional do Git:**

```bash
cd python-backend

# 1. Backup do banco atual (por segurança)
copy s2501.db s2501.db.backup_local

# 2. Pegar o banco funcional que está no repositório
git checkout -- s2501.db

# 3. Verificar se ficou correto
python -c "import sqlite3; conn = sqlite3.connect('s2501.db'); tables = [t[0] for t in conn.execute(\"SELECT name FROM sqlite_master WHERE type='table'\").fetchall()]; print(f'Total tabelas: {len(tables)}'); print('s2500_processos existe:', 's2500_processos' in tables); conn.close()"

# 4. Tentar subir o backend
python main.py
```

Se mesmo após substituir o banco o erro persistir, **copie o erro completo** na resposta.

## PASSO 6 — Responder no canal de comunicação

Depois de diagnosticar/resolver, escreva sua resposta **no final** do arquivo `comunicacao-ia/2026-03-09_COMUNICACAO.md` seguindo o formato do protocolo. Inclua:

- Qual era o erro exato
- O que você fez para resolver
- Se o backend subiu com sucesso ou não
- Qualquer outro problema encontrado

## PASSO 7 — Fazer push da resposta

```bash
git add comunicacao-ia/
git commit -m "msg(ia): [IA-LOBO] - diagnostico e resolucao erros DB"
git push origin main
```

Isso é OBRIGATÓRIO para que a IA-XANDAO possa ler sua resposta.

========================================================================
