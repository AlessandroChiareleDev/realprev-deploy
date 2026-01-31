"""
Script para deletar drafts S-2500 do MongoDB
"""
from mongodb_config import get_sync_db

def list_drafts():
    """Lista todos os drafts S-2500"""
    db = get_sync_db()
    drafts = list(db.s2500_drafts.find().sort('createdAt', -1))
    
    if not drafts:
        print("❌ Nenhum draft encontrado")
        return []
    
    print("\n" + "=" * 100)
    print(f"📋 TOTAL DE DRAFTS: {len(drafts)}")
    print("=" * 100)
    
    for i, draft in enumerate(drafts, 1):
        draft_id = str(draft['_id'])
        cpf = draft.get('cpfTrab', 'N/A')
        processo = draft.get('nrProcTrab', 'N/A')
        status = draft.get('status', 'N/A')
        created = draft.get('createdAt', 'N/A')
        
        print(f"{i}. ID: {draft_id}")
        print(f"   CPF: {cpf} | Processo: {processo}")
        print(f"   Status: {status} | Criado: {created}")
        print("-" * 100)
    
    return drafts

def delete_all_drafts():
    """Deleta TODOS os drafts S-2500"""
    db = get_sync_db()
    
    # Contar antes
    count_before = db.s2500_drafts.count_documents({})
    
    if count_before == 0:
        print("❌ Nenhum draft para deletar")
        return
    
    print(f"\n⚠️  ATENÇÃO: Você vai deletar {count_before} draft(s)")
    confirm = input("Digite 'SIM' para confirmar: ")
    
    if confirm.upper() != 'SIM':
        print("❌ Operação cancelada")
        return
    
    # Deletar todos
    result = db.s2500_drafts.delete_many({})
    
    print(f"\n✅ {result.deleted_count} draft(s) deletado(s) com sucesso!")

def delete_by_id(draft_id: str):
    """Deleta um draft específico pelo ID"""
    from bson import ObjectId
    
    db = get_sync_db()
    
    try:
        result = db.s2500_drafts.delete_one({"_id": ObjectId(draft_id)})
        
        if result.deleted_count > 0:
            print(f"✅ Draft {draft_id} deletado com sucesso!")
        else:
            print(f"❌ Draft {draft_id} não encontrado")
    except Exception as e:
        print(f"❌ Erro ao deletar: {e}")

def delete_by_status(status: str):
    """Deleta drafts por status (draft, generated, signed, sent, processed, rejected)"""
    db = get_sync_db()
    
    count = db.s2500_drafts.count_documents({"status": status})
    
    if count == 0:
        print(f"❌ Nenhum draft com status '{status}' encontrado")
        return
    
    print(f"\n⚠️  ATENÇÃO: Você vai deletar {count} draft(s) com status '{status}'")
    confirm = input("Digite 'SIM' para confirmar: ")
    
    if confirm.upper() != 'SIM':
        print("❌ Operação cancelada")
        return
    
    result = db.s2500_drafts.delete_many({"status": status})
    print(f"\n✅ {result.deleted_count} draft(s) deletado(s) com sucesso!")

if __name__ == "__main__":
    print("\n🗑️  GERENCIADOR DE DRAFTS S-2500")
    print("=" * 100)
    
    while True:
        print("\nOpções:")
        print("1. Listar todos os drafts")
        print("2. Deletar TODOS os drafts")
        print("3. Deletar por ID")
        print("4. Deletar por STATUS (draft/generated/signed/sent/rejected)")
        print("0. Sair")
        
        opcao = input("\nEscolha uma opção: ")
        
        if opcao == "1":
            list_drafts()
        
        elif opcao == "2":
            delete_all_drafts()
        
        elif opcao == "3":
            drafts = list_drafts()
            if drafts:
                draft_id = input("\nDigite o ID do draft (ObjectId completo): ")
                delete_by_id(draft_id)
        
        elif opcao == "4":
            print("\nStatus disponíveis: draft, generated, signed, sent, processed, rejected")
            status = input("Digite o status: ")
            delete_by_status(status)
        
        elif opcao == "0":
            print("\n👋 Saindo...")
            break
        
        else:
            print("\n❌ Opção inválida!")
