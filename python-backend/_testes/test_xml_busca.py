"""
Teste da lógica de busca de XMLs no scheduler
"""
import os
from database import SessionLocal
import models

def testar_busca_xml():
    """Testa a busca de XMLs para registros pendentes"""
    
    db = SessionLocal()
    
    # Buscar registro 22
    record = db.query(models.ReposWebService).filter_by(id=22).first()
    
    if not record:
        print("❌ Registro 22 não encontrado")
        return
    
    print(f"📋 Registro {record.id}")
    print(f"   CPF: {record.cpfTrab}")
    print(f"   Processo: {record.processo}")
    print(f"   Protocolo: {record.protocolo}")
    print()
    
    # Testar lógica ANTIGA (com erro)
    print("🔴 LÓGICA ANTIGA (com erro):")
    xml_pattern_old = f"S2501_{record.cpfTrab}_{record.processo.replace('/', '-').replace('.', '-')}"
    print(f"   Padrão: {xml_pattern_old}")
    xml_files_old = [f for f in os.listdir('Repositorio_XML') if xml_pattern_old in f and '_ASSINADO.xml' in f]
    print(f"   Encontrados: {len(xml_files_old)}")
    if xml_files_old:
        for f in xml_files_old:
            print(f"     - {f}")
    print()
    
    # Testar lógica NOVA (corrigida)
    print("🟢 LÓGICA NOVA (corrigida):")
    processo_formatado = record.processo.replace('/', '-')
    xml_pattern_new = f"S2501_{record.cpfTrab}_{processo_formatado}"
    print(f"   Padrão: {xml_pattern_new}")
    xml_files_new = [f for f in os.listdir('Repositorio_XML') if xml_pattern_new in f and '_ASSINADO.xml' in f]
    print(f"   Encontrados: {len(xml_files_new)}")
    if xml_files_new:
        xml_files_new.sort()
        for f in xml_files_new:
            print(f"     - {f}")
        print(f"\n   ✅ Arquivo selecionado (mais recente): {xml_files_new[-1]}")
    print()
    
    # Verificar se existe retorno S5501 para este protocolo
    retorno_existente = db.query(models.RetornoS5501).filter(
        models.RetornoS5501.repos_webservice_id == record.id
    ).first()
    
    if retorno_existente:
        print(f"✅ S-5501 já baixado e processado:")
        print(f"   ID: {retorno_existente.id}")
        print(f"   Períodos: {retorno_existente.total_periodos}")
        print(f"   Valor Total: R$ {retorno_existente.valor_total_geral:.2f}")
    else:
        print("⏳ S-5501 ainda não foi baixado")
    
    db.close()

if __name__ == "__main__":
    testar_busca_xml()
