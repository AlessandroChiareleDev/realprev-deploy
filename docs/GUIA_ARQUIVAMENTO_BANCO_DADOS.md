# 📦 Guia de Arquivamento de Banco de Dados - Sistema eSocial S-2501

**Data**: 04/02/2026  
**Banco Atual**: s2501.db (15.7MB)  
**Objetivo**: Arquivar dados antigos para melhorar performance

---

## ⚠️ Aviso do Sistema

```
Atenção - Banco de dados atingiu 15.7MB. Considere arquivamento de dados antigos.
```

Este aviso aparece quando o banco SQLite ultrapassa 15MB, indicando que é hora de fazer manutenção.

---

## 🎯 Estratégias de Arquivamento

### **Opção 1: Arquivamento por Data (RECOMENDADO)**

Mover processos anteriores a uma data específica para arquivo histórico.

```sql
-- 1. Criar banco de arquivo
-- Arquivo: s2501_arquivo_2025.db

-- 2. Copiar estrutura das tabelas
sqlite3 s2501_arquivo_2025.db < schema.sql

-- 3. Transferir dados antigos (exemplo: antes de 01/01/2026)
INSERT INTO s2501_arquivo_2025.lanc_manu_correc
SELECT * FROM s2501.lanc_manu_correc
WHERE dt_lancamento < '2026-01-01';

-- 4. Deletar do banco principal
DELETE FROM lanc_manu_correc
WHERE dt_lancamento < '2026-01-01';

-- 5. Executar VACUUM para recuperar espaço
VACUUM;
```

### **Opção 2: Arquivamento por Processo Concluído**

Mover apenas processos finalizados/inativos.

```sql
-- Transferir processos com status 'concluído'
INSERT INTO s2501_arquivo.evt_cont_proc
SELECT * FROM evt_cont_proc
WHERE status = 'concluído';

-- Deletar registros transferidos
DELETE FROM evt_cont_proc
WHERE status = 'concluído';

VACUUM;
```

### **Opção 3: Backup Completo + Limpar Tudo**

Fazer backup total e começar novo banco.

```powershell
# 1. Backup do banco atual
Copy-Item "C:\Dev\Projeto\python-backend\s2501.db" `
          "C:\Dev\Projeto\backups\s2501_backup_2026_02_04.db"

# 2. Criar novo banco limpo
Remove-Item "C:\Dev\Projeto\python-backend\s2501.db"
python init_database.py
```

---

## 🛠️ Script Automatizado de Arquivamento

### **PowerShell Script**

**Arquivo**: `scripts/arquivar-banco.ps1`

```powershell
# Configurações
$DataCorte = (Get-Date).AddMonths(-6)  # Arquivar dados com mais de 6 meses
$PastaBancos = "C:\Dev\Projeto\python-backend"
$PastaArquivo = "C:\Dev\Projeto\arquivos"
$BancoAtual = "$PastaBancos\s2501.db"
$BancoArquivo = "$PastaArquivo\s2501_arquivo_$(Get-Date -Format 'yyyy_MM').db"

Write-Host "🗄️  Iniciando Arquivamento de Dados..." -ForegroundColor Cyan

# 1. Criar pasta de arquivos se não existir
if (!(Test-Path $PastaArquivo)) {
    New-Item -ItemType Directory -Path $PastaArquivo | Out-Null
    Write-Host "✅ Pasta de arquivos criada: $PastaArquivo" -ForegroundColor Green
}

# 2. Criar banco de arquivo (cópia da estrutura)
Copy-Item $BancoAtual $BancoArquivo
Write-Host "✅ Banco de arquivo criado: $BancoArquivo" -ForegroundColor Green

# 3. Executar arquivamento via Python
python -c @"
import sqlite3
from datetime import datetime, timedelta

# Conectar aos bancos
conn_atual = sqlite3.connect('$BancoAtual')
conn_arquivo = sqlite3.connect('$BancoArquivo')

data_corte = '$($DataCorte.ToString("yyyy-MM-dd"))'

# Copiar dados antigos
cursor_atual = conn_atual.cursor()
cursor_arquivo = conn_arquivo.cursor()

# Tabela: lanc_manu_correc
cursor_atual.execute('SELECT * FROM lanc_manu_correc WHERE dt_lancamento < ?', (data_corte,))
registros = cursor_atual.fetchall()

if registros:
    cursor_arquivo.executemany(
        'INSERT INTO lanc_manu_correc VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
        registros
    )
    conn_arquivo.commit()
    
    # Deletar do banco atual
    cursor_atual.execute('DELETE FROM lanc_manu_correc WHERE dt_lancamento < ?', (data_corte,))
    conn_atual.commit()
    
    print(f'✅ {len(registros)} registros arquivados')
