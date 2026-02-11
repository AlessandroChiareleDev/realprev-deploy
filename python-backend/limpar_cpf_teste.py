#!/usr/bin/env python3
"""
Script para LIMPAR COMPLETAMENTE todos os registros de um CPF de teste no MongoDB
⚠️ USO EXCLUSIVO PARA TESTES - NÃO USAR EM PRODUÇÃO!
"""
from pymongo import MongoClient
from bson import ObjectId
import sys

# CPF de teste a ser limpo
CPF_TESTE = "89259378249"  # DENIS DAFERSON LIMA BARBOSA

def main():
    print(f"🗑️  LIMPEZA COMPLETA - CPF {CPF_TESTE}")
    print("=" * 60)
    
    # Conectar ao MongoDB
    print("🔧 Conectando ao MongoDB...")
    client = MongoClient('mongodb://localhost:27017')
    db = client['esocial_system']
    
    # 1. Deletar todos os drafts S-2500 desse CPF
    print(f"\n📋 Buscando drafts S-2500 do CPF {CPF_TESTE}...")
    drafts_collection = db.s2500_drafts
    
    # Contar quantos existem
    count_before = drafts_collection.count_documents({'cpfTrab': CPF_TESTE})
    print(f"   Encontrados: {count_before} draft(s)")
    
    if count_before > 0:
        # Deletar todos
        result = drafts_collection.delete_many({'cpfTrab': CPF_TESTE})
        print(f"   ✅ {result.deleted_count} draft(s) deletado(s)")
    else:
        print("   ℹ️  Nenhum draft encontrado")
    
    # 2. Limpar cache S-2500→S-2501 (se existir)
    print(f"\n📋 Buscando cache S-2500→S-2501...")
    cache_collection = db.s2500_to_s2501_cache
    
    count_cache = cache_collection.count_documents({'cpf': CPF_TESTE})
    print(f"   Encontrados: {count_cache} registro(s) de cache")
    
    if count_cache > 0:
        result_cache = cache_collection.delete_many({'cpf': CPF_TESTE})
        print(f"   ✅ {result_cache.deleted_count} cache(s) deletado(s)")
    else:
        print("   ℹ️  Nenhum cache encontrado")
    
    # 3. Deletar XMLs gerados desse CPF (na pasta Repositorio_XML)
    import os
    from pathlib import Path
    
    print(f"\n📁 Limpando XMLs gerados...")
    xml_dir = Path(__file__).parent / "Repositorio_XML" / "S2500"
    
    if xml_dir.exists():
        xml_files = list(xml_dir.glob(f"S2500_{CPF_TESTE}_*.xml"))
        if xml_files:
            for xml_file in xml_files:
                xml_file.unlink()
            print(f"   ✅ {len(xml_files)} arquivo(s) XML deletado(s)")
        else:
            print("   ℹ️  Nenhum arquivo XML encontrado")
    else:
        print("   ℹ️  Diretório XML não existe")
    
    # 4. Limpar arquivos de debug (opcional)
    print(f"\n📁 Limpando arquivos de debug...")
    debug_dir = Path(__file__).parent / "debug"
    
    if debug_dir.exists():
        debug_files = list(debug_dir.glob("debug_*.xml"))
        if debug_files:
            for debug_file in debug_files:
                debug_file.unlink()
            print(f"   ✅ {len(debug_files)} arquivo(s) de debug deletado(s)")
        else:
            print("   ℹ️  Nenhum arquivo de debug encontrado")
    else:
        print("   ℹ️  Diretório debug não existe")
    
    # Fechar conexão
    client.close()
    
    print("\n" + "=" * 60)
    print(f"🎉 LIMPEZA CONCLUÍDA - CPF {CPF_TESTE}")
    print("✅ Você pode recadastrar do zero no frontend!")
    print("=" * 60)

if __name__ == "__main__":
    resposta = input(f"⚠️  Deletar TODOS os dados do CPF {CPF_TESTE}? (s/n): ")
    if resposta.lower() == 's':
        main()
    else:
        print("❌ Operação cancelada")
