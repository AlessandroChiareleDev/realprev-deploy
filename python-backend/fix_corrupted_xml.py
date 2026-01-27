"""
Script de correção para XMLs corrompidos no MongoDB
Usado quando xmlGerado virou dict por causa do bug do spread operator
"""

import sys
from mongodb_config import get_sync_db
from pymongo import UpdateOne

def fix_corrupted_xmls():
    """
    Detecta e corrige xmlGerado que virou dict no MongoDB
    """
    mongo_db = get_sync_db()
    if mongo_db is None:
        print("❌ MongoDB não disponível")
        return
    
    collection = mongo_db.s2500_drafts
    
    # Buscar todos os drafts
    drafts = list(collection.find({}))
    print(f"📊 Encontrados {len(drafts)} drafts")
    
    fixed_count = 0
    corrupted_count = 0
    
    for draft in drafts:
        draft_id = str(draft["_id"])
        form_data = draft.get("formData", {})
        xml_gerado = form_data.get("xmlGerado")
        
        if xml_gerado and isinstance(xml_gerado, dict):
            corrupted_count += 1
            print(f"\n🔧 Draft corrompido: {draft_id}")
            print(f"   xmlGerado é dict com {len(xml_gerado)} chaves")
            
            # Verificar se é dict com índices numéricos
            if all(k.isdigit() for k in xml_gerado.keys()):
                try:
                    # Reconstruir string
                    max_index = max(int(k) for k in xml_gerado.keys())
                    chars = [''] * (max_index + 1)
                    for k, v in xml_gerado.items():
                        chars[int(k)] = v
                    xml_string = ''.join(chars)
                    
                    # Verificar se é XML válido
                    if '<?xml' in xml_string and '</eSocial>' in xml_string:
                        # Corrigir no MongoDB
                        form_data["xmlGerado"] = xml_string
                        collection.update_one(
                            {"_id": draft["_id"]},
                            {"$set": {"formData": form_data}}
                        )
                        fixed_count += 1
                        print(f"   ✅ Corrigido! XML tem {len(xml_string)} caracteres")
                    else:
                        print(f"   ⚠️ Reconstruído mas não parece XML válido")
                        
                except Exception as e:
                    print(f"   ❌ Erro ao reconstruir: {e}")
            else:
                print(f"   ⚠️ Dict não tem índices numéricos - pode ser outro problema")
    
    print(f"\n{'='*60}")
    print(f"📊 RESUMO:")
    print(f"   Drafts corrompidos: {corrupted_count}")
    print(f"   Drafts corrigidos: {fixed_count}")
    print(f"{'='*60}")

if __name__ == "__main__":
    print("🔧 Script de Correção de XMLs Corrompidos")
    print("="*60)
    
    confirm = input("\n⚠️  Este script irá modificar dados no MongoDB.\nDeseja continuar? (s/N): ")
    
    if confirm.lower() == 's':
        fix_corrupted_xmls()
    else:
        print("❌ Operação cancelada")