else:
    print('ℹ️  Nenhum registro para arquivar')

# Executar VACUUM
cursor_atual.execute('VACUUM')
conn_atual.commit()

conn_atual.close()
conn_arquivo.close()

print('✅ Arquivamento concluído!')
"@

Write-Host "`n📊 Tamanho dos bancos:" -ForegroundColor Yellow
Get-ChildItem $BancoAtual, $BancoArquivo | Select-Object Name, @{Name="Tamanho(MB)";Expression={[math]::Round($_.Length/1MB,2)}}

Write-Host "`n✅ Processo de arquivamento finalizado!" -ForegroundColor Green
```

**Como usar:**
```powershell
cd C:\Dev\Projeto
.\scripts\arquivar-banco.ps1
```

---

## 🐍 Script Python de Arquivamento

**Arquivo**: `python-backend/scripts/arquivar_dados.py`

```python
import sqlite3
import os
from datetime import datetime, timedelta
import shutil

class ArquivadorBancoDados:
    def __init__(self, banco_atual='s2501.db', pasta_arquivo='../arquivos'):
        self.banco_atual = banco_atual
        self.pasta_arquivo = pasta_arquivo
        self.banco_arquivo = None
        
    def criar_banco_arquivo(self):
        """Cria banco de arquivo com timestamp"""
        os.makedirs(self.pasta_arquivo, exist_ok=True)
        timestamp = datetime.now().strftime('%Y_%m_%d')
        self.banco_arquivo = os.path.join(
            self.pasta_arquivo, 
            f's2501_arquivo_{timestamp}.db'
        )
        
        # Copiar estrutura
        shutil.copy2(self.banco_atual, self.banco_arquivo)
        
        # Limpar dados do arquivo (manter só estrutura)
        conn = sqlite3.connect(self.banco_arquivo)
        cursor = conn.cursor()
        
        tabelas = ['lanc_manu_correc', 'auto100_correc', 'parcelamento_correc']
        for tabela in tabelas:
            cursor.execute(f'DELETE FROM {tabela}')
        
        conn.commit()
        conn.close()
        
        print(f"✅ Banco de arquivo criado: {self.banco_arquivo}")
        
    def arquivar_por_data(self, meses_atras=6):
        """Arquiva registros mais antigos que X meses"""
        data_corte = datetime.now() - timedelta(days=meses_atras*30)
        data_str = data_corte.strftime('%Y-%m-%d')
        
        conn_atual = sqlite3.connect(self.banco_atual)
        conn_arquivo = sqlite3.connect(self.banco_arquivo)
        
        cursor_atual = conn_atual.cursor()
        cursor_arquivo = conn_arquivo.cursor()
        
        # Arquivar lanc_manu_correc
        cursor_atual.execute(
            'SELECT * FROM lanc_manu_correc WHERE dt_lancamento < ?',
            (data_str,)
        )
        registros = cursor_atual.fetchall()
        
        if registros:
            placeholders = ','.join(['?' for _ in range(19)])  # 19 colunas
            cursor_arquivo.executemany(
                f'INSERT INTO lanc_manu_correc VALUES ({placeholders})',
                registros
            )
            conn_arquivo.commit()
            
            # Deletar do banco atual
            cursor_atual.execute(
                'DELETE FROM lanc_manu_correc WHERE dt_lancamento < ?',
                (data_str,)
            )
            conn_atual.commit()
            
            print(f"✅ {len(registros)} registros arquivados (antes de {data_str})")
        else:
            print(f"ℹ️  Nenhum registro anterior a {data_str}")
        
        conn_atual.close()
        conn_arquivo.close()
        
        return len(registros)
    
    def otimizar_banco(self):
        """Executa VACUUM para recuperar espaço"""
        conn = sqlite3.connect(self.banco_atual)
        
        tamanho_antes = os.path.getsize(self.banco_atual) / (1024*1024)
        
        cursor = conn.cursor()
        cursor.execute('VACUUM')
        conn.commit()
        conn.close()
        
        tamanho_depois = os.path.getsize(self.banco_atual) / (1024*1024)
        
        print(f"📊 Tamanho antes: {tamanho_antes:.2f} MB")
        print(f"📊 Tamanho depois: {tamanho_depois:.2f} MB")
        print(f"✅ Espaço recuperado: {(tamanho_antes - tamanho_depois):.2f} MB")
    
    def executar(self, meses_atras=6):
        """Processo completo de arquivamento"""
        print("🗄️  Iniciando arquivamento de dados...\n")
        
        self.criar_banco_arquivo()
        qtd_arquivados = self.arquivar_por_data(meses_atras)
        
        if qtd_arquivados > 0:
            self.otimizar_banco()
        
        print("\n✅ Arquivamento concluído!")

