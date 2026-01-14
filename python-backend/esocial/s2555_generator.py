"""
Gerador de XML S-2555 - Solicitação de Consolidação das Informações 
de Tributos Decorrentes de Processo Trabalhista
"""

from lxml import etree
from datetime import datetime
import os


class S2555Generator:
    """Gerador de XML para evento S-2555"""
    
    def __init__(self):
        self.namespace = "http://www.esocial.gov.br/schema/evt/evtConsolidContProc/v_S_01_03_00"
        self.nsmap = {
            None: self.namespace,
            'ds': 'http://www.w3.org/2000/09/xmldsig#'
        }
    
    def gerar_xml(self, dados: dict) -> str:
        """
        Gera XML do evento S-2555
        
        Args:
            dados: Dicionário com os dados necessários:
                - cpf_trab: CPF do trabalhador
                - processo: Número do processo
                - per_apur_pgto: Período de apuração do pagamento (AAAA-MM)
                - tp_insc: Tipo de inscrição do empregador (1=CNPJ, 2=CPF)
                - nr_insc: Número de inscrição do empregador
                - tp_amb: Tipo de ambiente (1=Produção, 2=Prod. Restrita)
        
        Returns:
            String com o XML gerado
        """
        # Criar elemento raiz
        root = etree.Element('eSocial', nsmap=self.nsmap)
        
        # Evento principal
        evt = etree.SubElement(root, 'evtConsolidContProc')
        evt.set('Id', self._gerar_id(dados))
        
        # ideEvento
        ide_evento = etree.SubElement(evt, 'ideEvento')
        etree.SubElement(ide_evento, 'tpAmb').text = str(dados.get('tp_amb', '2'))  # Padrão: Homologação
        etree.SubElement(ide_evento, 'procEmi').text = '1'  # Aplicativo do empregador
        etree.SubElement(ide_evento, 'verProc').text = 'S2555-1.0'  # Versão do processo
        
        # ideEmpregador
        ide_empregador = etree.SubElement(evt, 'ideEmpregador')
        etree.SubElement(ide_empregador, 'tpInsc').text = str(dados['tp_insc'])
        etree.SubElement(ide_empregador, 'nrInsc').text = dados['nr_insc']
        
        # ideProc
        ide_proc = etree.SubElement(evt, 'ideProc')
        etree.SubElement(ide_proc, 'nrProcTrab').text = dados['processo']
        etree.SubElement(ide_proc, 'perApurPgto').text = dados['per_apur_pgto']
        
        # Converter para string XML
        xml_string = etree.tostring(
            root,
            xml_declaration=True,
            encoding='UTF-8',
            pretty_print=True
        ).decode('utf-8')
        
        return xml_string
    
    def _gerar_id(self, dados: dict) -> str:
        """
        Gera o ID único do evento conforme padrão eSocial
        Formato: ID{tpInsc}{nrInsc}{timestamp}
        """
        tp_insc = dados['tp_insc']
        nr_insc = dados['nr_insc'].zfill(14)  # Preencher com zeros à esquerda
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        
        return f"ID{tp_insc}{nr_insc}{timestamp}00000"
    
    def salvar_xml(self, xml_content: str, cpf_trab: str, processo: str, 
                   output_dir: str = 'Repositorio_XML') -> str:
        """
        Salva o XML gerado em arquivo
        
        Args:
            xml_content: Conteúdo XML em string
            cpf_trab: CPF do trabalhador
            processo: Número do processo
            output_dir: Diretório de saída
        
        Returns:
            Caminho do arquivo salvo
        """
        # Criar diretório se não existir
        os.makedirs(output_dir, exist_ok=True)
        
        # Formatar nome do arquivo
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        processo_formatado = processo.replace('/', '-').replace('.', '-')
        filename = f"S2555_{cpf_trab}_{processo_formatado}_{timestamp}.xml"
        filepath = os.path.join(output_dir, filename)
        
        # Salvar arquivo
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(xml_content)
        
        return filepath
    
    def validar_dados(self, dados: dict) -> tuple[bool, str]:
        """
        Valida os dados antes de gerar o XML
        
        Returns:
            Tupla (válido, mensagem_erro)
        """
        campos_obrigatorios = ['processo', 'per_apur_pgto', 'tp_insc', 'nr_insc', 'cpf_trab']
        
        for campo in campos_obrigatorios:
            if campo not in dados or not dados[campo]:
                return False, f"Campo obrigatório ausente: {campo}"
        
        # Validar formato do período
        per_apur = dados['per_apur_pgto']
        if len(per_apur) != 7 or per_apur[4] != '-':
            return False, "Período de apuração deve estar no formato AAAA-MM"
        
        # Validar tipo de inscrição
        if dados['tp_insc'] not in ['1', '2', 1, 2]:
            return False, "Tipo de inscrição deve ser 1 (CNPJ) ou 2 (CPF)"
        
        return True, ""


def gerar_s2555_de_processo(cpf_trab: str, processo: str, per_apur_pgto: str,
                            tp_insc: str, nr_insc: str, tp_amb: str = '2') -> dict:
    """
    Função auxiliar para gerar XML S-2555 a partir de dados do processo
    
    Args:
        cpf_trab: CPF do trabalhador
        processo: Número do processo
        per_apur_pgto: Período de apuração (AAAA-MM)
        tp_insc: Tipo de inscrição do empregador
        nr_insc: Número de inscrição do empregador
        tp_amb: Tipo de ambiente (padrão: 2=Homologação)
    
    Returns:
        Dicionário com sucesso, caminho do arquivo e mensagens
    """
    try:
        generator = S2555Generator()
        
        # Preparar dados
        dados = {
            'cpf_trab': cpf_trab,
            'processo': processo,
            'per_apur_pgto': per_apur_pgto,
            'tp_insc': tp_insc,
            'nr_insc': nr_insc,
            'tp_amb': tp_amb
        }
        
        # Validar dados
        valido, erro = generator.validar_dados(dados)
        if not valido:
            return {
                'sucesso': False,
                'erro': erro
            }
        
        # Gerar XML
        xml_content = generator.gerar_xml(dados)
        
        # Salvar XML
        filepath = generator.salvar_xml(xml_content, cpf_trab, processo)
        
        return {
            'sucesso': True,
            'xml_path': filepath,
            'xml_content': xml_content,
            'mensagem': f'XML S-2555 gerado com sucesso: {os.path.basename(filepath)}'
        }
        
    except Exception as e:
        return {
            'sucesso': False,
            'erro': f'Erro ao gerar XML S-2555: {str(e)}'
        }
