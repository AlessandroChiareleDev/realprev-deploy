"""
Teste de detecção das 3 alterações realizadas pelo usuário
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal
from esocial.comparador_dados import comparar_dados_s2501
import models

# Dados de teste
CPF_TRAB = "80804799253"
PROCESSO = "0000389-04.2025.5.08.0117"

def main():
    db = SessionLocal()
    
    try:
        print("="*70)
        print("TESTE DE DETECÇÃO DAS 3 ALTERAÇÕES REALIZADAS")
        print("="*70)
        
        # Buscar último XML gerado
        ultimo_xml = db.query(models.ReposWebService).filter(
            models.ReposWebService.cpfTrab == CPF_TRAB,
            models.ReposWebService.processo == PROCESSO
        ).order_by(models.ReposWebService.dtenvio.desc()).first()
        
        if not ultimo_xml:
            print("\n⚠️  Nenhum XML encontrado")
            return
        
        print(f"\n📄 Último XML:")
        print(f"   Arquivo: {ultimo_xml.xml_path}")
        print(f"   Data: {ultimo_xml.dtenvio.strftime('%d/%m/%Y %H:%M')}")
        
        # Construir caminho do XML
        xml_anterior_path = os.path.join(
            os.path.dirname(__file__),
            "Repositorio_XML",
            ultimo_xml.xml_path
        )
        
        # Executar comparação
        print(f"\n🔍 Comparando dados atuais (com suas alterações) vs XML anterior...")
        resultado = comparar_dados_s2501(CPF_TRAB, PROCESSO, db, xml_anterior_path)
        
        print(f"\n✓ Resultado:")
        print(f"   Tem alterações: {resultado['tem_alteracoes']}")
        print(f"   Total de diferenças: {len(resultado['diferencas'])}")
        
        if resultado['diferencas']:
            print(f"\n📝 Alterações detectadas:")
            for i, diff in enumerate(resultado['diferencas'], 1):
                print(f"   {i}. {diff}")
        
        print(f"\n📊 Resumo: {resultado['resumo']}")
        
        # Validação das 3 alterações esperadas
        print("\n" + "="*70)
        print("VALIDAÇÃO DAS ALTERAÇÕES ESPERADAS:")
        print("="*70)
        
        alteracoes_esperadas = [
            "InfoIR Previdência Oficial 13º",  # 40.73 → 40.75
            "IRRF CR 188951",                   # 0.00 → 20.00
            "Período 2024-07, CR 108251"        # 32.34 → 32.35
        ]
        
        for i, esperada in enumerate(alteracoes_esperadas, 1):
            encontrada = any(esperada in diff for diff in resultado['diferencas'])
            status = "✅" if encontrada else "❌"
            print(f"{status} Alteração {i}: {esperada}")
            if encontrada:
                diff_completa = [d for d in resultado['diferencas'] if esperada in d][0]
                print(f"     └─ {diff_completa}")
        
        print("\n" + "="*70)
        if len(resultado['diferencas']) == 3:
            print("✅ TESTE PASSOU: Todas as 3 alterações foram detectadas!")
        elif len(resultado['diferencas']) < 3:
            print(f"⚠️  AVISO: Apenas {len(resultado['diferencas'])} alteração(ões) detectada(s)")
            print("   Verifique se as alterações foram salvas no banco de dados")
        else:
            print(f"⚠️  AVISO: {len(resultado['diferencas'])} alterações detectadas (esperado: 3)")
        print("="*70)
        
    finally:
        db.close()

if __name__ == "__main__":
    main()
