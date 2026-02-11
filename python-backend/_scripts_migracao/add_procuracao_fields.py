"""
Migration: Adicionar campos de gestão de procurações na tabela certificados
Data: 01/02/2026
Objetivo: Permitir seleção de assinante (titular vs representado) ao gerar XMLs eSocial
"""
import sqlite3
import os
from pathlib import Path

def migrate():
    """Adiciona novos campos para gestão de procurações"""
    
    # Caminho do banco de dados
    db_path = Path(__file__).parent.parent / 's2501.db'
    
    if not db_path.exists():
        print(f"❌ Banco de dados não encontrado: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Verificar se a tabela certificados existe
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='certificados'
        """)
        
        if not cursor.fetchone():
            print("❌ Tabela 'certificados' não encontrada!")
            return False
        
        print("📋 Tabela 'certificados' encontrada")
        
        # Verificar colunas existentes
        cursor.execute("PRAGMA table_info(certificados)")
        existing_columns = {row[1] for row in cursor.fetchall()}
        
        print(f"📊 Colunas existentes: {', '.join(sorted(existing_columns))}")
        
        # Campos a adicionar
        new_fields = {
            'cpf_titular': 'TEXT',
            'tipo_titular': 'TEXT DEFAULT "PF"',
            'cnpjs_procuracao': 'TEXT',
            'ultima_validacao': 'DATETIME',
            'data_inicio': 'DATE',
            'data_fim': 'DATE',
            'tipos_eventos_autorizados': 'TEXT'
        }
        
        added_count = 0
        
        for field_name, field_type in new_fields.items():
            if field_name not in existing_columns:
                print(f"➕ Adicionando campo '{field_name}'...")
                cursor.execute(f"ALTER TABLE certificados ADD COLUMN {field_name} {field_type}")
                added_count += 1
            else:
                print(f"⏭️  Campo '{field_name}' já existe")
        
        # Criar índice para cpf_titular (se ainda não existe)
        try:
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_certificados_cpf_titular ON certificados(cpf_titular)")
            print("📇 Índice criado para cpf_titular")
        except sqlite3.Error as e:
            print(f"⚠️  Índice já existe ou erro: {e}")
        
        conn.commit()
        
        print(f"\n✅ Migração concluída!")
        print(f"   - {added_count} campo(s) adicionado(s)")
        print(f"   - Banco: {db_path}")
        
        # Verificar estrutura final
        cursor.execute("PRAGMA table_info(certificados)")
        final_columns = cursor.fetchall()
        
        print(f"\n📊 Estrutura final da tabela 'certificados':")
        for col in final_columns:
            print(f"   - {col[1]}: {col[2]}")
        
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
    print("=" * 70)
    print("🔄 MIGRAÇÃO: Adicionar Campos de Procuração na Tabela Certificados")
    print("=" * 70)
    print()
    
    success = migrate()
    
    print()
    print("=" * 70)
    if success:
        print("✅ MIGRAÇÃO EXECUTADA COM SUCESSO")
        print()
        print("📋 Próximos passos:")
        print("   1. Reiniciar o backend para aplicar mudanças no modelo")
        print("   2. Fazer upload de um novo certificado para testar extração de CPF")
        print("   3. Verificar interface de seleção de assinante no frontend")
    else:
        print("❌ MIGRAÇÃO FALHOU - Verifique os erros acima")
    print("=" * 70)
