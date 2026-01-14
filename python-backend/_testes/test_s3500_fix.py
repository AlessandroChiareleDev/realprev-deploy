"""
Teste rápido para verificar a correção do S-3500
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from esocial.xml_generator import generate_s3500_xml
from esocial.xml_validator import validate_xml_structure
from database import SessionLocal


def test_s3500_com_validacao():
    """
    Testa geração de XML S-3500 e validação
    """
    print("\n" + "="*80)
    print("TESTE: Geração S-3500 com Validação Corrigida")
    print("="*80)
    
    db = SessionLocal()
    try:
        # Dados do evento a ser excluído
        tp_evento = "S-2501"
        nr_rec_evt = "1.1.1234567890123456789"
        nr_proc_trab = "00001234520195020001"
        per_apur_pgto = "2023-08"
        ide_seq_proc = "1"
        
        # Gerar XML
        print("\n1️⃣ Gerando XML S-3500...")
        xml_string, dados = generate_s3500_xml(
            tp_evento=tp_evento,
            nr_rec_evt=nr_rec_evt,
            nr_proc_trab=nr_proc_trab,
            per_apur_pgto=per_apur_pgto,
            ide_seq_proc=ide_seq_proc,
            db=db
        )
        print("✅ XML gerado com sucesso!")
        
        # Validar estrutura
        print("\n2️⃣ Validando estrutura do XML...")
        validation_result = validate_xml_structure(xml_string)
        
        print(f"\nResultado da validação:")
        print(f"  Tipo: {type(validation_result)}")
        print(f"  Válido: {validation_result.get('valido')}")
        print(f"  Evento Tipo: {validation_result.get('evento_tipo')}")
        print(f"  Evento ID: {validation_result.get('evento_id')}")
        
        if validation_result.get('valido'):
            print("\n✅ XML válido!")
        else:
            print(f"\n❌ XML inválido: {validation_result.get('erro')}")
        
        # Simular resposta do endpoint
        print("\n3️⃣ Simulando resposta do endpoint...")
        response = {
            "success": True,
            "message": f"XML S-3500 gerado com sucesso para exclusão do evento {tp_evento}",
            "evento_id": dados.get("evento_id"),
            "validacao": validation_result,
            "dados": {
                "tp_evento": tp_evento,
                "nr_rec_evt": nr_rec_evt,
                "nr_proc_trab": nr_proc_trab,
            }
        }
        
        print("\nResposta do endpoint:")
        import json
        print(json.dumps(response, indent=2, ensure_ascii=False))
        
        print("\n✅ Teste concluído com sucesso!")
        
    except Exception as e:
        print(f"\n❌ Erro: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    test_s3500_com_validacao()
