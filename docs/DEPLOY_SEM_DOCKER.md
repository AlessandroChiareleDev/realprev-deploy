# 🚀 Guia de Deploy - Sistema S-2501 (SEM DOCKER)

**Sistema de Correção Monetária eSocial**  
**Versão**: 1.0.0  
**Data**: Fevereiro 2026

---

## 📋 Pré-requisitos

### Software Necessário

- ✅ **Python 3.11+** (Backend FastAPI)
- ✅ **Node.js 18+** (Frontend React)
- ✅ **PostgreSQL 14+** OU **SQL Server** (Banco de produção)
- ✅ **IIS 10+** (Windows Server) OU **Nginx** (Linux)
- ✅ **Git** (Controle de versão)

### Opcional
- PM2 (Gerenciador de processos)
- NSSM (Serviço Windows para Python)

---

## 🖥️ OPÇÃO 1: Deploy em Windows Server (IIS)

### Backend FastAPI

#### 1. Preparar Ambiente Python

```powershell
# Instalar Python 3.11
winget install Python.Python.3.11

# Verificar instalação
python --version  # Deve mostrar 3.11+

# Criar diretório de deploy
New-Item -ItemType Directory -Path "C:\inetpub\wwwroot\s2501-backend" -Force
cd C:\inetpub\wwwroot\s2501-backend

# Clonar repositório
git clone https://seu-repositorio.git .

# Criar ambiente virtual
python -m venv venv

# Ativar ambiente
.\venv\Scripts\Activate.ps1

# Instalar dependências
pip install -r requirements.txt
pip install wfastcgi
```

#### 2. Configurar Banco de Dados

**Opção A: SQL Server**

```powershell
# Criar banco
sqlcmd -S localhost -U sa -P SuaSenha123 -Q "CREATE DATABASE s2501_producao"

# Executar migrations
python
>>> from database import engine, Base
>>> from models import *
>>> Base.metadata.create_all(bind=engine)
>>> exit()

# Importar histórico SELIC
python scripts/import_selic.py
```

**Configurar connection string no `.env`:**

```env
# .env (produção)
DATABASE_URL=mssql+pyodbc://sa:SuaSenha123@localhost/s2501_producao?driver=ODBC+Driver+17+for+SQL+Server
SECRET_KEY=sua-chave-secreta-super-segura-aqui
ENVIRONMENT=production
LOG_LEVEL=INFO
ENABLE_CORS=false
ALLOWED_ORIGINS=https://seu-dominio.com.br
```

**Opção B: PostgreSQL**

```powershell
# Criar banco
psql -U postgres -c "CREATE DATABASE s2501_producao;"

# Executar migrations
python
>>> from database import engine, Base
>>> from models import *
>>> Base.metadata.create_all(bind=engine)
>>> exit()

# Importar SELIC
python scripts/import_selic.py
```

**Configurar `.env`:**

```env
DATABASE_URL=postgresql://postgres:senha@localhost:5432/s2501_producao
SECRET_KEY=sua-chave-secreta
ENVIRONMENT=production
```

#### 3. Configurar IIS + FastCGI

**Arquivo**: `C:\inetpub\wwwroot\s2501-backend\web.config`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <system.webServer>
    <handlers>
      <add name="Python FastCGI" 
           path="*" 
           verb="*" 
           modules="FastCgiModule" 
           scriptProcessor="C:\inetpub\wwwroot\s2501-backend\venv\Scripts\python.exe|C:\inetpub\wwwroot\s2501-backend\venv\Lib\site-packages\wfastcgi.py" 
           resourceType="Unspecified" 
           requireAccess="Script" />
    </handlers>
    <rewrite>
      <rules>
        <rule name="Configure Python" stopProcessing="true">
          <match url="(.*)" />
          <conditions>
          </conditions>
          <action type="Rewrite" url="handler.fcgi/{R:1}" appendQueryString="true" />
        </rule>
      </rules>
    </rewrite>
  </system.webServer>
  <appSettings>
    <add key="WSGI_HANDLER" value="main.app" />
    <add key="PYTHONPATH" value="C:\inetpub\wwwroot\s2501-backend" />
    <add key="WSGI_LOG" value="C:\inetpub\wwwroot\s2501-backend\logs\wfastcgi.log" />
  </appSettings>
