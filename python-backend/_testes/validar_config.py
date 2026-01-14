"""
Script de validação da configuração do sistema
Verifica se todas as configurações estão corretas antes de usar em produção
"""

from config import (
    ESOCIAL_AMBIENTE, 
    ESOCIAL_TP_AMB, 
    get_ambiente_info,
    validar_configuracao,
    SECRET_KEY,
    SCHEDULER_INTERVAL_MINUTES,
    SCHEDULER_ALERT_DAYS
)

def main():
    print("=" * 60)
    print("🔍 VALIDAÇÃO DE CONFIGURAÇÃO DO SISTEMA eSocial")
    print("=" * 60)
    
    # Informações do ambiente
    info = get_ambiente_info()
    
    print(f"\n📋 AMBIENTE CONFIGURADO:")
    print(f"   Ambiente: {info['ambiente'].upper()}")
    print(f"   Tipo (tpAmb XML): {info['tp_amb']}")
    print(f"   É Produção? {'SIM ⚠️' if info['producao'] else 'NÃO ✅'}")
    
    print(f"\n🌐 URLs DOS WEBSERVICES:")
    print(f"   Envio: {info['urls']['envio']}")
    print(f"   Consulta: {info['urls']['consulta']}")
    
    print(f"\n⏰ SCHEDULER S-5501:")
    print(f"   Intervalo: {SCHEDULER_INTERVAL_MINUTES} minutos")
    print(f"   Alerta após: {SCHEDULER_ALERT_DAYS} dias")
    
    print(f"\n🔐 SEGURANÇA:")
    if SECRET_KEY == 'sua-chave-secreta-aqui-mude-em-producao':
        print(f"   Secret Key: ❌ PADRÃO - ALTERE EM PRODUÇÃO!")
    else:
        print(f"   Secret Key: ✅ Configurada ({len(SECRET_KEY)} caracteres)")
    
    # Validações
    print(f"\n✅ VALIDAÇÕES:")
    erros = validar_configuracao()
    
    if erros:
        print("   ❌ PROBLEMAS ENCONTRADOS:")
        for erro in erros:
            print(f"      - {erro}")
    else:
        print("   ✅ Todas as validações passaram!")
    
    # Avisos específicos para produção
    if info['producao']:
        print(f"\n⚠️  ATENÇÃO - MODO PRODUÇÃO ATIVO:")
        print(f"   ⚠️  XMLs serão gerados com tpAmb=1 (Produção)")
        print(f"   ⚠️  Eventos enviados terão impacto legal/fiscal")
        print(f"   ⚠️  Certifique-se de usar certificado de produção")
        print(f"   ⚠️  Verifique se o banco de dados é o correto")
    else:
        print(f"\n✅ MODO HOMOLOGAÇÃO:")
        print(f"   ✅ Seguro para testes")
        print(f"   ✅ Sem impacto legal/fiscal")
    
    print("\n" + "=" * 60)
    
    # Resultado final
    if erros:
        print("❌ CONFIGURAÇÃO COM PROBLEMAS - CORRIJA ANTES DE USAR")
        return 1
    else:
        print("✅ CONFIGURAÇÃO VALIDADA COM SUCESSO")
        return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())
