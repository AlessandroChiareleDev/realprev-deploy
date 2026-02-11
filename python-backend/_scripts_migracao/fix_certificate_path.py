"""
Script: Corrigir caminho do certificado e extrair CPF
Data: 01/02/2026
"""
import sqlite3
from pathlib import Path
import sys
import os

# Adiciona o diretório pai ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from esocial.certificate_extractor import CertificateExtractor
from esocial.certificate_manager import CertificateManager

def fix_certificate_path():
    db_path = Path(__file__).parent.parent / 's2501.db'
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    # Buscar certificado ativo
    cursor.execute("SELECT id, arquivo_path, senha_encrypted, numero_serie FROM certificados WHERE ativo = 1")
    cert = cursor.fetchone()
    
    if not cert:
        print("❌ Nenhum certificado ativo encontrado")
        return
    
    cert_id, arquivo_path, senha_encrypted, numero_serie = cert
    
    print(f"📋 Certificado ID: {cert_id}")
    print(f"📄 Número Série: {numero_serie}")
    print(f"📂 Caminho antigo: {arquivo_path}")
    
    # Buscar arquivo .pfx na pasta certificados
    cert_dir = Path(__file__).parent.parent / "certificados"
    
    # Procurar por arquivos .pfx
    pfx_files = list(cert_dir.glob("*.pfx"))
    
    if not pfx_files:
        print(f"\n❌ Nenhum arquivo .pfx encontrado em: {cert_dir}")
        return
    
    print(f"\n📁 Arquivos .pfx encontrados:")
    for i, pfx in enumerate(pfx_files, 1):
        print(f"   {i}. {pfx.name}")
    
    # Usar o primeiro ou verificar pelo número de série no nome
    cert_file = None
    for pfx in pfx_files:
        if numero_serie in pfx.name:
            cert_file = pfx
            break
    
    if not cert_file:
        cert_file = pfx_files[0]
    
    print(f"\n✅ Usando certificado: {cert_file.name}")
    
    # Novo caminho relativo
    novo_caminho = f"certificados/{cert_file.name}"
    
    # Atualizar caminho no banco
    cursor.execute("UPDATE certificados SET arquivo_path = ? WHERE id = ?", (novo_caminho, cert_id))
    
    print(f"✅ Caminho atualizado para: {novo_caminho}")
    
    # Agora extrair CPF
    try:
        senha = CertificateManager.decrypt_password(senha_encrypted)
        
        with open(cert_file, 'rb') as f:
            pfx_data = f.read()
        
        print(f"\n🔍 Extraindo informações do certificado...")
        cert_info = CertificateExtractor.extract_certificate_info(pfx_data, senha)
        
        if cert_info['sucesso']:
            cpf_titular = cert_info.get('cpf_titular')
            tipo_titular = cert_info.get('tipo_titular', 'PF')
            
            cursor.execute("""
                UPDATE certificados 
                SET cpf_titular = ?, tipo_titular = ?
                WHERE id = ?
            """, (cpf_titular, tipo_titular, cert_id))
            
            print(f"✅ CPF extraído: {cpf_titular}")
            print(f"✅ Tipo: {tipo_titular}")
            
            # Mostrar todas as informações
            print(f"\n📊 INFORMAÇÕES COMPLETAS:")
            print(f"   Nome: {cert_info.get('nome_titular')}")
            print(f"   CPF: {cert_info.get('cpf_titular')}")
            print(f"   CNPJ: {cert_info.get('cnpj')}")
            print(f"   Tipo: {cert_info.get('tipo_titular')}")
            print(f"   Emissor: {cert_info.get('emissor')}")
            print(f"   Validade: {cert_info.get('validade')}")
            print(f"   Válido: {cert_info.get('esta_valido')}")
            print(f"   Dias restantes: {cert_info.get('dias_restantes')}")
        else:
            print(f"❌ Erro ao extrair: {cert_info.get('erro')}")
    
    except Exception as e:
        print(f"❌ Erro ao processar certificado: {e}")
        import traceback
        traceback.print_exc()
    
    conn.commit()
    conn.close()
    
    print(f"\n✅ Atualização concluída!")

if __name__ == "__main__":
    print("=" * 70)
    print("🔧 CORREÇÃO: Caminho do Certificado + Extração de CPF")
    print("=" * 70)
    print()
    
    fix_certificate_path()
    
    print()
    print("=" * 70)
