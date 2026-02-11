"""
Script para deletar drafts S-2500 do MongoDB
"""
from mongodb_config import get_sync_db

def list_drafts():
    """Lista todos os eventos S-2500"""
    db = get_sync_db()
    # Buscar em ambas as coleções
    drafts_s2500 = list(db.s2500_drafts.find().sort('createdAt', -1))
    events = list(db.esocial_events.find({'evento_tipo': 'S-2500'}).sort('created_at', -1))
    
    all_items = []
    
    print("\n" + "=" * 100)
    print(f"📋 s2500_drafts: {len(drafts_s2500)} | esocial_events: {len(events)}")
    print("=" * 100)
    
    if drafts_s2500:
        print("\n📁 S2500_DRAFTS:")
        for i, draft in enumerate(drafts_s2500, 1):
            draft_id = str(draft['_id'])
            cpf = draft.get('cpfTrab', 'N/A')
            processo = draft.get('nrProcTrab', 'N/A')
            status = draft.get('status', 'N/A')
            created = draft.get('createdAt', 'N/A')
            
            print(f"{i}. ID: {draft_id}")
            print(f"   CPF: {cpf} | Processo: {processo}")
            print(f"   Status: {status} | Criado: {created}")
            print("-" * 100)
            all_items.append(('draft', draft))
    
    if events:
        print("\n📧 ESOCIAL_EVENTS:")
        for i, event in enumerate(events, 1):
            event_id = str(event['_id'])
            evento_id = event.get('evento_id', 'N/A')
            status = event.get('status', 'N/A')
            created = event.get('created_at', 'N/A')
            
            print(f"{i}. ID: {event_id}")
            print(f"   Evento ID: {evento_id}")
            print(f"   Status: {status} | Criado: {created}")
            print("-" * 100)
            all_items.append(('event', event))
    
    if not all_items:
        print("❌ Nenhum registro encontrado")
    
    return all_items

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
    """Deleta eventos S-2500 por status (draft, generated, signed, sent, processed, rejected)"""
    db = get_sync_db()
    
    # Contar em ambas coleções
    count_drafts = db.s2500_drafts.count_documents({"status": status})
    count_events = db.esocial_events.count_documents({"evento_tipo": "S-2500", "status": status})
    total = count_drafts + count_events
    
    if total == 0:
        print(f"❌ Nenhum registro com status '{status}' encontrado")
        return
    
    print(f"\n⚠️  ATENÇÃO: Você vai deletar:")
    print(f"   - {count_drafts} da coleção s2500_drafts")
    print(f"   - {count_events} da coleção esocial_events")
    print(f"   TOTAL: {total} registro(s)")
    confirm = input("\nDigite 'SIM' para confirmar: ")
    
    if confirm.upper() != 'SIM':
        print("❌ Operação cancelada")
        return
    
    result_drafts = db.s2500_drafts.delete_many({"status": status})
    result_events = db.esocial_events.delete_many({"evento_tipo": "S-2500", "status": status})
    
    total_deleted = result_drafts.deleted_count + result_events.deleted_count
    print(f"\n✅ {total_deleted} registro(s) deletado(s) com sucesso!")
    print(f"   - s2500_drafts: {result_drafts.deleted_count}")
    print(f"   - esocial_events: {result_events.deleted_count}")

