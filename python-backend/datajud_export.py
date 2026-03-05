"""Consulta API Datajud e exporta dados para CSV"""
import requests
import json
import csv
import os
from datetime import datetime

DATAJUD_API_KEY = "cDZHYzlZa0JadVREZDJCendQbXY6SkJlTzNjLV9TRENyQk1RdnFKZGRQdw=="
DATAJUD_BASE_URL = "https://api-publica.datajud.cnj.jus.br"

IBGE_UF = {
    '11':'RO','12':'AC','13':'AM','14':'RR','15':'PA','16':'AP','17':'TO',
    '21':'MA','22':'PI','23':'CE','24':'RN','25':'PB','26':'PE','27':'AL','28':'SE',
    '29':'BA','31':'MG','32':'ES','33':'RJ','35':'SP',
    '41':'PR','42':'SC','43':'RS','50':'MS','51':'MT','52':'GO','53':'DF'
}

def consultar_e_exportar(numero_processo_formatado):
    # Limpar número
    numero_limpo = numero_processo_formatado.replace("-", "").replace(".", "")
    trt = int(numero_limpo[14:16])
    
    url = f"{DATAJUD_BASE_URL}/api_publica_trt{trt}/_search"
    headers = {
        "Authorization": f"APIKey {DATAJUD_API_KEY}",
        "Content-Type": "application/json"
    }
    body = {"query": {"match": {"numeroProcesso": numero_limpo}}}
    
    print(f"Consultando: {numero_processo_formatado}")
    print(f"Endpoint: api_publica_trt{trt}")
    
    resp = requests.post(url, headers=headers, json=body, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    hits = data.get("hits", {}).get("hits", [])
    
    if not hits:
        print("Nenhum resultado encontrado.")
        return
    
    print(f"Encontrados: {len(hits)} registros (instâncias)")
    
    output_dir = "C:/Dev/Projeto/docs"
    nome_base = f"datajud_{numero_processo_formatado.replace('/', '-')}"
    
    # Salvar JSON bruto
    json_path = os.path.join(output_dir, f"{nome_base}_raw.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"JSON bruto: {json_path}")
    
    # === 1. CSV DADOS GERAIS ===
    csv_geral = os.path.join(output_dir, f"{nome_base}_dados_gerais.csv")
    
    campos_list = []
    for hit in hits:
        s = hit["_source"]
        oj = s.get("orgaoJulgador", {})
        ibge = str(oj.get("codigoMunicipioIBGE", ""))
        uf = IBGE_UF.get(ibge[:2], "")
        
        da = s.get("dataAjuizamento", "")
        if len(da) >= 8:
            try:
                dt = datetime.strptime(da[:8], "%Y%m%d")
                da_fmt = dt.strftime("%d/%m/%Y")
            except Exception:
                da_fmt = da
        else:
            da_fmt = da
        
        assuntos = "; ".join([a.get("nome", "").strip() for a in s.get("assuntos", [])])
        
        campos_list.append({
            "Número Processo": s.get("numeroProcesso", ""),
            "ID Datajud": s.get("id", ""),
            "Grau": s.get("grau", ""),
            "Tribunal": s.get("tribunal", ""),
            "Classe Processual (Código)": s.get("classe", {}).get("codigo", ""),
            "Classe Processual (Nome)": s.get("classe", {}).get("nome", ""),
            "Sistema": s.get("sistema", {}).get("nome", ""),
            "Formato": s.get("formato", {}).get("nome", ""),
            "Data Ajuizamento": da_fmt,
            "Última Atualização": s.get("dataHoraUltimaAtualizacao", ""),
            "Nível Sigilo": s.get("nivelSigilo", ""),
            "Órgão Julgador (Código)": oj.get("codigo", ""),
            "Órgão Julgador (Nome)": oj.get("nome", ""),
            "Código Município IBGE": ibge,
            "UF": uf,
            "Assuntos": assuntos,
            "Qtd Movimentos": len(s.get("movimentos", []))
        })
    
    with open(csv_geral, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        header = ["Campo"] + [f"Valor {c['Grau']} ({c['Grau']})" for c in campos_list]
        writer.writerow(header)
        for key in campos_list[0].keys():
            row = [key] + [str(c.get(key, "")) for c in campos_list]
            writer.writerow(row)
    
    print(f"CSV dados gerais: {csv_geral}")
    
    # === 2. CSV MOVIMENTOS (TIMELINE) ===
    csv_mov = os.path.join(output_dir, f"{nome_base}_movimentos.csv")
    
    with open(csv_mov, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Grau", "Data/Hora", "Código", "Movimento", "Complemento", "Detalhes Complemento"])
        
        for hit in hits:
            s = hit["_source"]
            grau = s.get("grau", "")
            movs = s.get("movimentos", [])
            
            def parse_dt(m):
                try:
                    return datetime.fromisoformat(m.get("dataHora", "").replace("Z", ""))
                except Exception:
                    return datetime.min
            
            movs_sorted = sorted(movs, key=parse_dt)
            
            for mov in movs_sorted:
                dt = mov.get("dataHora", "")
                if dt:
                    try:
                        dt_obj = datetime.fromisoformat(dt.replace("Z", ""))
                        dt_fmt = dt_obj.strftime("%d/%m/%Y %H:%M")
                    except Exception:
                        dt_fmt = dt
                else:
                    dt_fmt = ""
                
                cod = mov.get("codigo", "")
                nome = mov.get("nome", "")
                
                complementos = mov.get("complementosTabelados", [])
                comp_nomes = "; ".join([comp.get("nome", "") for comp in complementos])
                comp_detalhes = "; ".join([f"{comp.get('descricao','')}: {comp.get('nome','')}" for comp in complementos])
                
                writer.writerow([grau, dt_fmt, cod, nome, comp_nomes, comp_detalhes])
    
    print(f"CSV movimentos: {csv_mov}")
    
    # === 3. CSV ASSUNTOS ===
    csv_assuntos = os.path.join(output_dir, f"{nome_base}_assuntos.csv")
    
    with open(csv_assuntos, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Grau", "Código Assunto", "Nome Assunto"])
        
        for hit in hits:
            s = hit["_source"]
            grau = s.get("grau", "")
            for a in s.get("assuntos", []):
                writer.writerow([grau, a.get("codigo", ""), a.get("nome", "").strip()])
    
    print(f"CSV assuntos: {csv_assuntos}")
    
    # === RESUMO ===
    print()
    print("=" * 60)
    print("RESUMO DO PROCESSO")
    print("=" * 60)
    for c in campos_list:
        print(f"\n  --- {c['Grau']} ---")
        print(f"  Classe: {c['Classe Processual (Nome)']}")
        print(f"  Vara/Turma: {c['Órgão Julgador (Nome)']}")
        print(f"  Município IBGE: {c['Código Município IBGE']} ({c['UF']})")
        print(f"  Data Ajuizamento: {c['Data Ajuizamento']}")
        print(f"  Última Atualização: {c['Última Atualização']}")
        print(f"  Movimentos: {c['Qtd Movimentos']}")
        print(f"  Assuntos: {c['Assuntos']}")
    
    # Movimentos-chave
    print("\n  --- MARCOS PROCESSUAIS RELEVANTES ---")
    marcos_interesse = [221, 239, 787, 848, 1059, 11384, 11385, 132, 22]
    for hit in hits:
        s = hit["_source"]
        grau = s.get("grau", "")
        for mov in s.get("movimentos", []):
            if mov.get("codigo") in marcos_interesse:
                dt = mov.get("dataHora", "")
                try:
                    dt_fmt = datetime.fromisoformat(dt.replace("Z","")).strftime("%d/%m/%Y")
                except Exception:
                    dt_fmt = dt
                print(f"  [{grau}] {dt_fmt} - {mov.get('nome')} (cod: {mov.get('codigo')})")


if __name__ == "__main__":
    consultar_e_exportar("1001233-33.2024.5.02.0312")
