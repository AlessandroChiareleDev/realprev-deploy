"""
Ver resposta S-5501 completa do MongoDB
"""
import asyncio
from mongodb_config import get_database

async def main():
    db = await get_database()
    
    # Buscar último draft
    draft = await db.s2500_drafts.find_one(
        {"_id": "698126d0b732213a214e44de"}
    )
    
    if not draft:
        print("❌ Draft não encontrado")
        return
    
    print(f"\n📋 DRAFT: {draft.get('_id')}")
    print(f"Status: {draft.get('status')}")
    print(f"Protocolo: {draft.get('protocolo_envio')}")
    
    # Verificar se tem dados do S-5501
    s5501 = draft.get("s5501_response", {})
    
    if not s5501:
        print("\n❌ Sem resposta S-5501 no draft")
        return
    
    print(f"\n{'='*80}")
    print("RESPOSTA S-5501 COMPLETA")
    print(f"{'='*80}\n")
    
    import json
    print(json.dumps(s5501, indent=2, ensure_ascii=False))
    
    # Se tiver XML raw
    if "xml_raw" in s5501:
        print(f"\n{'='*80}")
        print("XML RAW S-5501")
        print(f"{'='*80}\n")
        print(s5501["xml_raw"])

if __name__ == "__main__":
    asyncio.run(main())
