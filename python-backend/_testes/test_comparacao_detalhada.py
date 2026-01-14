"""
Teste de comparação detalhada campo a campo
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal
from esocial.comparador_dados import comparar_dados_s2501

# Dados de teste
CPF_TRAB = "808.047.992-53"
PROCESSO = "0000389-04.2025.5.08.0117"

def main():
    db = SessionLocal()
    
    try:
        print("="*60)
        print("TESTE DE COMPARAÇÃO DETALHADA - CAMPO A CAMPO")
        print("="*60)
        
        # Executar comparação
        resultado = comparar_dados_s2501(CPF_TRAB, PROCESSO, db)
        
        print(f"\n✓ Tem alterações: {resultado['tem_alteracoes']}")
        print(f"\n📊 Resumo: {resultado['resumo']}")
        
        print(f"\n📝 Diferenças detectadas ({len(resultado['diferencas'])}):")
        for i, diff in enumerate(resultado['diferencas'], 1):
            print(f"  {i}. {diff}")
        
        if resultado['detalhes']:
            print(f"\n📈 Detalhes:")
            for chave, valor in resultado['detalhes'].items():
                print(f"  • {chave}: {valor}")
        
        # Resultado final
        print("\n" + "="*60)
        if resultado['tem_alteracoes']:
            print("✅ RESULTADO: ALTERAÇÕES DETECTADAS")
            print("   → Retificação é necessária e válida")
        else:
            print("⚠️  RESULTADO: NENHUMA ALTERAÇÃO DETECTADA")
            print("   → Retificação pode ser desnecessária")
        print("="*60)
        
    finally:
        db.close()

if __name__ == "__main__":
    main()
