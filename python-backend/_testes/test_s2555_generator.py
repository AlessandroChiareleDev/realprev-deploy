"""
Teste para geração de XML S-2555
"""

from esocial.s2555_generator import S2555Generator, gerar_s2555_de_processo
import os


def test_gerar_s2555():
    """Testa a geração de XML S-2555"""
    
    print("=" * 80)
    print("🧪 Teste de Geração XML S-2555 - Consolidação de Tributos")
    print("=" * 80)
    
    # Dados de teste
    dados_teste = {
        'cpf_trab': '01400756669',
        'processo': '0010523-63.2023.5.03.0032',
        'per_apur_pgto': '2026-01',
        'tp_insc': '1',
        'nr_insc': '12345678000190',
        'tp_amb': '2'
    }
    
    print("\n📋 Dados do Teste:")
    for key, value in dados_teste.items():
        print(f"   {key}: {value}")
    
    # Teste 1: Validação de dados
    print("\n" + "-" * 80)
    print("Teste 1: Validação de Dados")
    print("-" * 80)
    
    generator = S2555Generator()
    valido, erro = generator.validar_dados(dados_teste)
    
    if valido:
        print("✅ Dados válidos!")
    else:
        print(f"❌ Erro na validação: {erro}")
        return
    
    # Teste 2: Geração de XML
    print("\n" + "-" * 80)
    print("Teste 2: Geração do XML")
    print("-" * 80)
    
    try:
        xml_content = generator.gerar_xml(dados_teste)
        print("✅ XML gerado com sucesso!")
        print(f"\n📄 Tamanho do XML: {len(xml_content)} bytes")
        print("\n📝 Conteúdo do XML:")
        print(xml_content)
    except Exception as e:
        print(f"❌ Erro ao gerar XML: {e}")
        return
    
    # Teste 3: Salvamento do arquivo
    print("\n" + "-" * 80)
    print("Teste 3: Salvamento do Arquivo")
    print("-" * 80)
    
    try:
        filepath = generator.salvar_xml(
            xml_content,
            dados_teste['cpf_trab'],
            dados_teste['processo']
        )
        print(f"✅ Arquivo salvo: {filepath}")
        
        # Verificar se arquivo existe
        if os.path.exists(filepath):
            file_size = os.path.getsize(filepath)
            print(f"✅ Arquivo existe ({file_size} bytes)")
        else:
            print("❌ Arquivo não foi criado")
            
    except Exception as e:
        print(f"❌ Erro ao salvar arquivo: {e}")
        return
    
    # Teste 4: Função auxiliar completa
    print("\n" + "-" * 80)
    print("Teste 4: Função Auxiliar Completa")
    print("-" * 80)
    
    resultado = gerar_s2555_de_processo(
        cpf_trab='01400756669',
        processo='0010523-63.2023.5.03.0032',
        per_apur_pgto='2026-01',
        tp_insc='1',
        nr_insc='12345678000190',
        tp_amb='2'
    )
    
    if resultado['sucesso']:
        print("✅ Geração completa bem-sucedida!")
        print(f"   Arquivo: {resultado['xml_path']}")
        print(f"   Mensagem: {resultado['mensagem']}")
    else:
        print(f"❌ Erro: {resultado['erro']}")
    
    # Teste 5: Validação de campos obrigatórios
    print("\n" + "-" * 80)
    print("Teste 5: Validação de Campos Obrigatórios")
    print("-" * 80)
    
    dados_invalidos = {
        'cpf_trab': '',  # Campo vazio
        'processo': '0010523-63.2023.5.03.0032',
        'per_apur_pgto': '2026-01',
        'tp_insc': '1',
        'nr_insc': '12345678000190'
    }
    
    valido, erro = generator.validar_dados(dados_invalidos)
    if not valido:
        print(f"✅ Validação detectou erro corretamente: {erro}")
    else:
        print("❌ Validação deveria ter falhado")
    
    # Teste 6: Validação de formato de período
    print("\n" + "-" * 80)
    print("Teste 6: Validação de Formato de Período")
    print("-" * 80)
    
    dados_periodo_invalido = {
        'cpf_trab': '01400756669',
        'processo': '0010523-63.2023.5.03.0032',
        'per_apur_pgto': '202601',  # Formato errado
        'tp_insc': '1',
        'nr_insc': '12345678000190'
    }
    
    valido, erro = generator.validar_dados(dados_periodo_invalido)
    if not valido:
        print(f"✅ Validação de período detectou erro: {erro}")
    else:
        print("❌ Validação deveria ter falhado")
    
    print("\n" + "=" * 80)
    print("🎉 Todos os testes concluídos!")
    print("=" * 80)


if __name__ == "__main__":
    test_gerar_s2555()
