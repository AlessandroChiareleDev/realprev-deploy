"""
Parser e processador de retorno S-5501 (evtTribProcTrab)
Informações Consolidadas de Tributos Decorrentes de Processo Trabalhista
"""
from lxml import etree
from typing import Dict, List, Optional
from decimal import Decimal


class S5501Parser:
    """Parser para arquivos de retorno S-5501"""
    
    NAMESPACE = 'http://www.esocial.gov.br/schema/evt/evtTribProcTrab/v_S_01_03_00'
    
    def __init__(self, xml_content: str):
        """
        Inicializa o parser com o conteúdo XML
        
        Args:
            xml_content: String contendo o XML S-5501
        """
        self.xml_content = xml_content
        self.tree = etree.fromstring(xml_content.encode('utf-8'))
        self.ns = {'esocial': self.NAMESPACE}
    
    def parse(self) -> Dict:
        """
        Extrai todos os dados do retorno S-5501
        
        Returns:
            Dict com estrutura completa do retorno
        """
        return {
            'ide_evento': self._parse_ide_evento(),
            'ide_empregador': self._parse_ide_empregador(),
            'ide_proc': self._parse_ide_proc()
        }
    
    def _parse_ide_evento(self) -> Dict:
        """Extrai informações de identificação do evento"""
        nr_rec_arq_base = self.tree.xpath(
            '//esocial:nrRecArqBase/text()', 
            namespaces=self.ns
        )
        
        return {
            'nr_rec_arq_base': nr_rec_arq_base[0] if nr_rec_arq_base else None
        }
    
    def _parse_ide_empregador(self) -> Dict:
        """Extrai informações do empregador"""
        tp_insc = self.tree.xpath(
            '//esocial:ideEmpregador/esocial:tpInsc/text()', 
            namespaces=self.ns
        )
        nr_insc = self.tree.xpath(
            '//esocial:ideEmpregador/esocial:nrInsc/text()', 
            namespaces=self.ns
        )
        
        return {
            'tp_insc': int(tp_insc[0]) if tp_insc else None,
            'nr_insc': nr_insc[0] if nr_insc else None
        }
    
    def _parse_ide_proc(self) -> Dict:
        """Extrai informações do processo"""
        nr_proc_trab = self.tree.xpath(
            '//esocial:ideProc/esocial:nrProcTrab/text()', 
            namespaces=self.ns
        )
        per_apur = self.tree.xpath(
            '//esocial:ideProc/esocial:perApur/text()', 
            namespaces=self.ns
        )
        
        return {
            'nr_proc_trab': nr_proc_trab[0] if nr_proc_trab else None,
            'per_apur': per_apur[0] if per_apur else None,
            'info_tributos': self._parse_info_tributos(),
            'info_cr_irrf': self._parse_info_cr_irrf_global()
        }
    
    def _parse_info_tributos(self) -> List[Dict]:
        """Extrai informações de tributos por período"""
        tributos = []
        
        info_tributos_list = self.tree.xpath(
            '//esocial:infoTributos', 
            namespaces=self.ns
        )
        
        for info_trib in info_tributos_list:
            per_ref = info_trib.xpath(
                'esocial:perRef/text()', 
                namespaces=self.ns
            )
            
            tributo = {
                'per_ref': per_ref[0] if per_ref else None,
                'info_cr_contrib': self._parse_info_cr_contrib(info_trib),
                'info_cr_irrf': self._parse_info_cr_irrf(info_trib)
            }
            
            tributos.append(tributo)
        
        return tributos
    
    def _parse_info_cr_contrib(self, parent_element) -> List[Dict]:
        """Extrai contribuições sociais"""
        contribuicoes = []
        
        info_cr_list = parent_element.xpath(
            'esocial:infoCRContrib', 
            namespaces=self.ns
        )
        
        for info_cr in info_cr_list:
            tp_cr = info_cr.xpath('esocial:tpCR/text()', namespaces=self.ns)
            vr_cr = info_cr.xpath('esocial:vrCR/text()', namespaces=self.ns)
            
            contribuicoes.append({
                'tp_cr': tp_cr[0] if tp_cr else None,
                'vr_cr': Decimal(vr_cr[0]) if vr_cr else Decimal('0.00')
            })
        
        return contribuicoes
    
    def _parse_info_cr_irrf(self, parent_element) -> List[Dict]:
        """Extrai informações de IRRF"""
        irrefs = []
        
        info_irrf_list = parent_element.xpath(
            'esocial:infoCRIRRF', 
            namespaces=self.ns
        )
        
        for info_irrf in info_irrf_list:
            tp_cr = info_irrf.xpath('esocial:tpCR/text()', namespaces=self.ns)
            vr_cr = info_irrf.xpath('esocial:vrCR/text()', namespaces=self.ns)
            
            irrefs.append({
                'tp_cr': tp_cr[0] if tp_cr else None,
                'vr_cr': Decimal(vr_cr[0]) if vr_cr else Decimal('0.00')
            })
        
        return irrefs
    
    def _parse_info_cr_irrf_global(self) -> List[Dict]:
        """Extrai informações de IRRF global (fora de infoTributos)"""
        irrf_list = []
        
        info_irrf_elements = self.tree.xpath(
            '//esocial:ideProc/esocial:infoCRIRRF',
            namespaces=self.ns
        )
        
        for info_irrf in info_irrf_elements:
            # Elementos principais (não são atributos, são elementos filhos!)
            tp_cr_elem = info_irrf.xpath('esocial:tpCR', namespaces=self.ns)
            vr_cr_elem = info_irrf.xpath('esocial:vrCR', namespaces=self.ns)
            
            tp_cr = tp_cr_elem[0].text if tp_cr_elem else None
            vr_cr = vr_cr_elem[0].text if vr_cr_elem else '0.00'
            
            irrf_data = {
                'tp_cr': tp_cr,
                'vr_cr': Decimal(vr_cr)
            }
            
            # InfoIR (opcional - elementos filhos ou atributos)
            info_ir = info_irrf.xpath('esocial:infoIR', namespaces=self.ns)
            if info_ir:
                info_ir_elem = info_ir[0]
                # Tenta ler como atributo primeiro, depois como elemento
                irrf_data['vr_juros_mora'] = Decimal(
                    info_ir_elem.get('vrJurosMora') or 
                    self._get_element_text(info_ir_elem, 'vrJurosMora') or '0.00'
                )
                irrf_data['vr_juros_mora_13'] = Decimal(
                    info_ir_elem.get('vrJurosMora13') or 
                    self._get_element_text(info_ir_elem, 'vrJurosMora13') or '0.00'
                )
                irrf_data['vr_prev_oficial'] = Decimal(
                    info_ir_elem.get('vrPrevOficial') or 
                    self._get_element_text(info_ir_elem, 'vrPrevOficial') or '0.00'
                )
                irrf_data['vr_prev_oficial_13'] = Decimal(
                    info_ir_elem.get('vrPrevOficial13') or 
                    self._get_element_text(info_ir_elem, 'vrPrevOficial13') or '0.00'
                )
                irrf_data['vr_rend_trib'] = Decimal(
                    info_ir_elem.get('vrRendTrib') or 
                    self._get_element_text(info_ir_elem, 'vrRendTrib') or '0.00'
                )
            
            # InfoRRA (opcional - elementos filhos ou atributos)
            info_rra = info_irrf.xpath('esocial:infoRRA', namespaces=self.ns)
            if info_rra:
                info_rra_elem = info_rra[0]
                # Tenta ler como atributo primeiro, depois como elemento
                irrf_data['desc_rra'] = (
                    info_rra_elem.get('descRRA') or 
                    self._get_element_text(info_rra_elem, 'descRRA')
                )
                qtd_meses = (
                    info_rra_elem.get('qtdMesesRRA') or 
                    self._get_element_text(info_rra_elem, 'qtdMesesRRA')
                )
                irrf_data['qtd_meses_rra'] = int(qtd_meses) if qtd_meses else None
                
                # DespProcJud
                desp_proc = info_rra_elem.xpath('esocial:despProcJud', namespaces=self.ns)
                if desp_proc:
                    desp_elem = desp_proc[0]
                    irrf_data['vlr_desp_advogados'] = Decimal(
                        desp_elem.get('vlrDespAdvogados') or 
                        self._get_element_text(desp_elem, 'vlrDespAdvogados') or '0.00'
                    )
                    irrf_data['vlr_desp_custas'] = Decimal(
                        desp_elem.get('vlrDespCustas') or 
                        self._get_element_text(desp_elem, 'vlrDespCustas') or '0.00'
                    )
            
            irrf_list.append(irrf_data)
        
        return irrf_list
    
    def _get_element_text(self, parent, tag_name: str) -> str:
        """Helper para extrair texto de elemento filho"""
        elements = parent.xpath(f'esocial:{tag_name}', namespaces=self.ns)
        return elements[0].text if elements and elements[0].text else None
    
    def get_resumo(self) -> Dict:
        """
        Retorna resumo consolidado do retorno
        
        Returns:
            Dict com totalizadores e resumo
        """
        dados = self.parse()
        
        total_periodos = len(dados['ide_proc']['info_tributos'])
        total_contrib = 0
        total_irrf = 0
        valor_total_contrib = Decimal('0.00')
        valor_total_irrf = Decimal('0.00')
        
        for tributo in dados['ide_proc']['info_tributos']:
            total_contrib += len(tributo['info_cr_contrib'])
            total_irrf += len(tributo['info_cr_irrf'])
            
            for contrib in tributo['info_cr_contrib']:
                valor_total_contrib += contrib['vr_cr']
            
            for irrf in tributo['info_cr_irrf']:
                valor_total_irrf += irrf['vr_cr']
        
        return {
            'nr_rec_arq_base': dados['ide_evento']['nr_rec_arq_base'],
            'nr_proc_trab': dados['ide_proc']['nr_proc_trab'],
            'per_apur': dados['ide_proc']['per_apur'],
            'total_periodos': total_periodos,
            'total_contribuicoes': total_contrib,
            'total_irrf': total_irrf,
            'valor_total_contrib': float(valor_total_contrib),
            'valor_total_irrf': float(valor_total_irrf),
            'valor_total_geral': float(valor_total_contrib + valor_total_irrf)
        }


def processar_retorno_s5501(xml_path: str) -> Dict:
    """
    Processa arquivo de retorno S-5501
    
    Args:
        xml_path: Caminho do arquivo XML
        
    Returns:
        Dict com dados processados
    """
    with open(xml_path, 'r', encoding='utf-8') as f:
        xml_content = f.read()
    
    parser = S5501Parser(xml_content)
    dados_completos = parser.parse()
    resumo = parser.get_resumo()
    
    return {
        'dados_completos': dados_completos,
        'resumo': resumo,
        'xml_content': xml_content
    }
