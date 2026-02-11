#!/usr/bin/env python3
"""
Script para remover infoAgNocivo quando grauExp=1 no MongoDB
Problema: eSocial rejeita com erro 609 quando grauExp=1 está presente
Solução: Remover completamente a tag quando grauExp=1 (não ensejador)
"""
from pymongo import MongoClient
from bson import ObjectId
import sys

DRAFT_ID = "6980f323fe788c65b6419d81"

def main():
    print("🔧 Conectando ao MongoDB...")
    client = MongoClient('mongodb://localhost:27017')
    db = client['esocial_system']
    collection = db.s2500_drafts
    
    # Buscar draft (converter string para ObjectId se necessário)
    try:
        draft_id = ObjectId(DRAFT_ID)
    except:
        draft_id = DRAFT_ID
    
    draft = collection.find_one({'_id': draft_id})
    if not draft:
        print(f"❌ Draft {DRAFT_ID} não encontrado")
        sys.exit(1)
    
    print(f"✅ Draft encontrado: CPF {draft.get('cpfTrab')}")
    
    # Navegar até infoAgNocivo
    try:
        form_data = draft.get('formData', {})
        info_contr = form_data.get('infoContr', {})
        ide_estab = info_contr.get('ideEstab', {})
        
        if not ide_estab or not isinstance(ide_estab, dict):
            print("❌ Estrutura ideEstab não encontrada")
            sys.exit(1)
        
        info_vlr = ide_estab.get('infoVlr', {})
        if not info_vlr or not isinstance(info_vlr, dict):
            print("❌ Estrutura infoVlr não encontrada")
            sys.exit(1)
        
        ide_periodo = info_vlr.get('idePeriodo', [])
        if not ide_periodo or not isinstance(ide_periodo, list) or len(ide_periodo) == 0:
            print("❌ Estrutura idePeriodo não encontrada")
            sys.exit(1)
        
        base_calculo = ide_periodo[0].get('baseCalculo', {})
        if not base_calculo:
            print("❌ Estrutura baseCalculo não encontrada")
            sys.exit(1)
        
        info_ag_nocivo = base_calculo.get('infoAgNocivo', {})
        if not info_ag_nocivo:
            print("⚠️  infoAgNocivo já não existe no draft")
            sys.exit(0)
        
        grau_exp = info_ag_nocivo.get('grauExp', '')
        print(f"📊 grauExp atual: {grau_exp}")
        
        if grau_exp == "1":
            print("🗑️  grauExp=1 detectado! Removendo infoAgNocivo...")
            
            # Remover infoAgNocivo do baseCalculo
            base_calculo.pop('infoAgNocivo', None)
            
            # Atualizar draft no MongoDB
            result = collection.update_one(
                {'_id': draft_id},
                {
                    '$set': {
                        'formData.infoContr.ideEstab.infoVlr.idePeriodo.0.baseCalculo': base_calculo,
                        'status': 'draft',  # Resetar status
                        'signed_xml': None,
                        'xml_path': None,
                        'signed_at': None,
                        'sent_at': None,
                        'protocolo': None,
                        'recibo': None,
                        'ocorrencias': None
                    }
                }
            )
            
            if result.modified_count > 0:
                print(f"✅ infoAgNocivo removido! Documentos modificados: {result.modified_count}")
                print("✅ Cache limpo - XML será regerado sem infoAgNocivo")
            else:
                print("⚠️  Nenhum documento foi modificado")
        else:
            print(f"ℹ️  grauExp={grau_exp} - mantendo infoAgNocivo")
    
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    client.close()
    print("🎉 Concluído!")

if __name__ == "__main__":
    main()
