"""
Repara o banco s2501.db corrompido.
Estratégia: 
  1. Dump SQL do banco corrompido (pula rows corrompidas)
  2. Cria novo banco limpo
  3. Importa o dump
  4. Verifica integridade
"""
import sqlite3
import os
import shutil
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "s2501.db")
BACKUP_PATH = DB_PATH + f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
TEMP_PATH = DB_PATH + ".repaired"

print("=" * 60)
print("REPARO DO BANCO DE DADOS s2501.db")
print("=" * 60)

# 1. Backup
print(f"\n1. Fazendo backup → {os.path.basename(BACKUP_PATH)}")
shutil.copy2(DB_PATH, BACKUP_PATH)
print(f"   ✅ Backup criado ({os.path.getsize(BACKUP_PATH)} bytes)")

# 2. Tentar dump completo
print("\n2. Tentando .dump do banco corrompido...")
try:
    conn_old = sqlite3.connect(DB_PATH)
    # Dump via iterdump
    dump_lines = []
    error_count = 0
    for line in conn_old.iterdump():
        dump_lines.append(line)
    conn_old.close()
    print(f"   ✅ Dump completo: {len(dump_lines)} statements")
except Exception as e:
    print(f"   ⚠️ Dump parcial falhou: {e}")
    # Tentar abordagem alternativa: copiar tabela por tabela
    conn_old = sqlite3.connect(DB_PATH)
    c = conn_old.cursor()
    
    # Listar tabelas
    c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in c.fetchall()]
    print(f"   Tabelas encontradas: {len(tables)}")
    
    dump_lines = ["BEGIN TRANSACTION;"]
    
    for table in tables:
        try:
            # Pegar CREATE TABLE
            c.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,))
            create_sql = c.fetchone()[0]
            dump_lines.append(f"{create_sql};")
            
            # Pegar dados
            try:
                c.execute(f"SELECT * FROM [{table}]")
                rows = c.fetchall()
                
                if rows:
                    # Pegar nomes das colunas
                    col_names = [d[0] for d in c.description]
                    
                    for row in rows:
                        values = []
                        for v in row:
                            if v is None:
                                values.append("NULL")
                            elif isinstance(v, (int, float)):
                                values.append(str(v))
                            else:
                                values.append("'" + str(v).replace("'", "''") + "'")
                        dump_lines.append(f"INSERT INTO [{table}] VALUES ({','.join(values)});")
                    
                    print(f"   ✅ {table}: {len(rows)} rows copiados")
                else:
                    print(f"   ✅ {table}: vazio")
            except Exception as row_err:
                print(f"   ⚠️ {table}: DADOS corrompidos - {row_err}")
                # Tentar row-by-row para tabelas problemáticas
                if table == "s2500_drafts":
                    print(f"      Tentando copiar row-by-row...")
                    try:
                        c.execute(f"SELECT id FROM [{table}] ORDER BY id")
                        ids = [r[0] for r in c.fetchall()]
                        recovered = 0
                        for rid in ids:
                            try:
                                c.execute(f"SELECT * FROM [{table}] WHERE id = ?", (rid,))
                                row = c.fetchone()
                                if row:
                                    col_names = [d[0] for d in c.description]
                                    values = []
                                    for v in row:
                                        if v is None:
                                            values.append("NULL")
                                        elif isinstance(v, (int, float)):
                                            values.append(str(v))
                                        else:
                                            values.append("'" + str(v).replace("'", "''") + "'")
                                    dump_lines.append(f"INSERT INTO [{table}] VALUES ({','.join(values)});")
                                    recovered += 1
                            except Exception as id_err:
                                print(f"      ⚠️ {table} id={rid}: IRRECUPERÁVEL - {id_err}")
                        print(f"      Recuperados: {recovered}/{len(ids)} rows")
                    except Exception:
                        print(f"      ❌ {table}: Totalmente irrecuperável")
        except Exception as table_err:
            print(f"   ❌ {table}: SCHEMA corrompido - {table_err}")
    
    dump_lines.append("COMMIT;")
    conn_old.close()

# 3. Criar novo banco
print(f"\n3. Criando banco reparado...")
if os.path.exists(TEMP_PATH):
    os.remove(TEMP_PATH)

conn_new = sqlite3.connect(TEMP_PATH)
c_new = conn_new.cursor()

# Executar statements uma por uma
success = 0
errors = 0
for line in dump_lines:
    try:
        c_new.execute(line)
        success += 1
    except Exception as e:
        errors += 1
        if "already exists" not in str(e):
            print(f"   ⚠️ Erro em statement: {str(e)[:100]}")

conn_new.commit()
print(f"   Statements: {success} OK, {errors} erros")

# 4. Verificar integridade do novo banco
print(f"\n4. Verificando integridade do novo banco...")
c_new.execute("PRAGMA integrity_check")
integrity = c_new.fetchone()[0]
print(f"   Integridade: {integrity}")

# Contar registros
c_new.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [r[0] for r in c_new.fetchall()]
print(f"   Tabelas: {len(tables)}")
for t in tables:
    try:
        c_new.execute(f"SELECT COUNT(*) FROM [{t}]")
        count = c_new.fetchone()[0]
        if count > 0 or t.startswith("s2500"):
            print(f"   {t}: {count}")
    except:
        pass

conn_new.close()

# 5. Substituir se integridade OK
if integrity == "ok":
    print(f"\n5. ✅ Banco reparado com sucesso!")
    print(f"   Substituindo {os.path.basename(DB_PATH)}...")
    # Remover WAL/SHM se existirem
    for ext in ["-wal", "-shm"]:
        p = DB_PATH + ext
        if os.path.exists(p):
            os.remove(p)
            print(f"   Removido: {os.path.basename(p)}")
    os.replace(TEMP_PATH, DB_PATH)
    print(f"   ✅ Banco substituído!")
    print(f"   Backup mantido em: {os.path.basename(BACKUP_PATH)}")
else:
    print(f"\n5. ❌ Banco reparado ainda com problemas. Não substituído.")
    print(f"   Verifique manualmente: {TEMP_PATH}")
