"""Debug script to see what FULL lote XML would be sent to SERPRO"""
from lxml import etree
import re

xml_path = 'Repositorio_XML/S2500/S2500_17610623873_0012604-07-2022-5-15-0122_20260220_231145_ASSINADO.xml'
with open(xml_path, 'r', encoding='utf-8') as f:
    xml_content = f.read()

xml_evento_limpo = xml_content.strip()
if xml_evento_limpo.startswith('<?xml'):
    fim_declaracao = xml_evento_limpo.find('?>') + 2
    xml_evento_limpo = xml_evento_limpo[fim_declaracao:].strip()

root = etree.fromstring(xml_evento_limpo.encode('utf-8'))

# Capturar namespace do evento
event_namespace = root.nsmap.get(None, '')
print(f"Event namespace: {event_namespace}")

evt_proc_trab = None
signature = None
for child in root:
    if 'evtProcTrab' in child.tag:
        evt_proc_trab = child
    elif 'Signature' in child.tag:
        signature = child

if signature is not None and evt_proc_trab is not None:
    evt_proc_trab.append(signature)

if evt_proc_trab is not None:
    evt_str = etree.tostring(evt_proc_trab, encoding='unicode')
    
    # Clean up lxml serialization (same as fixed code)
    evt_str = re.sub(r'<\{[^}]+\}(\w+)', r'<\1', evt_str)
    evt_str = re.sub(r'</\{[^}]+\}(\w+)>', r'</\1>', evt_str)
    evt_str = re.sub(r'<ns\d+:', '<', evt_str)
    evt_str = re.sub(r'</ns\d+:', '</', evt_str)
    evt_str = re.sub(r'\s+xmlns:ns\d+="[^"]*"', '', evt_str)
    evt_str = re.sub(r'\s+xmlns:(?!ds\b)\w+="[^"]*"', '', evt_str)
    
    # Ensure evtProcTrab has correct xmlns
    match = re.search(r'<evtProcTrab[^>]*>', evt_str)
    if match and 'xmlns=' not in match.group(0):
        evt_str = re.sub(
            r'(<evtProcTrab)',
            rf'\1 xmlns="{event_namespace}"',
            evt_str,
            count=1
        )
    
    evt_str = re.sub(r'<\?xml[^?]+\?>\s*', '', evt_str)
    
    xml_evento_final = evt_str
    
    # Build FULL lote
    lote_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<eSocial xmlns="http://www.esocial.gov.br/schema/lote/eventos/envio/v1_1_1">
    <envioLoteEventos grupo="1">
        <ideEmpregador>
            <tpInsc>1</tpInsc>
            <nrInsc>95591723000119</nrInsc>
        </ideEmpregador>
        <ideTransmissor>
            <tpInsc>2</tpInsc>
            <nrInsc>09332337870</nrInsc>
        </ideTransmissor>
        <eventos>
            <evento Id="ID195591723000119202602201234512345">
                {xml_evento_final}
            </evento>
        </eventos>
    </envioLoteEventos>
</eSocial>'''
    
    # Remove XML declaration for SOAP
    lote_sem_xml = re.sub(r'<\?xml[^?]+\?>\s*', '', lote_xml)
    
    soap = f'''<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:v1="http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0">
   <soapenv:Header/>
   <soapenv:Body>
      <v1:EnviarLoteEventos>
         <v1:loteEventos>{lote_sem_xml}</v1:loteEventos>
      </v1:EnviarLoteEventos>
   </soapenv:Body>
</soapenv:Envelope>'''
    
    print("\n=== ANALYZING EVENT NAMESPACE IN LOTE (AFTER FIX) ===")
    try:
        soap_root = etree.fromstring(soap.encode('utf-8'))
        evt_in_lote = soap_root.xpath('//*[local-name()="evtProcTrab"]')
        if evt_in_lote:
            evt = evt_in_lote[0]
            print(f"evtProcTrab tag: {evt.tag}")
            print(f"evtProcTrab namespace map: {evt.nsmap}")
            default_ns = evt.nsmap.get(None, 'NONE')
            print(f"Default namespace: {default_ns}")
            is_correct = 'evtProcTrab' in default_ns
            print(f"Correct event namespace? {'YES' if is_correct else 'NO - WRONG!'}")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n=== evtProcTrab opening tag ===")
    idx = lote_xml.find('<evtProcTrab')
    if idx >= 0:
        print(lote_xml[idx:idx+250])
