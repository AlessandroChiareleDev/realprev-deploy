"""Analisa campos disponíveis no JSON bruto do Datajud"""
import json

with open("C:/Dev/Projeto/docs/datajud_1001233-33.2024.5.02.0312_raw.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for i, hit in enumerate(data["hits"]["hits"]):
    source = hit["_source"]
    grau = source.get("grau", "?")
    print(f"=== HIT {i+1} - Grau: {grau} ===")
    print(f"  Chaves de topo: {list(source.keys())}")
    print()
    
    for key in source.keys():
        val = source[key]
        if isinstance(val, list):
            print(f"  {key}: list[{len(val)}]")
            if val and isinstance(val[0], dict):
                print(f"    -> sub-keys primeiro item: {list(val[0].keys())}")
                # Mostrar complementosTabelados se existir
                if "complementosTabelados" in val[0]:
                    ct = val[0]["complementosTabelados"]
                    if ct:
                        print(f"    -> complementosTabelados keys: {list(ct[0].keys())}")
        elif isinstance(val, dict):
            print(f"  {key}: dict -> {list(val.keys())}")
            for sk, sv in val.items():
                if isinstance(sv, dict):
                    print(f"    {sk}: dict -> {list(sv.keys())}")
        else:
            print(f"  {key}: {type(val).__name__} = {repr(val)[:100]}")
    print()

# Buscar termos de interesse
print("=== BUSCA DE TERMOS RELACIONADOS A DOCUMENTOS/PDF ===")
json_str = json.dumps(data, ensure_ascii=False).lower()
termos = ["pdf", "anexo", "arquivo", "sentenca", "inteiro_teor", "inteiroteor",
          "url", "link", "download", "http://", "https://", "conteudo", "texto"]
for termo in termos:
    count = json_str.count(termo)
    if count > 0:
        print(f"  '{termo}': encontrado {count}x")
    else:
        print(f"  '{termo}': NAO encontrado")

# Verificar se há metadados do Elasticsearch
print()
print("=== METADADOS DA RESPOSTA ===")
print(f"  Total hits: {data.get('hits', {}).get('total', {})}")
print(f"  timed_out: {data.get('timed_out')}")
print(f"  _shards: {data.get('_shards')}")
