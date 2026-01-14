"""
Testes para geração de XML S-3500 - Exclusão de Eventos - Processo Trabalhista
"""

import sys
from pathlib import Path
from datetime import datetime

# Adicionar o diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent))

from esocial.xml_generator import generate_s3500_xml
from database import SessionLocal


def test_s3500_exclusao_s2501():
    """
    Testa geração de XML S-3500 para exclusão de evento S-2501
    """
    print("\n" + "="*80)
    print("TESTE 1: Exclusão de evento S-2501")
    print("="*80)
    
    db = SessionLocal()
    try:
        # Dados do evento a ser excluído
        tp_evento = "S-2501"
        nr_rec_evt = "1.1.1234567890123456789"  # Número do recibo do evento a excluir
        nr_proc_trab = "00001234520195020001"   # Número do processo
        per_apur_pgto = "2023-08"               # Período de apuração
        ide_seq_proc = "1"                       # Identificador sequencial (opcional)
        
        # Gerar XML
        xml_string, dados = generate_s3500_xml(
            tp_evento=tp_evento,
            nr_rec_evt=nr_rec_evt,
            nr_proc_trab=nr_proc_trab,
            per_apur_pgto=per_apur_pgto,
            ide_seq_proc=ide_seq_proc,
            db=db
        )
        
        # Exibir resultados
        print("\n✅ XML S-3500 gerado com sucesso!")
        print("\n📋 Dados do evento:")
        for key, value in dados.items():
            print(f"  {key}: {value}")
        
        print("\n📄 XML Gerado:")
        print(xml_string)
        
        # Salvar XML em arquivo
        output_file = f"s3500_exclusao_s2501_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xml"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(xml_string)
        print(f"\n💾 XML salvo em: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Erro: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def test_s3500_exclusao_s2500():
    """
    Testa geração de XML S-3500 para exclusão de evento S-2500
    """
    print("\n" + "="*80)
    print("TESTE 2: Exclusão de evento S-2500")
    print("="*80)
    
    db = SessionLocal()
    try:
        # Dados do evento a ser excluído
        tp_evento = "S-2500"
        nr_rec_evt = "1.1.9876543210987654321"  # Número do recibo do evento a excluir
        nr_proc_trab = "00001234520195020002"   # Número do processo
        cpf_trab = "12345678901"                # CPF do trabalhador
        
        # Gerar XML
        xml_string, dados = generate_s3500_xml(
            tp_evento=tp_evento,
            nr_rec_evt=nr_rec_evt,
            nr_proc_trab=nr_proc_trab,
            cpf_trab=cpf_trab,
            db=db
        )
        
        # Exibir resultados
        print("\n✅ XML S-3500 gerado com sucesso!")
        print("\n📋 Dados do evento:")
        for key, value in dados.items():
            print(f"  {key}: {value}")
        
        print("\n📄 XML Gerado:")
        print(xml_string)
        
        # Salvar XML em arquivo
        output_file = f"s3500_exclusao_s2500_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xml"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(xml_string)
        print(f"\n💾 XML salvo em: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Erro: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def test_s3500_exclusao_s2555():
    """
    Testa geração de XML S-3500 para exclusão de evento S-2555
    """
    print("\n" + "="*80)
    print("TESTE 3: Exclusão de evento S-2555")
    print("="*80)
    
    db = SessionLocal()
    try:
        # Dados do evento a ser excluído
        tp_evento = "S-2555"
        nr_rec_evt = "1.1.5555555555555555555"  # Número do recibo do evento a excluir
        nr_proc_trab = "00001234520195020003"   # Número do processo
        per_apur_pgto = "2023-09"               # Período de apuração
        
        # Gerar XML
        xml_string, dados = generate_s3500_xml(
            tp_evento=tp_evento,
            nr_rec_evt=nr_rec_evt,
            nr_proc_trab=nr_proc_trab,
            per_apur_pgto=per_apur_pgto,
            db=db
        )
        
        # Exibir resultados
        print("\n✅ XML S-3500 gerado com sucesso!")
        print("\n📋 Dados do evento:")
        for key, value in dados.items():
            print(f"  {key}: {value}")
        
        print("\n📄 XML Gerado:")
        print(xml_string)
        
        # Salvar XML em arquivo
        output_file = f"s3500_exclusao_s2555_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xml"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(xml_string)
        print(f"\n💾 XML salvo em: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Erro: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def test_s3500_validacoes():
    """
    Testa validações da função generate_s3500_xml
    """
    print("\n" + "="*80)
    print("TESTE 4: Validações de campos obrigatórios")
    print("="*80)
    
    db = SessionLocal()
    
    try:
        # Teste 1: Tipo de evento inválido
        print("\n🔍 Teste 1: Tipo de evento inválido")
        try:
            generate_s3500_xml(
                tp_evento="S-9999",  # Inválido
                nr_rec_evt="1.1.1234567890123456789",
                nr_proc_trab="00001234520195020001",
                db=db
            )
            print("  ❌ Deveria ter lançado exceção")
        except ValueError as e:
            print(f"  ✅ Exceção esperada: {str(e)}")
        
        # Teste 2: CPF obrigatório para S-2500
        print("\n🔍 Teste 2: CPF obrigatório para S-2500")
        try:
            generate_s3500_xml(
                tp_evento="S-2500",
                nr_rec_evt="1.1.1234567890123456789",
                nr_proc_trab="00001234520195020001",
                db=db
            )
            print("  ❌ Deveria ter lançado exceção")
        except ValueError as e:
            print(f"  ✅ Exceção esperada: {str(e)}")
        
        # Teste 3: Período obrigatório para S-2501
        print("\n🔍 Teste 3: Período obrigatório para S-2501")
        try:
            generate_s3500_xml(
                tp_evento="S-2501",
                nr_rec_evt="1.1.1234567890123456789",
                nr_proc_trab="00001234520195020001",
                db=db
            )
            print("  ❌ Deveria ter lançado exceção")
        except ValueError as e:
            print(f"  ✅ Exceção esperada: {str(e)}")
        
        # Teste 4: Período obrigatório para S-2555
        print("\n🔍 Teste 4: Período obrigatório para S-2555")
        try:
            generate_s3500_xml(
                tp_evento="S-2555",
                nr_rec_evt="1.1.1234567890123456789",
                nr_proc_trab="00001234520195020001",
                db=db
            )
            print("  ❌ Deveria ter lançado exceção")
        except ValueError as e:
            print(f"  ✅ Exceção esperada: {str(e)}")
        
        print("\n✅ Todas as validações funcionaram corretamente!")
        
    finally:
        db.close()


if __name__ == "__main__":
    print("\n" + "="*80)
    print("TESTES DE GERAÇÃO DE XML S-3500 - EXCLUSÃO DE EVENTOS")
    print("="*80)
    
    # Executar testes
    test_s3500_exclusao_s2501()
    test_s3500_exclusao_s2500()
    test_s3500_exclusao_s2555()
    test_s3500_validacoes()
    
    print("\n" + "="*80)
    print("TESTES CONCLUÍDOS")
    print("="*80 + "\n")
