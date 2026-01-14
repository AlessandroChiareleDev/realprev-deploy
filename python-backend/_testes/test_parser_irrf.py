from esocial.s5501_parser import S5501Parser
import os

xml_dir = os.path.join(os.path.dirname(__file__), "Repositorio_XML")
xml_files = [f for f in os.listdir(xml_dir) if 'RETORNO_S5501' in f]

if xml_files:
    xml_path = os.path.join(xml_dir, xml_files[0])
    print(f'📄 Processando: {xml_files[0]}\n')
    
    with open(xml_path, 'r', encoding='utf-8') as f:
        xml_content = f.read()
    
    parser = S5501Parser(xml_content)
    dados = parser.parse()
    
    print(f'📊 Tributos encontrados: {len(dados["ide_proc"]["info_tributos"])}')
    
    for idx, trib in enumerate(dados['ide_proc']['info_tributos'], 1):
        per_ref = trib['per_ref']
        contrib_count = len(trib['info_cr_contrib'])
        irrf_count = len(trib['info_cr_irrf'])
        
        print(f'\n{idx}. Período: {per_ref}')
        print(f'   Contribuições: {contrib_count}')
        print(f'   IRRF: {irrf_count}')
        
        if irrf_count > 0:
            for ir in trib['info_cr_irrf']:
                print(f'      💰 {ir["tp_cr"]}: R$ {ir["vr_cr"]}')
else:
    print('❌ Nenhum arquivo S-5501 encontrado')
