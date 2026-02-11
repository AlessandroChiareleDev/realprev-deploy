"""
Script: Atualizar certificado existente com CPF/CNPJ extraído
Data: 01/02/2026
Objetivo: Extrair CPF de certificados já cadastrados no banco
"""
import sqlite3
import sys
from pathlib import Path

# Adiciona o diretório pai ao path para importar módulos
sys.path.insert(0, str(Path(__file__).parent.parent))

from esocial.certificate_extractor import CertificateExtractor
from esocial.certificate_manager import CertificateManager

def update_existing_certificates():
    """Atualiza certificados existentes com CPF/CNPJ extraído"""
    
    db_path = Path(__file__).parent.parent / 's2501.db'
    
    if not db_path.exists():
        print(f"❌ Banco de dados não encontrado: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Buscar certificados ativos sem CPF
        cursor.execute("""
            SELECT id, arquivo_path, senha_encrypted, nome_titular
            FROM certificados 
            WHERE ativo = 1 AND (cpf_titular IS NULL OR cpf_titular = '')
        """)
        
        certificados = cursor.fetchall()
        
        if not certificados:
            print("✅ Nenhum certificado sem CPF encontrado")
            return True
        
        print(f"📋 Encontrados {len(certificados)} certificado(s) para atualizar\n")
        
        updated_count = 0
        
        for cert_id, arquivo_path, senha_encrypted, nome_titular in certificados:
            print(f"🔍 Processando certificado ID {cert_id}: {nome_titular}")
            
            try:
                # Descriptografar senha
                senha = CertificateManager.decrypt_password(senha_encrypted)
                
                # Ler arquivo .pfx
                cert_full_path = Path(__file__).parent.parent / arquivo_path
                
                if not cert_full_path.exists():
                    print(f"   ⚠️  Arquivo não encontrado: {cert_full_path}")
                    continue
                
                with open(cert_full_path, 'rb') as f:
                    pfx_data = f.read()
                
                # Extrair informações
                cert_info = CertificateExtractor.extract_certificate_info(pfx_data, senha)
                
                if not cert_info['sucesso']:
                    print(f"   ❌ Falha ao extrair: {cert_info.get('erro', 'Erro desconhecido')}")
                    continue
                
                # Atualizar no banco
                cpf_titular = cert_info.get('cpf_titular')
                tipo_titular = cert_info.get('tipo_titular', 'PF')
                
                cursor.execute("""
                    UPDATE certificados 
                    SET cpf_titular = ?, tipo_titular = ?
                    WHERE id = ?
                """, (cpf_titular, tipo_titular, cert_id))
                
                print(f"   ✅ Atualizado: CPF {cpf_titular} | Tipo: {tipo_titular}")
                updated_count += 1
                
            except Exception as e:
                print(f"   ❌ Erro ao processar: {e}")
                continue
        
        conn.commit()
        conn.close()
        
        print(f"\n✅ Atualização concluída!")
        print(f"   - {updated_count}/{len(certificados)} certificado(s) atualizado(s)")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao executar atualização: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 70)
    print("🔄 ATUALIZAÇÃO: Extrair CPF de Certificados Existentes")
    print("=" * 70)
    print()
    
    success = update_existing_certificates()
    
    print()
    print("=" * 70)
    if success:
        print("✅ ATUALIZAÇÃO CONCLUÍDA")
    else:
        print("❌ ATUALIZAÇÃO FALHOU")
    print("=" * 70)