def delete_by_cpf_and_status(cpf: str = None, status: str = None):
    """Deleta eventos S-2500 por CPF e/ou STATUS"""
    db = get_sync_db()
    
    # Mapear status abreviados para completos
    status_map = {
        'G': 'generated',
        'D': 'draft',
        'A': 'signed',
        'S': 'sent',
        'PS': 'processed',
        'RJ': 'rejected',
        'E': 'error'
    }
    
    # Converter status se for abreviação
    if status and status.upper() in status_map:
        status_original = status
        status = status_map[status.upper()]
        print(f"✅ Status '{status_original}' convertido para '{status}'")
    
    # Construir filtros
    filter_drafts = {}
    filter_events = {"evento_tipo": "S-2500"}
    
    if cpf:
        cpf_limpo = cpf.replace('.', '').replace('-', '').replace('/', '')
        print(f"🔍 Buscando CPF: {cpf_limpo}")
        filter_drafts["cpfTrab"] = cpf_limpo
        filter_events["cpf"] = cpf_limpo
    
    if status:
        print(f"🔍 Buscando Status: {status}")
        filter_drafts["status"] = status
        filter_events["status"] = status
    
    print(f"\n🔎 Filtros aplicados:")
    print(f"   s2500_drafts: {filter_drafts if filter_drafts else 'TODOS'}")
    print(f"   esocial_events: {filter_events}")
    
    # Contar registros
    count_drafts = db.s2500_drafts.count_documents(filter_drafts) if filter_drafts else 0
    count_events = db.esocial_events.count_documents(filter_events)
    total = count_drafts + count_events
    
    if total == 0:
        print(f"\n❌ Nenhum registro encontrado com os filtros:")
        if cpf:
            print(f"   CPF: {cpf} (limpo: {cpf_limpo})")
        if status:
            print(f"   Status: {status}")
        
        # Debug: mostrar todos os CPFs disponíveis
        print("\n🔍 CPFs disponíveis na base:")
        all_cpfs = db.esocial_events.distinct("cpf", {"evento_tipo": "S-2500"})
        for c in all_cpfs[:10]:
            print(f"   - {c}")
        
        print("\n🔍 Status disponíveis na base:")
        all_status = db.esocial_events.distinct("status", {"evento_tipo": "S-2500"})
        for s in all_status:
            print(f"   - {s}")
        
        return
    
    # Listar registros que serão deletados
    print(f"\n📋 REGISTROS QUE SERÃO DELETADOS:")
    print("=" * 100)
    
    if count_drafts > 0:
        print(f"\n📁 S2500_DRAFTS ({count_drafts}):")
        drafts = list(db.s2500_drafts.find(filter_drafts))
        for i, d in enumerate(drafts, 1):
            print(f"{i}. CPF: {d.get('cpfTrab', 'N/A')} | Processo: {d.get('nrProcTrab', 'N/A')} | Status: {d.get('status', 'N/A')}")
    
    if count_events > 0:
        print(f"\n📧 ESOCIAL_EVENTS ({count_events}):")
        events = list(db.esocial_events.find(filter_events))
        for i, e in enumerate(events, 1):
            print(f"{i}. Evento: {e.get('evento_id', 'N/A')} | Status: {e.get('status', 'N/A')} | CPF: {e.get('cpf', 'N/A')}")
    
    print("=" * 100)
    print(f"\n⚠️  TOTAL: {total} registro(s)")
    confirm = input("\nDigite 'SIM' para confirmar a exclusão: ")
    
    if confirm.upper() != 'SIM':
        print("❌ Operação cancelada")
        return
    
    # Deletar
    result_drafts = db.s2500_drafts.delete_many(filter_drafts) if filter_drafts else type('obj', (object,), {'deleted_count': 0})()
    result_events = db.esocial_events.delete_many(filter_events)
    
    total_deleted = result_drafts.deleted_count + result_events.deleted_count
    print(f"\n✅ {total_deleted} registro(s) deletado(s) com sucesso!")
    print(f"   - s2500_drafts: {result_drafts.deleted_count}")
    print(f"   - esocial_events: {result_events.deleted_count}")

if __name__ == "__main__":
    print("\n🗑️  GERENCIADOR DE DRAFTS S-2500")
    print("=" * 100)
    
    while True:
        print("\nOpções:")
        print("1. Listar todos os registros")
        print("2. Deletar TODOS os registros")
        print("3. Deletar por ID")
        print("4. Deletar por STATUS (draft/generated/signed/sent/rejected)")
        print("5. Deletar por CPF e/ou STATUS (RECOMENDADO)")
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
        
        elif opcao == "5":
            print("\n🎯 DELETAR POR CPF E/OU STATUS")
            print("-" * 100)
            cpf = input("Digite o CPF (ou deixe vazio para todos): ").strip()
            print("\nStatus disponíveis:")
            print("  G = generated | D = draft | A = signed | S = sent | PS = processed | RJ = rejected")
            status = input("Digite o STATUS (ou deixe vazio para todos): ").strip()
            
            if not cpf and not status:
                print("❌ Você precisa informar pelo menos CPF ou STATUS!")
            else:
                delete_by_cpf_and_status(
                    cpf=cpf if cpf else None,
                    status=status if status else None
                )
        
        elif opcao == "0":
            print("\n👋 Saindo...")
            break
        
        else:
            print("\n❌ Opção inválida!")
