"""
Teste de bloqueio de retificação sem alterações
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal
from esocial.comparador_dados import comparar_dados_s2501
import models

# Dados de teste
CPF_TRAB = "80804799253"  # Sem máscara
PROCESSO = "0000389-04.2025.5.08.0117"

def main():
    db = SessionLocal()
    
    try:
        print("="*70)
        print("TESTE DE BLOQUEIO - RETIFICAÇÃO SEM ALTERAÇÕES")
        print("="*70)
        
        # Buscar último XML gerado
        ultimo_xml = db.query(models.ReposWebService).filter(
            models.ReposWebService.cpfTrab == CPF_TRAB,
            models.ReposWebService.processo == PROCESSO
        ).order_by(models.ReposWebService.dtenvio.desc()).first()
        
        if not ultimo_xml:
            print("\n⚠️  Nenhum XML gerado anteriormente para este CPF/Processo")
            print("   Execute o teste de comparação primeiro.")
            return
        
        print(f"\n📄 Último XML gerado:")
        print(f"   Arquivo: {ultimo_xml.xml_path}")
        print(f"   Data: {ultimo_xml.dtenvio.strftime('%d/%m/%Y %H:%M')}")
        print(f"   Status: {ultimo_xml.status}")
        
        # Construir caminho do XML
        xml_anterior_path = os.path.join(
            os.path.dirname(__file__),
            "Repositorio_XML",
            ultimo_xml.xml_path
        )
        
        if not os.path.exists(xml_anterior_path):
            print(f"\n❌ Arquivo XML não encontrado: {xml_anterior_path}")
            return
        
        # Executar comparação
        print(f"\n🔍 Comparando dados atuais com último XML gerado...")
        resultado = comparar_dados_s2501(CPF_TRAB, PROCESSO, db, xml_anterior_path)
        
        print(f"\n✓ Resultado da comparação:")
        print(f"   Tem alterações: {resultado['tem_alteracoes']}")
        print(f"   Resumo: {resultado['resumo']}")
        print(f"   Diferenças detectadas: {len(resultado['diferencas'])}")
        
        if resultado['diferencas']:
            print(f"\n📝 Diferenças:")
            for i, diff in enumerate(resultado['diferencas'][:5], 1):
                print(f"   {i}. {diff}")
            if len(resultado['diferencas']) > 5:
                print(f"   ... e mais {len(resultado['diferencas']) - 5}")
        
        # Resultado final
        print("\n" + "="*70)
        if resultado['tem_alteracoes']:
            print("✅ TESTE FALHOU: Sistema detectou alterações (mas não deveria!)")
            print("   → Há um problema na lógica de comparação")
        else:
            print("✅ TESTE PASSOU: Nenhuma alteração detectada")
            print("   → Sistema bloqueará corretamente nova geração de XML")
            print("   → Usuário será notificado que precisa fazer alterações primeiro")
        print("="*70)
        
    finally:
        db.close()

if __name__ == "__main__":
    main()