</configuration>
```

**Habilitar FastCGI:**

```powershell
# Habilitar wfastcgi
wfastcgi-enable

# Criar site no IIS
Import-Module WebAdministration
New-Website -Name "S2501-Backend" `
            -Port 8001 `
            -PhysicalPath "C:\inetpub\wwwroot\s2501-backend" `
            -ApplicationPool "DefaultAppPool"

# Testar
Start-Process "http://localhost:8001/docs"
```

---

### ALTERNATIVA: Backend como Serviço Windows (NSSM)

```powershell
# 1. Download NSSM
# https://nssm.cc/download
# Extrair para C:\Tools\nssm

# 2. Instalar serviço
C:\Tools\nssm\nssm.exe install S2501Backend

# 3. Configuração NSSM GUI:
#    Path: C:\inetpub\wwwroot\s2501-backend\venv\Scripts\python.exe
#    Startup directory: C:\inetpub\wwwroot\s2501-backend
#    Arguments: -m uvicorn main:app --host 0.0.0.0 --port 8001
#    Service name: S2501Backend
#    Display name: Sistema S-2501 Backend API

# 4. Iniciar serviço
nssm start S2501Backend

# 5. Verificar status
nssm status S2501Backend

# 6. Configurar para iniciar com Windows
sc config S2501Backend start= auto

# 7. Testar
Invoke-WebRequest http://localhost:8001/health
```

**Gerenciar serviço:**

```powershell
# Parar
nssm stop S2501Backend

# Reiniciar
nssm restart S2501Backend

# Ver logs
Get-Content C:\inetpub\wwwroot\s2501-backend\logs\service.log -Tail 50 -Wait

# Remover serviço (se necessário)
nssm remove S2501Backend confirm
```

---

### Frontend React

#### 1. Build de Produção

```powershell
cd C:\Dev\Projeto\frontend

# Instalar dependências
npm install

# Configurar variáveis de ambiente
# Criar arquivo .env.production
@"
VITE_API_URL=http://seu-servidor:8001/api
VITE_ENVIRONMENT=production
"@ | Out-File -FilePath .env.production -Encoding UTF8

# Build
npm run build

# Resultado: pasta 'dist' contém arquivos otimizados
```

#### 2. Deploy no IIS

```powershell
# Copiar build para IIS
Copy-Item -Path ".\dist\*" -Destination "C:\inetpub\wwwroot\s2501-frontend" -Recurse -Force

# Criar arquivo web.config para SPA routing
@"
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <system.webServer>
    <rewrite>
      <rules>
        <rule name="React Routes" stopProcessing="true">
          <match url=".*" />
          <conditions logicalGrouping="MatchAll">
            <add input="{REQUEST_FILENAME}" matchType="IsFile" negate="true" />
            <add input="{REQUEST_FILENAME}" matchType="IsDirectory" negate="true" />
            <add input="{REQUEST_URI}" pattern="^/(api)" negate="true" />
          </conditions>
          <action type="Rewrite" url="/" />
        </rule>
      </rules>
    </rewrite>
    <staticContent>
      <mimeMap fileExtension=".json" mimeType="application/json" />
      <mimeMap fileExtension=".woff2" mimeType="font/woff2" />
    </staticContent>
  </system.webServer>
</configuration>
"@ | Out-File -FilePath "C:\inetpub\wwwroot\s2501-frontend\web.config" -Encoding UTF8

# Criar site no IIS
New-Website -Name "S2501-Frontend" `
            -Port 80 `
            -PhysicalPath "C:\inetpub\wwwroot\s2501-frontend" `
            -ApplicationPool "DefaultAppPool"

# Testar
Start-Process "http://localhost"
```

---

## 🐧 OPÇÃO 2: Deploy em Linux (Nginx + Systemd)

### Backend FastAPI

```bash
# 1. Instalar Python
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip -y

# 2. Criar diretório
sudo mkdir -p /var/www/s2501-backend
cd /var/www/s2501-backend

# 3. Clonar repositório
sudo git clone https://seu-repositorio.git .

