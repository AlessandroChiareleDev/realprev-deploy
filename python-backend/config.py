"""
Configurações centralizadas do sistema eSocial
Facilita migração entre ambientes (homologação/produção)
"""
import os

# ========================================
# CONFIGURAÇÃO DO AMBIENTE eSocial
# ========================================
# Valores possíveis:
#   'homologacao' - Ambiente de testes (padrão)
#   'producao_restrita' - Produção para grupos específicos (Grupo 1)
#   'producao' - Produção completa
#
# Para alterar: defina a variável de ambiente ESOCIAL_AMBIENTE
# Exemplo Windows: set ESOCIAL_AMBIENTE=producao_restrita
# Exemplo Linux: export ESOCIAL_AMBIENTE=producao_restrita
# ========================================

ESOCIAL_AMBIENTE = os.getenv('ESOCIAL_AMBIENTE', 'producao_restrita')

# Tipo de ambiente para XMLs (conforme tabela eSocial)
# 1 = Produção
# 2 = Homologação/Pré-produção/Produção Restrita
ESOCIAL_TP_AMB = "1" if ESOCIAL_AMBIENTE == 'producao' else "2"

# ========================================
# URLs dos WebServices eSocial
# ========================================
ESOCIAL_URLS = {
    'producao': {
        'envio': 'https://webservices.producao.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc',
        'consulta': 'https://webservices.producao.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc'
    },
    'producao_restrita': {
        'envio': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc',
        'consulta': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc'
    },
    'homologacao': {
        'envio': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc',
        'consulta': 'https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/consultarloteeventos/WsConsultarLoteEventos.svc'
    }
}

# ========================================
# CONFIGURAÇÕES DO BANCO DE DADOS
# ========================================
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./esocial.db')

# ========================================
# CONFIGURAÇÕES DE SEGURANÇA
# ========================================
# Chave secreta para criptografia de senhas de certificados
# IMPORTANTE: Em produção, use uma chave forte e única
# Gere com: python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY = os.getenv('SECRET_KEY', 'a_very_secret_key_that_should_be_in_env_var')

# Chave para JWT (tokens de autenticação)
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', SECRET_KEY)
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = 60 * 24  # 24 horas

# ========================================
# CONFIGURAÇÕES DO SCHEDULER
# ========================================
# Intervalo de verificação automática de S-5501 (em minutos)
SCHEDULER_INTERVAL_MINUTES = int(os.getenv('SCHEDULER_INTERVAL_MINUTES', '15'))

# Tempo máximo de espera por S-5501 antes de alertar (em dias)
SCHEDULER_ALERT_DAYS = int(os.getenv('SCHEDULER_ALERT_DAYS', '3'))

# ========================================
# CONFIGURAÇÕES DE LOG
# ========================================
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_MAX_BYTES = 100 * 1024  # 100KB por arquivo
LOG_BACKUP_COUNT = 2  # Manter 2 backups

# ========================================
# CONFIGURAÇÕES DE ARQUIVOS
# ========================================
REPOSITORIO_XML_PATH = os.getenv('REPOSITORIO_XML_PATH', 'Repositorio_XML')

# ========================================
# FUNÇÕES AUXILIARES
# ========================================
def get_ambiente_info():
    """Retorna informações sobre o ambiente atual"""
    return {
        'ambiente': ESOCIAL_AMBIENTE,
        'tp_amb': ESOCIAL_TP_AMB,
        'producao': ESOCIAL_AMBIENTE in ['producao', 'producao_restrita'],
        'urls': ESOCIAL_URLS.get(ESOCIAL_AMBIENTE, ESOCIAL_URLS['homologacao'])
    }

def validar_configuracao():
    """Valida se as configurações estão corretas"""
    erros = []
    
    if ESOCIAL_AMBIENTE not in ['homologacao', 'producao_restrita', 'producao']:
        erros.append(f"Ambiente inválido: {ESOCIAL_AMBIENTE}. Use: homologacao, producao_restrita ou producao")
    
    if ESOCIAL_AMBIENTE != 'homologacao' and SECRET_KEY == 'sua-chave-secreta-aqui-mude-em-producao':
        erros.append("⚠️ ATENÇÃO: Altere o SECRET_KEY em produção!")
    
    return erros


# Bloco de execução para testar o módulo
if __name__ == "__main__":
    print("=" * 60)
    print("CONFIGURAÇÃO DO SISTEMA eSocial")
    print("=" * 60)
    
    # Mostrar informações do ambiente
    info = get_ambiente_info()
    print(f"\n📍 Ambiente: {info['ambiente']}")
    print(f"🌐 URL Envio: {info['url_envio']}")
    print(f"🔍 URL Consulta: {info['url_consulta']}")
    print(f"📝 tpAmb XML: {info['tpAmb']}")
    
    # Validar configuração
    print("\n" + "=" * 60)
    print("VALIDAÇÃO")
    print("=" * 60)
    erros = validar_configuracao()
    
    if not erros:
        print("✅ Configuração válida!")
    else:
        print("❌ Problemas encontrados:")
        for erro in erros:
            print(f"   - {erro}")
    
    print("\n" + "=" * 60)
    print("Para mais detalhes, execute: py validar_config.py")
    print("=" * 60)
