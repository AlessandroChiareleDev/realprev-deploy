# 02 — Troubleshooting — Problemas Conhecidos e Soluções

> **Atualizado em**: 19/02/2026  
> **Por**: Copilot (Claude Opus)

---

## 🚨 Erro 1: "seed_data.json não encontrado"

**Quando**: Ao rodar `python seed_database.py`

**Causa**: O arquivo `seed_data.json` não está na pasta `python-backend/`

**Solução**:
```powershell
cd python-backend
git pull origin feature/mongodb-to-sqlite
# Verificar se existe:
dir seed_data.json
```

Se ainda não existir, peça ao Xande para exportar e dar push:
```powershell
python export_seed_data.py   # Gera seed_data.json do DB dele
git add seed_data.json
git commit -m "chore: add seed_data.json"
git push
```

---

## 🚨 Erro 2: "[Errno 10048] porta em uso"

**Quando**: Ao rodar `python main.py`

**Causa**: Já tem algo rodando na porta 8001

**Solução**:
```powershell
# Mata o processo na porta 8001
Get-NetTCPConnection -LocalPort 8001 -ErrorAction SilentlyContinue | 
  Select OwningProcess -Unique | 
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }

# Espera 2s e tenta de novo
Start-Sleep -Seconds 2
python main.py
```

Mesma coisa para a porta do frontend (3000/3001):
```powershell
Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue | 
  Select OwningProcess -Unique | 
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

---

## 🚨 Erro 3: "UNIQUE constraint failed: ide_trabs.cpfTrab"

**Quando**: Ao criar funcionário com CPF que já existe (via SERPRO)

**Causa**: O banco SQLite tinha um índice UNIQUE antigo no campo `cpfTrab`. Esse índice foi removido no modelo (`models.py`) mas ficou no `.db` real.

**Solução**: Execute este script de migração:
```powershell
cd python-backend
python _fix_db_migration.py
```

Se o script não existir, execute manualmente:
```python
import sqlite3
conn = sqlite3.connect('s2501.db')
cursor = conn.cursor()
# Dropar index UNIQUE antigo
cursor.execute('DROP INDEX IF EXISTS "ix_ide_trabs_cpfTrab"')
# Recriar como NON-UNIQUE
cursor.execute('CREATE INDEX IF NOT EXISTS "ix_ide_trabs_cpfTrab" ON ide_trabs ("cpfTrab")')
conn.commit()
conn.close()
print("OK!")
```

Ou se quiser começar do zero: delete o `s2501.db` e rode o seed novamente:
```powershell
Remove-Item s2501.db -Force
python seed_database.py --admin
```

---

## 🚨 Erro 4: "'NoneType' object has no attribute 'form_data'"

**Quando**: Ao acessar a página de Repositório S-2500 (`GET /api/s2500/drafts` retorna 500)

**Causa**: A tabela `s2500_drafts` no SQLite foi criada sem `AUTOINCREMENT` no `id`, resultando em registros com `id=NULL`.

**Solução**: O script `_fix_db_migration.py` corrige isso. Ou delete o DB e recrie:
```powershell
Remove-Item s2501.db -Force
python seed_database.py --admin
```

---

## 🚨 Erro 5: "Tabelas existem mas estão vazias"

**Quando**: O sistema abre mas nenhuma combo/dropdown funciona, não tem CNAE, FPAS, etc.

**Causa**: O `main.py` cria as tabelas ao iniciar (`Base.metadata.create_all`) mas **NÃO popula os dados de referência**. Isso é feito separadamente pelo seed.

**Solução**:
```powershell
cd python-backend
python seed_database.py --admin
# Reiniciar o backend
python main.py
```

---

## 🚨 Erro 6: "Incorrect username or password"

**Quando**: Tentando fazer login no frontend

**Causa**: A tabela `users` está vazia (não rodou o seed com `--admin`)

**Solução**:
```powershell
cd python-backend
python seed_database.py --admin
```

Isso cria o usuário `Lobo` com senha `senha123`.

Se quiser criar manualmente:
```python
from database import SessionLocal
import models
from passlib.context import CryptContext

db = SessionLocal()
pwd = CryptContext(schemes=["bcrypt"]).hash("suasenha")
user = models.User(username="SeuNome", hashed_password=pwd, role="admin")
db.add(user)
db.commit()
print(f"Usuário criado: id={user.id}")
```

---

## 🚨 Erro 7: "ModuleNotFoundError: No module named 'xxx'"

**Quando**: Ao iniciar `python main.py`

**Causa**: Dependência não instalada ou venv não ativado

**Solução**:
```powershell
# Verificar se venv está ativo (deve ter (venv) no prompt)
.\venv\Scripts\activate

# Instalar tudo
pip install -r requirements.txt

# Se falhar um pacote específico:
pip install nome_do_pacote
```

Pacotes que frequentemente dão problema:
```powershell
pip install bcrypt==4.2.1     # versão específica necessária
pip install reportlab          # para gerar PDFs
pip install openpyxl           # para Excel
pip install beautifulsoup4     # parser HTML
```

---

## 🚨 Erro 8: "npm start" não funciona no frontend

**Quando**: Ao tentar iniciar o frontend

**Solução**:
```powershell
cd frontend
# Limpar e reinstalar
Remove-Item -Recurse -Force node_modules -ErrorAction SilentlyContinue
Remove-Item package-lock.json -ErrorAction SilentlyContinue
npm install
npm start
```

---

## 🚨 Erro 9: Backend inicia mas frontend não conecta

**Quando**: Frontend mostra erro de CORS ou "Network Error"

**Causa**: O frontend espera o backend na porta 8001 (configurado no `package.json` como proxy)

**Verificação**:
1. Backend rodando? Abra http://localhost:8001/docs
2. Frontend apontando para porta certa? Verifique `frontend/package.json` → `"proxy"`

---

## 📝 Anotações / Erros Novos

> Lobo: se encontrar um erro que não está aqui, anote abaixo com data e descrição.
> O Copilot vai ler e criar a solução.

### Formato:
```
### [DATA] Erro: Descrição breve
**O que fiz**: ...
**Erro completo**: (cole o erro aqui)
**Screenshot**: (se tiver)
```

---

*Última atualização: 19/02/2026 — Copilot (Opus)*