# 4. Criar ambiente virtual
python3.11 -m venv venv
source venv/bin/activate

# 5. Instalar dependências
pip install -r requirements.txt
pip install gunicorn

# 6. Criar serviço Systemd
sudo nano /etc/systemd/system/s2501-backend.service
```

**Arquivo**: `/etc/systemd/system/s2501-backend.service`

```ini
[Unit]
Description=Sistema S-2501 Backend API
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/var/www/s2501-backend
Environment="PATH=/var/www/s2501-backend/venv/bin"
EnvironmentFile=/var/www/s2501-backend/.env
ExecStart=/var/www/s2501-backend/venv/bin/gunicorn -k uvicorn.workers.UvicornWorker -w 4 -b 0.0.0.0:8001 main:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# 7. Habilitar e iniciar serviço
sudo systemctl daemon-reload
sudo systemctl enable s2501-backend
sudo systemctl start s2501-backend
sudo systemctl status s2501-backend

# 8. Configurar Nginx reverse proxy
sudo nano /etc/nginx/sites-available/s2501-backend
```

**Arquivo**: `/etc/nginx/sites-available/s2501-backend`

```nginx
server {
    listen 80;
    server_name api.seu-dominio.com.br;

    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# 9. Habilitar site
sudo ln -s /etc/nginx/sites-available/s2501-backend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Frontend React

```bash
# 1. Build local (no Windows/Mac)
cd frontend
npm run build

# 2. Copiar para servidor (via SCP)
scp -r dist/* user@servidor:/var/www/s2501-frontend/

# 3. Configurar Nginx
sudo nano /etc/nginx/sites-available/s2501-frontend
```

**Arquivo**: `/etc/nginx/sites-available/s2501-frontend`

```nginx
server {
    listen 80;
    server_name seu-dominio.com.br www.seu-dominio.com.br;
    root /var/www/s2501-frontend;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
# 4. Habilitar site
sudo ln -s /etc/nginx/sites-available/s2501-frontend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## 🔒 Configurações de Segurança

### 1. HTTPS com SSL (Let's Encrypt)

```bash
# Instalar Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obter certificado
sudo certbot --nginx -d seu-dominio.com.br -d www.seu-dominio.com.br

# Renovação automática (já configurada)
sudo certbot renew --dry-run
```

### 2. Firewall

```powershell
# Windows (PowerShell como Admin)
New-NetFirewallRule -DisplayName "S2501 Backend" -Direction Inbound -LocalPort 8001 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "HTTP" -Direction Inbound -LocalPort 80 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "HTTPS" -Direction Inbound -LocalPort 443 -Protocol TCP -Action Allow
```

```bash
# Linux
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 8001/tcp
sudo ufw enable
```

### 3. Variáveis de Ambiente Seguras

```powershell
# Windows - Criar senha segura
$SecurePassword = ConvertTo-SecureString "SuaSenhaAqui" -AsPlainText -Force
$EncryptedPassword = ConvertFrom-SecureString $SecurePassword
$EncryptedPassword | Out-File "C:\inetpub\wwwroot\s2501-backend\.secret"
```

---

## 📊 Monitoramento

### 1. Logs

**Windows:**
```powershell
# Ver logs do serviço
Get-EventLog -LogName Application -Source S2501Backend -Newest 50

# Logs do IIS
Get-Content "C:\inetpub\logs\LogFiles\W3SVC1\*.log" -Tail 100 -Wait

# Logs da aplicação
Get-Content "C:\inetpub\wwwroot\s2501-backend\logs\app.log" -Tail 50 -Wait
```

**Linux:**
```bash
# Logs do systemd
sudo journalctl -u s2501-backend -f

# Logs do Nginx
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### 2. Health Check

```powershell
# Criar script de monitoramento
@"
`$url = "http://localhost:8001/health"
`$response = Invoke-WebRequest -Uri `$url -UseBasicParsing
if (`$response.StatusCode -ne 200) {
    # Reiniciar serviço
    Restart-Service S2501Backend
    # Enviar email de alerta
    Send-MailMessage -To "admin@empresa.com" -Subject "S2501 Down" -Body "Sistema reiniciado"
}
"@ | Out-File -FilePath "C:\Scripts\check-s2501.ps1"

# Agendar task a cada 5 minutos
$action = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-File C:\Scripts\check-s2501.ps1"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5)
Register-ScheduledTask -TaskName "S2501-HealthCheck" -Action $action -Trigger $trigger
```

---

## 🔄 Atualização/Deploy Contínuo

### Script de Deploy Automatizado

```powershell
# deploy.ps1
param(
    [string]$Environment = "production"
)

Write-Host "🚀 Iniciando deploy..." -ForegroundColor Green

# 1. Parar serviço
Write-Host "⏸️ Parando serviço..." -ForegroundColor Yellow
Stop-Service S2501Backend

# 2. Backup
Write-Host "💾 Criando backup..." -ForegroundColor Yellow
$BackupPath = "C:\Backups\s2501-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
Copy-Item -Path "C:\inetpub\wwwroot\s2501-backend" -Destination $BackupPath -Recurse

# 3. Atualizar código
Write-Host "📥 Atualizando código..." -ForegroundColor Yellow
cd C:\inetpub\wwwroot\s2501-backend
git pull origin main

# 4. Atualizar dependências
Write-Host "📦 Atualizando dependências..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt --upgrade

# 5. Migrations
Write-Host "🗄️ Executando migrations..." -ForegroundColor Yellow
python -c "from database import engine, Base; from models import *; Base.metadata.create_all(bind=engine)"

# 6. Reiniciar serviço
Write-Host "▶️ Reiniciando serviço..." -ForegroundColor Yellow
Start-Service S2501Backend

# 7. Verificar saúde
Write-Host "🏥 Verificando saúde..." -ForegroundColor Yellow
Start-Sleep -Seconds 5
$health = Invoke-WebRequest -Uri "http://localhost:8001/health" -UseBasicParsing
if ($health.StatusCode -eq 200) {
    Write-Host "✅ Deploy concluído com sucesso!" -ForegroundColor Green
} else {
    Write-Host "❌ Erro no deploy! Revertendo..." -ForegroundColor Red
    # Rollback
    Stop-Service S2501Backend
    Remove-Item -Path "C:\inetpub\wwwroot\s2501-backend" -Recurse -Force
    Copy-Item -Path $BackupPath -Destination "C:\inetpub\wwwroot\s2501-backend" -Recurse
    Start-Service S2501Backend
}
```

**Executar deploy:**
```powershell
.\deploy.ps1 -Environment production
```

---

## 📋 Checklist Pré-Deploy

- [ ] Banco de dados criado e migrations executadas
- [ ] Histórico SELIC importado (194 registros)
- [ ] Variáveis de ambiente configuradas (`.env`)
- [ ] Firewall configurado (portas 80, 443, 8001)
- [ ] SSL/HTTPS configurado (produção)
- [ ] Backup automático configurado
- [ ] Logs configurados e rotacionados
- [ ] Monitoramento/health check ativo
- [ ] Testes de integração passando (37/37)
- [ ] Frontend build de produção criado
- [ ] CORS configurado corretamente
- [ ] Credenciais de banco seguras
- [ ] Serviço configurado para iniciar com sistema

---

## 🆘 Troubleshooting

### Erro: "Porta 8001 já em uso"

```powershell
# Windows
Get-Process -Id (Get-NetTCPConnection -LocalPort 8001).OwningProcess
Stop-Process -Id <PID> -Force

# Linux
sudo lsof -i :8001
sudo kill -9 <PID>
```

### Erro: "ModuleNotFoundError"

```powershell
# Verificar ambiente correto
.\venv\Scripts\Activate.ps1
pip list

# Reinstalar dependências
pip install -r requirements.txt --force-reinstall
```

### Erro: "Database connection failed"

```powershell
# Testar conexão
python -c "from database import engine; engine.connect()"

# Verificar .env
Get-Content .env | Select-String "DATABASE_URL"
```

---

## 📞 Suporte

**Documentação Completa**: `docs/SISTEMA_CORRECAO_MONETARIA_COMPLETO.md`  
**Versão**: 1.0.0  
**Data**: Fevereiro 2026
