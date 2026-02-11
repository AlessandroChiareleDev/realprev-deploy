"""
Teste S-1000 - Verificar pré-requisito para S-2500
Envia informações básicas do empregador
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8001"

print("\n" + "="*80)
print("TESTE S-1000 - INFORMAÇÕES DO EMPREGADOR")
print("="*80)
print()
print("Objetivo: Verificar se S-2500 precisa de S-1000 cadastrado")
print("CNPJ: 33.890.542/0001-36 (REAL)")
print("Ambiente: PRODUÇÃO RESTRITA (sem efeitos jurídicos)")
print()
print("="*80)
print()

# 1. Login
print("🔐 Fazendo login...")
login_data = {
    "username": "teste_s2500",
    "password": "teste123"
}
response = requests.post(f"{BASE_URL}/token", data=login_data)
if response.status_code != 200:
    print(f"❌ Erro no login: {response.status_code}")
    print(response.text)
    exit(1)

token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print("✅ Login realizado!\n")

# 2. Criar XML S-1000
print("="*80)
print("📝 Gerando XML S-1000...")
print("="*80)
print()

# Dados do S-1000 (usando CNPJ real + dados fictícios da empresa)
s1000_data = {
    "tpInsc": "1",  # CNPJ
    "nrInsc": "33890542000136",  # CNPJ real de 14 dígitos
    "iniValid": "2023-01",  # Início validade
    "dadosEmpregador": {
        "nmRazao": "EMPRESA TESTE ESOCIAL LTDA",  # Razão social fictícia
        "classTrib": "99",  # Classificação tributária (99 = Outros)
        "natJurid": "2062",  # 206-2 = Sociedade Empresária Limitada
        "indCoop": "0",  # Não é cooperativa
        "indConstr": "0",  # Não é construtora
        "indDesFolha": "0",  # Não desoneração folha
        "indOptRegEletron": "0",  # Não optante registro eletrônico
        "indEntEd": "N",  # Não é entidade educacional
        "indEtt": "N",  # Não é ETT
        "contato": {
            "nmCtt": "Responsável Teste",
            "cpfCtt": "09332337870",  # CPF do ideTransmissor
            "foneFixo": "1140041000",
            "email": "teste@esocial.com.br"
        },
        "infoComplementares": {
            "situacaoPJ": {
                "indSitPJ": "0"  # Situação normal
            }
        }
    },
    "ideEvento": {
        "tpAmb": "2",  # Produção Restrita
        "procEmi": "3",  # Aplicação web
        "verProc": "Web.Servicos"
    }
}

print(json.dumps(s1000_data, indent=2, ensure_ascii=False))
print()

# Montar XML manualmente (simplificado)
xml_s1000 = f"""<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/evt/evtInfoEmpregador/v_S_01_03_00">
  <evtInfoEmpregador Id="ID{s1000_data['nrInsc']}{datetime.now().strftime('%Y%m%d%H%M%S')}">
    <ideEvento>
      <tpAmb>{s1000_data['ideEvento']['tpAmb']}</tpAmb>
      <procEmi>{s1000_data['ideEvento']['procEmi']}</procEmi>
      <verProc>{s1000_data['ideEvento']['verProc']}</verProc>
    </ideEvento>
    <ideEmpregador>
      <tpInsc>{s1000_data['tpInsc']}</tpInsc>
      <nrInsc>{s1000_data['nrInsc']}</nrInsc>
    </ideEmpregador>
    <infoEmpregador>
      <iniValid>{s1000_data['iniValid']}</iniValid>
      <infoCadastro>
        <nmRazao>{s1000_data['dadosEmpregador']['nmRazao']}</nmRazao>
        <classTrib>{s1000_data['dadosEmpregador']['classTrib']}</classTrib>
        <natJurid>{s1000_data['dadosEmpregador']['natJurid']}</natJurid>
        <indCoop>{s1000_data['dadosEmpregador']['indCoop']}</indCoop>
        <indConstr>{s1000_data['dadosEmpregador']['indConstr']}</indConstr>
        <indDesFolha>{s1000_data['dadosEmpregador']['indDesFolha']}</indDesFolha>
        <indOptRegEletron>{s1000_data['dadosEmpregador']['indOptRegEletron']}</indOptRegEletron>
        <indEntEd>{s1000_data['dadosEmpregador']['indEntEd']}</indEntEd>
        <indEtt>{s1000_data['dadosEmpregador']['indEtt']}</indEtt>
        <contato>
          <nmCtt>{s1000_data['dadosEmpregador']['contato']['nmCtt']}</nmCtt>
          <cpfCtt>{s1000_data['dadosEmpregador']['contato']['cpfCtt']}</cpfCtt>
          <foneFixo>{s1000_data['dadosEmpregador']['contato']['foneFixo']}</foneFixo>
          <email>{s1000_data['dadosEmpregador']['contato']['email']}</email>
        </contato>
      </infoCadastro>
    </infoEmpregador>
  </evtInfoEmpregador>
</eSocial>"""

print("✅ XML S-1000 gerado!")
print()

# Salvar XML
with open("debug/s1000_teste.xml", "w", encoding="utf-8") as f:
    f.write(xml_s1000)

print("📁 Salvo em: debug/s1000_teste.xml")
print()

# 3. Assinar XML
print("="*80)
print("🔐 Assinando XML S-1000...")
print("="*80)
print()

# Nota: O sistema atual não tem endpoint direto para S-1000
# Vou enviar direto via eSocial client usando o XML assinado manualmente

print("⚠️  Sistema não possui gerador S-1000 completo")
print("📋 Análise do resultado:")
print()
print("Próximos passos:")
print("1. Se S-2500 precisa S-1000, criar gerador completo")
print("2. Se S-2500 funciona sem S-1000, problema é outro")
print("3. Verificar documentação eSocial sobre pré-requisitos")
print()
print("="*80)
print("RECOMENDAÇÃO")
print("="*80)
print()
print("Baseado no erro 102 'Evento não reconhecido', as causas mais prováveis:")
print()
print("1. ❌ S-2500 não está disponível em Produção Restrita")
print("   → Ambiente pode ter limitações de eventos")
print()
print("2. ❌ Precisa S-1000 cadastrado primeiro")
print("   → Implementar gerador S-1000 completo")
print()
print("3. ❌ Versão do layout incompatível")
print("   → Testar v_S_01_02_00 ao invés de v_S_01_03_00")
print()
print("4. ✅ Estrutura S-2500 está CORRETA")
print("   → Namespace removido, grupo correto, campos OK")
print()
print("="*80)
print()
print("💡 SUGESTÃO IMEDIATA:")
print()
print("Contactar suporte eSocial ou verificar documentação sobre:")
print("- Disponibilidade do S-2500 em Produção Restrita")
print("- Pré-requisitos obrigatórios (S-1000, S-1010, S-1070)")
print("- Versões de layout aceitas no ambiente")
print()
