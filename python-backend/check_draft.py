from mongodb_config import get_sync_db

db = get_sync_db()
draft = list(db.s2500_drafts.find().sort('createdAt', -1).limit(1))[0]

print('=' * 70)
print(f"CPF: {draft.get('cpfTrab')}")
print(f"Processo: {draft.get('nrProcTrab')}")  
print(f"Status: {draft.get('status')}")
print(f"Protocolo: {draft.get('protocolo')}")
print(f"S5501 XML: {'SIM' if draft.get('s5501_xml') else 'NÃO'}")
print(f"Sent_at: {draft.get('sent_at')}")
print(f"Created: {draft.get('createdAt')}")
print('=' * 70)
print('OCORRÊNCIAS:')
print(draft.get('ocorrencias', '(vazio)'))
