"""
Migration: Criar tabela procuracoes_eletronicas
Data: 01/02/2026
Objetivo: Armazenar procurações eletrônicas do eSocial vinculadas a certificados
"""
import sqlite3
import os
from pathlib import Path

def migrate():
    """Cria a tabela procuracoes_eletronicas e adiciona campos básicos no certificados"""
    
    # Caminho do banco de dados
    db_path = Path(__file__).parent.parent / 's2501.db'
    
    if not db_path.exists():
        print(f"❌ Banco de dados não encontrado: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # 1. Verificar/adicionar campos no certificados
        print("\n📋 PASSO 1: Atualizar tabela 'certificados'")
        print("=" * 70)
        
        cursor.execute("PRAGMA table_info(certificados)")
        existing_columns = {row[1] for row in cursor.fetchall()}
        
        certificado_fields = {
            'cpf_titular': 'TEXT',
            'tipo_titular': 'TEXT DEFAULT "PF"'
        }
        
        added_cert_fields = 0
        for field_name, field_type in certificado_fields.items():
            if field_name not in existing_columns:
                print(f"➕ Adicionando campo '{field_name}' em certificados...")
                cursor.execute(f"ALTER TABLE certificados ADD COLUMN {field_name} {field_type}")
                added_cert_fields += 1
            else:
                print(f"✅ Campo '{field_name}' já existe")
        
        # Criar índice para cpf_titular
        try:
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_certificados_cpf_titular ON certificados(cpf_titular)")
            print("📇 Índice criado para cpf_titular")
        except sqlite3.Error:
            print("✅ Índice cpf_titular já existe")
        
        # 2. Criar tabela procuracoes_eletronicas
        print("\n📋 PASSO 2: Criar tabela 'procuracoes_eletronicas'")
        print("=" * 70)
        
        # Verificar se tabela já existe
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='procuracoes_eletronicas'
        """)
        
        if cursor.fetchone():
            print("⚠️  Tabela 'procuracoes_eletronicas' já existe!")
            print("   Pulando criação...")
        else:
            print("➕ Criando tabela 'procuracoes_eletronicas'...")
            
            cursor.execute("""
                CREATE TABLE procuracoes_eletronicas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    certificado_id INTEGER NOT NULL,
                    
                    -- OUTORGANTE (quem dá a procuração)
                    cnpj_cpf_outorgante TEXT NOT NULL,
                    nome_outorgante TEXT,
                    tipo_outorgante TEXT DEFAULT 'PJ',
                    
                    -- DADOS DA PROCURAÇÃO
                    numero_procuracao TEXT UNIQUE,
                    data_inicio DATE,
                    data_fim DATE,
                    tipos_eventos_autorizados TEXT,
                    nivel_acesso TEXT,
                    status TEXT DEFAULT 'ativa',
                    
                    -- CONTROLE
                    validada_em DATETIME,
                    criada_em DATETIME DEFAULT CURRENT_TIMESTAMP,
                    atualizada_em DATETIME DEFAULT CURRENT_TIMESTAMP,
                    
                    -- FOREIGN KEY
                    FOREIGN KEY (certificado_id) REFERENCES certificados(id) ON DELETE CASCADE
                )
            """)
            
            # Criar índices
            print("📇 Criando índices...")
            cursor.execute("CREATE INDEX idx_procuracoes_certificado_id ON procuracoes_eletronicas(certificado_id)")
            cursor.execute("CREATE INDEX idx_procuracoes_outorgante ON procuracoes_eletronicas(cnpj_cpf_outorgante)")
            cursor.execute("CREATE INDEX idx_procuracoes_numero ON procuracoes_eletronicas(numero_procuracao)")
            cursor.execute("CREATE INDEX idx_procuracoes_status ON procuracoes_eletronicas(status)")
            
            print("✅ Tabela 'procuracoes_eletronicas' criada com sucesso!")
        
        conn.commit()
        
        # 3. Verificar estrutura final
        print("\n📊 ESTRUTURA FINAL")
        print("=" * 70)
        
        # Tabela certificados
        cursor.execute("PRAGMA table_info(certificados)")
        cert_columns = cursor.fetchall()
        print(f"\n✅ Tabela 'certificados' ({len(cert_columns)} campos):")
        for col in cert_columns:
            print(f"   - {col[1]}: {col[2]}")
        
        # Tabela procuracoes_eletronicas
        cursor.execute("PRAGMA table_info(procuracoes_eletronicas)")
        proc_columns = cursor.fetchall()
        print(f"\n✅ Tabela 'procuracoes_eletronicas' ({len(proc_columns)} campos):")
        for col in proc_columns:
            print(f"   - {col[1]}: {col[2]}")
        
        # Contar registros
        cursor.execute("SELECT COUNT(*) FROM certificados WHERE ativo = 1")
        cert_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM procuracoes_eletronicas")
        proc_count = cursor.fetchone()[0]
        
        print(f"\n📈 DADOS ATUAIS:")
        print(f"   - Certificados ativos: {cert_count}")
        print(f"   - Procurações cadastradas: {proc_count}")
        
        conn.close()
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao executar migração: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("🔄 MIGRAÇÃO: Criar Tabela de Procurações Eletrônicas")
    print("=" * 70)
    print("\n📋 Esta migração irá:")
    print("   1. Adicionar campos 'cpf_titular' e 'tipo_titular' em certificados")
    print("   2. Criar tabela 'procuracoes_eletronicas' com relacionamento")
    print("   3. Criar índices para otimização de queries")
    print("\n⚠️  IMPORTANTE: Faça backup do banco antes de continuar!")
    print("=" * 70)
    
    input("\nPressione ENTER para continuar ou Ctrl+C para cancelar...")
    
    success = migrate()
    
    print("\n" + "=" * 70)
    if success:
        print("✅ MIGRAÇÃO EXECUTADA COM SUCESSO")
        print("\n📋 Próximos passos:")
        print("   1. Reiniciar o backend para aplicar mudanças no modelo")
        print("   2. Fazer upload de certificado → extrair CPF automaticamente")
        print("   3. Adicionar procurações manualmente ou via integração eSocial")
        print("   4. Criar interface para gestão de procurações")
    else:
        print("❌ MIGRAÇÃO FALHOU - Verifique os erros acima")
    print("=" * 70 + "\n")
