# ⚠️ POSSÍVEIS PROBLEMAS: Migração Sem Docker

**Data:** 2026-01-26  
**Autor:** Copilot + Xandao  
**Referência:** MIGRACAO_SEM_DOCKER.md

---

## 🎯 OBJETIVO DESTE DOCUMENTO

Listar TODOS os possíveis problemas que podem ocorrer durante e após a remoção do Docker, com soluções prontas para cada um.

---

## 📋 ÍNDICE DE PROBLEMAS

1. [MongoDB não conecta](#1-mongodb-não-conecta)
2. [Porta já em uso](#2-porta-já-em-uso)
3. [Dados não aparecem após migração](#3-dados-não-aparecem-após-migração)
4. [Erro de módulo Python não encontrado](#4-erro-de-módulo-python-não-encontrado)
5. [Frontend não conecta no backend](#5-frontend-não-conecta-no-backend)
6. [SQLite locked/corrompido](#6-sqlite-lockedcorrompido)
7. [Variáveis de ambiente não carregam](#7-variáveis-de-ambiente-não-carregam)
8. [SERPRO não funciona](#8-serpro-não-funciona)
9. [Certificados digitais não funcionam](#9-certificados-digitais-não-funcionam)
10. [Testes E2E falham](#10-testes-e2e-falham)
11. [Hot reload não funciona](#11-hot-reload-não-funciona)
12. [Permissões de arquivo Windows](#12-permissões-de-arquivo-windows)
13. [Outro dev (Lobo) não consegue rodar](#13-outro-dev-lobo-não-consegue-rodar)
14. [MongoDB usa muita RAM](#14-mongodb-usa-muita-ram)
15. [Conflitos Git após migração](#15-conflitos-git-após-migração)

---

## 1. MONGODB NÃO CONECTA

### Sintomas:
```
pymongo.errors.ServerSelectionTimeoutError: localhost:27017
Connection refused
```

### Causas Possíveis:
- Serviço MongoDB não está rodando
- MongoDB não instalado corretamente
- Firewall bloqueando porta 27017

### Soluções:

#### A) Verificar serviço:
```powershell
Get-Service MongoDB
# Se não existir ou parado:
Start-Service MongoDB
```

#### B) Iniciar MongoDB manualmente:
```powershell
# Se não instalou como serviço
mongod --dbpath C:\data\db
```

#### C) Verificar porta:
```powershell
netstat -ano | Select-String ":27017"
# Deve mostrar LISTENING
```

#### D) Reinstalar MongoDB:
1. Desinstalar pelo Painel de Controle
2. Deletar `C:\data\db` e `C:\Program Files\MongoDB`
3. Reinstalar marcando "Install as Service"

---

## 2. PORTA JÁ EM USO

### Sintomas:
```
ERROR: Port 8001 is already in use
ERROR: Port 3000 is already in use
```

### Causas:
- Outro processo usando a porta
- Container Docker ainda rodando
- Instância anterior não fechou

### Soluções:

#### A) Descobrir quem está usando:
```powershell
# Porta 8001 (backend)
netstat -ano | Select-String ":8001"
# Pegar o PID (última coluna)
Get-Process -Id <PID>
Stop-Process -Id <PID> -Force

# Porta 3000 (frontend)
netstat -ano | Select-String ":3000"
Get-Process -Id <PID>
Stop-Process -Id <PID> -Force
```

#### B) Matar todos Node/Python:
```powershell
Get-Process -Name "node" | Stop-Process -Force
Get-Process -Name "python" | Stop-Process -Force
```

#### C) Verificar Docker:
```powershell
docker ps
# Se containers rodando:
docker-compose down
```

---

## 3. DADOS NÃO APARECEM APÓS MIGRAÇÃO

### Sintomas:
- Lista de empresas vazia
- Drafts S-2500 não aparecem
- Usuários não existem

### Causas:
- Backup não foi restaurado
- Restaurou no database errado
- MongoDB local está vazio

### Soluções:

#### A) Verificar dados no MongoDB:
```powershell
mongosh esocial_system --eval "db.s2500_drafts.countDocuments({})"
# Deve mostrar número > 0 se tinha drafts

mongosh esocial_system --eval "db.getCollectionNames()"
# Deve listar: s2500_drafts, certified_companies, etc.
```

#### B) Refazer importação:
```powershell
# Se backup existe:
mongorestore C:\Users\NITRO\Documents\GitHub\Projeto\backups\mongodb_backup\backup

# Se backup não existe, exportar do Docker novamente:
docker start realizandoprev-mongodb
docker exec realizandoprev-mongodb mongodump --out /backup
docker cp realizandoprev-mongodb:/backup ./backup_emergencia
mongorestore ./backup_emergencia
```

#### C) Verificar SQLite (usuários):
```powershell
# Usuários estão no SQLite, não MongoDB
sqlite3 python-backend\s2501.db "SELECT username FROM users;"
```

---

## 4. ERRO DE MÓDULO PYTHON NÃO ENCONTRADO

### Sintomas:
```
ModuleNotFoundError: No module named 'fastapi'
ModuleNotFoundError: No module named 'pymongo'
```

### Causas:
- venv não ativado
- Dependências não instaladas
- Python errado no PATH

### Soluções:

#### A) Ativar venv corretamente:
```powershell
cd python-backend
.\venv\Scripts\Activate.ps1
# Prompt deve mostrar (venv) no início
```

#### B) Reinstalar dependências:
```powershell
pip install -r requirements.txt
```

#### C) Verificar Python:
```powershell
where python
# Deve apontar para venv\Scripts\python.exe quando venv ativado

python --version
# Deve ser 3.11+
```

#### D) Recriar venv:
```powershell
Remove-Item -Recurse -Force venv
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## 5. FRONTEND NÃO CONECTA NO BACKEND

### Sintomas:
```
Network Error
ERR_CONNECTION_REFUSED
CORS error
```

### Causas:
- Backend não está rodando
- URL errada no frontend
- CORS não configurado

### Soluções:

#### A) Verificar backend:
```powershell
curl http://localhost:8001/docs
# Deve retornar HTML do Swagger
```

#### B) Verificar URL no frontend:
O frontend usa `process.env.REACT_APP_API_URL || 'http://localhost:8001'`

Se precisar mudar:
```powershell
# Criar .env no frontend
echo "REACT_APP_API_URL=http://localhost:8001" > frontend\.env
```

#### C) Reiniciar frontend após mudar .env:
```powershell
# Ctrl+C no terminal do frontend
npm start
```

---

## 6. SQLITE LOCKED/CORROMPIDO

### Sintomas:
```
sqlite3.OperationalError: database is locked
sqlite3.DatabaseError: database disk image is malformed
```

### Causas:
- Múltiplos processos acessando
- Arquivo corrompido
- WAL não fechou corretamente

### Soluções:

#### A) Fechar todos os processos:
```powershell
Get-Process -Name "python" | Stop-Process -Force
```

#### B) Consolidar WAL:
```powershell
sqlite3 python-backend\s2501.db "PRAGMA wal_checkpoint(TRUNCATE);"
```

#### C) Restaurar backup:
```powershell
Copy-Item "backups\s2501_backup_pre_migracao.db" "python-backend\s2501.db" -Force
Remove-Item "python-backend\s2501.db-wal" -ErrorAction SilentlyContinue
Remove-Item "python-backend\s2501.db-shm" -ErrorAction SilentlyContinue
```

#### D) Verificar integridade:
```powershell
sqlite3 python-backend\s2501.db "PRAGMA integrity_check;"
# Deve retornar "ok"
```

---

## 7. VARIÁVEIS DE AMBIENTE NÃO CARREGAM

### Sintomas:
```
KeyError: 'MONGODB_URL'
Using default JWT secret (insecure)
```

### Causas:
- Arquivo .env não existe
- python-dotenv não instalado
- .env no lugar errado

### Soluções:

#### A) Verificar .env existe:
```powershell
Test-Path python-backend\.env
# Deve retornar True
```

#### B) Verificar conteúdo:
```powershell
Get-Content python-backend\.env
```

#### C) Instalar python-dotenv:
```powershell
pip install python-dotenv
```

#### D) Verificar se main.py carrega .env:
O arquivo já deve ter no início:
```python
from dotenv import load_dotenv
load_dotenv()
```

Se não tiver, adicionar.

---

## 8. SERPRO NÃO FUNCIONA

### Sintomas:
```
SERPRO API Error
401 Unauthorized
Connection timeout
```

### Causas:
- Credenciais erradas no .env
- Sem internet
- SERPRO fora do ar

### Soluções:

#### A) Verificar credenciais:
```powershell
Get-Content python-backend\.env | Select-String "SERPRO"
```

Credenciais corretas:
```
SERPRO_CNPJ_CONSUMER_KEY=PlqKufWLzrn6l6IfC81LrzXrJM8a
SERPRO_CNPJ_SECRET=hEbPx07VkjyNcsk8MBewUOsPPv4a
```

#### B) Testar conexão:
```powershell
curl https://gateway.apiserpro.serpro.gov.br/
```

#### C) Verificar status SERPRO:
Acessar: https://servicos.serpro.gov.br/api-cnpj/status

---

## 9. CERTIFICADOS DIGITAIS NÃO FUNCIONAM

### Sintomas:
```
Certificate error
SSL handshake failed
```

### Causas:
- Pasta certificados não existe
- Permissões de arquivo
- Certificado expirado

### Soluções:

#### A) Verificar pasta:
```powershell
Test-Path python-backend\certificados
ls python-backend\certificados
```

#### B) Verificar permissões:
```powershell
icacls python-backend\certificados
```

#### C) Copiar certificados do backup:
Se existiam no Docker, não há problema - a pasta `certificados/` já é local.

---

## 10. TESTES E2E FALHAM

### Sintomas:
```
Timeout waiting for selector
Page crashed
Connection refused
```

### Causas:
- Backend/Frontend não rodando
- Portas erradas
- Browsers não instalados

### Soluções:

#### A) Verificar sistema rodando:
```powershell
curl http://localhost:8001/health
curl http://localhost:3000
```

#### B) Atualizar playwright.config.js:
```javascript
// Verificar baseURL
use: {
  baseURL: 'http://localhost:3000',
}
```

#### C) Reinstalar browsers:
```powershell
cd e2e-tests
npx playwright install
```

---

## 11. HOT RELOAD NÃO FUNCIONA

### Sintomas:
- Mudanças no código não aparecem
- Precisa reiniciar manualmente

### Causas:
- Flag --reload não está no comando
- Antivírus bloqueando file watcher

### Soluções:

#### A) Backend - garantir --reload:
```powershell
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

#### B) Frontend - já tem por padrão com npm start

#### C) Excluir pasta do antivírus:
Adicionar `C:\Users\NITRO\Documents\GitHub\Projeto` nas exclusões do Windows Defender

---

## 12. PERMISSÕES DE ARQUIVO WINDOWS

### Sintomas:
```
Access denied
Permission denied
Cannot write to file
```

### Soluções:

#### A) Rodar PowerShell como Admin:
Clicar direito → Executar como Administrador

#### B) Tomar posse da pasta:
```powershell
takeown /f "C:\Users\NITRO\Documents\GitHub\Projeto" /r /d y
icacls "C:\Users\NITRO\Documents\GitHub\Projeto" /grant %username%:F /t
```

---

## 13. OUTRO DEV (LOBO) NÃO CONSEGUE RODAR

### Sintomas:
Lobo faz pull e sistema não roda

### Soluções:

#### A) Documentar no README.md:
Após migração, atualizar README com instruções:

```markdown
## Configuração Local (Sem Docker)

### Pré-requisitos
- Python 3.11+
- Node.js 20+
- MongoDB 7.0+

### Setup
1. Instalar MongoDB Community
2. cd python-backend && python -m venv venv
3. .\venv\Scripts\Activate.ps1
4. pip install -r requirements.txt
5. Copiar .env.example para .env
6. cd ../frontend && npm install

### Rodar
.\start-dev.ps1
```

#### B) Criar .env.example:
```powershell
Copy-Item python-backend\.env python-backend\.env.example
# Remover valores sensíveis do .env.example
```

---

## 14. MONGODB USA MUITA RAM

### Sintomas:
- PC lento
- MongoDB consumindo 2GB+ RAM

### Soluções:

#### A) Limitar memória do MongoDB:
Editar `C:\Program Files\MongoDB\Server\7.0\bin\mongod.cfg`:
```yaml
storage:
  wiredTiger:
    engineConfig:
      cacheSizeGB: 0.5
```

Reiniciar serviço:
```powershell
Restart-Service MongoDB
```

#### B) Usar MongoDB Atlas (cloud):
Migrar para Atlas free tier - sem uso de RAM local.

---

## 15. CONFLITOS GIT APÓS MIGRAÇÃO

### Sintomas:
```
CONFLICT (content): Merge conflict in ...
```

### Causas:
- Arquivos novos (.env, venv/)
- Mudanças no .gitignore

### Soluções:

#### A) Atualizar .gitignore:
```gitignore
# Adicionar:
python-backend/venv/
python-backend/.env
frontend/node_modules/
backups/
```

#### B) Não commitar venv:
```powershell
git rm -r --cached python-backend/venv
git commit -m "chore: remover venv do git"
```

---

## 🔙 ROLLBACK COMPLETO

Se tudo der errado e precisar voltar ao Docker:

```powershell
# 1. Parar processos locais
Get-Process -Name "python", "node" | Stop-Process -Force

# 2. Subir Docker novamente
cd C:\Users\NITRO\Documents\GitHub\Projeto
docker-compose up -d

# 3. Verificar containers
docker ps

# 4. Testar
curl http://localhost:8001/health
curl http://localhost:3000
```

Os dados do MongoDB ainda estarão no volume Docker (se não deletou).

---

## 📞 CONTATOS DE EMERGÊNCIA

| Problema | Quem procurar |
|----------|---------------|
| MongoDB | Documentação: mongodb.com/docs |
| Python/FastAPI | Documentação: fastapi.tiangolo.com |
| React | Documentação: react.dev |
| SERPRO | suporte.serpro.gov.br |

---

## ✅ CHECKLIST PÓS-MIGRAÇÃO

Rodar diariamente na primeira semana:

```
□ MongoDB serviço rodando
□ Backend sobe sem erros
□ Frontend sobe sem erros
□ Login funciona
□ Criar empresa funciona
□ Drafts S-2500 salvam
□ SERPRO consulta funciona
□ Nenhum erro no console
```

Se tudo OK por 1 semana → Migração bem-sucedida! 🎉