if __name__ == '__main__':
    arquivador = ArquivadorBancoDados()
    arquivador.executar(meses_atras=6)  # Arquivar dados com mais de 6 meses
```

**Como usar:**
```bash
cd C:\Dev\Projeto\python-backend
python scripts/arquivar_dados.py
```

---

## 📊 Monitoramento de Tamanho

### Verificar tamanho atual do banco:

```powershell
# PowerShell
Get-Item "C:\Dev\Projeto\python-backend\s2501.db" | 
    Select-Object Name, @{Name="Tamanho(MB)";Expression={[math]::Round($_.Length/1MB,2)}}
```

```python
# Python
import os
tamanho_mb = os.path.getsize('s2501.db') / (1024*1024)
print(f"Tamanho do banco: {tamanho_mb:.2f} MB")
```

### Verificar quantidade de registros:

```sql
-- Total de registros por tabela
SELECT 'lanc_manu_correc' as tabela, COUNT(*) as total FROM lanc_manu_correc
UNION ALL
SELECT 'auto100_correc', COUNT(*) FROM auto100_correc
UNION ALL
SELECT 'parcelamento_correc', COUNT(*) FROM parcelamento_correc;
```

---

## 🔄 Agenda de Manutenção Recomendada

| Tamanho | Ação Recomendada |
|---------|------------------|
| < 10 MB | Nenhuma ação necessária |
| 10-20 MB | ⚠️ Considerar arquivamento |
| 20-50 MB | 🔴 Arquivar dados antigos |
| > 50 MB | 🚨 Arquivamento urgente + otimização |

### Frequência sugerida:

- **Mensal**: Verificar tamanho do banco
- **Trimestral**: Arquivar dados com mais de 6 meses
- **Anual**: Backup completo + limpeza geral

---

## 🔍 Consultar Dados Arquivados

Se precisar acessar dados arquivados:

```python
import sqlite3

# Conectar ao banco de arquivo
conn = sqlite3.connect('arquivos/s2501_arquivo_2026_02.db')
cursor = conn.cursor()

# Consultar processo específico
cursor.execute('''
    SELECT * FROM lanc_manu_correc
    WHERE evt_cont_proc_id = ?
''', (123,))

registros = cursor.fetchall()
conn.close()
```

---

## 📝 Checklist de Arquivamento

- [ ] Fazer backup completo do banco atual
- [ ] Verificar espaço em disco disponível
- [ ] Definir critério de arquivamento (data ou status)
- [ ] Executar script de arquivamento
- [ ] Verificar integridade dos dados arquivados
- [ ] Executar VACUUM no banco principal
- [ ] Validar tamanho reduzido
- [ ] Testar aplicação após arquivamento
- [ ] Documentar quais dados foram arquivados

---

## ⚙️ Automatização (Agendamento Windows)

**Task Scheduler** - Executar mensalmente:

```powershell
# Criar tarefa agendada
$Action = New-ScheduledTaskAction -Execute "powershell.exe" `
    -Argument "-File C:\Dev\Projeto\scripts\arquivar-banco.ps1"

$Trigger = New-ScheduledTaskTrigger -Monthly -At 2am -DaysOfMonth 1

$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable

Register-ScheduledTask -TaskName "eSocial-ArquivamentoBanco" `
    -Action $Action -Trigger $Trigger -Settings $Settings `
    -Description "Arquivamento mensal do banco s2501.db"
```

---

## 🆘 Recuperação de Dados

Se precisar restaurar dados arquivados:

```sql
-- Anexar banco de arquivo
ATTACH DATABASE 'arquivos/s2501_arquivo_2026_02.db' AS arquivo;

-- Copiar dados de volta
INSERT INTO lanc_manu_correc
SELECT * FROM arquivo.lanc_manu_correc
WHERE evt_cont_proc_id = 123;

-- Desanexar
DETACH DATABASE arquivo;
```

---

## 📞 Suporte

Em caso de dúvidas sobre arquivamento:
1. Verifique logs do sistema
2. Teste em ambiente de desenvolvimento primeiro
3. Sempre mantenha backups antes de deletar dados

---

**Status**: 📝 Guia Completo de Arquivamento  
**Última Atualização**: 04/02/2026  
**Banco Atual**: 15.7MB (⚠️ Requer atenção)
