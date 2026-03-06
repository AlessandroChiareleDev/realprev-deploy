"""
Testes dos NOVOS endpoints granulares S-2500.
Verifica se os endpoints adicionados no refactor funcionam corretamente.
"""
import requests
import json
import os

BASE_URL = "http://localhost:8001"

# Login
r = requests.post(f"{BASE_URL}/token", data={"username": "Xande", "password": "1234"})
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

def test(name, method, url, data=None, expected_status=200):
    try:
        if method == "GET":
            r = requests.get(f"{BASE_URL}{url}", headers=headers, timeout=10)
        elif method == "POST":
            r = requests.post(f"{BASE_URL}{url}", headers=headers, json=data, timeout=10)
        
        ok = r.status_code == expected_status
        status_str = "✅" if ok else "❌"
        print(f"{status_str} {name}: {r.status_code} (esperado {expected_status})")
        if not ok:
            print(f"   Body: {r.text[:300]}")
        return r
    except Exception as e:
        print(f"❌ {name}: EXCEPTION - {e}")
        return None

print("=" * 60)
print("TESTES DOS NOVOS ENDPOINTS GRANULARES S-2500")
print("=" * 60)

# T1 - Criar processo
print("\n--- CRIAR PROCESSO ---")
r = test("T1: POST /api/s2500/processos", "POST", "/api/s2500/processos", {
    "company_id": "998",
    "employee_id": "998",
    "cpf_trab": "12345678901",
    "nm_trab": "TESTE GRANULAR"
})
if r and r.status_code == 200:
    pid = r.json().get("processo_id") or r.json().get("draft_id") or r.json().get("id")
    print(f"   Processo ID: {pid}")
else:
    # Tentar com dados diferentes
    body = r.json() if r else {}
    print(f"   Response: {json.dumps(body, indent=2)[:300]}")
    pid = body.get("processo_id") or body.get("draft_id") or body.get("id")

if pid:
    # T2 - Save ideEvento
    print("\n--- SAVE IDE EVENTO ---")
    test("T2: POST ide-evento", "POST", f"/api/s2500/{pid}/ide-evento", {
        "indRetif": "1",
        "tpAmb": "2",
        "procEmi": "1",
        "verProc": "1.0"
    })

    # T3 - Save ideEmpregador
    print("\n--- SAVE IDE EMPREGADOR ---")
    test("T3: POST ide-empregador", "POST", f"/api/s2500/{pid}/ide-empregador", {
        "tpInsc": "1",
        "nrInsc": "95591723000119"
    })

    # T4 - Save infoProcesso
    print("\n--- SAVE INFO PROCESSO ---")
    test("T4: POST info-processo", "POST", f"/api/s2500/{pid}/info-processo", {
        "origem": "1",
        "nrProcTrab": "0012345-67.2024.5.15.0001",
        "dadosCompl": {
            "infoProcJud": {
                "dtSent": "2025-06-15",
                "ufVara": "SP",
                "codMunic": "3550308",
                "idVara": "0001"
            }
        }
    })

    # T5 - Save ideTrab
    print("\n--- SAVE IDE TRAB ---")
    test("T5: POST ide-trab", "POST", f"/api/s2500/{pid}/ide-trab", {
        "cpfTrab": "12345678901",
        "nmTrab": "TESTE GRANULAR ATUALIZADO",
        "dtNascto": "1990-05-20"
    })

    # T6 - Save infoContr
    print("\n--- SAVE INFO CONTR ---")
    test("T6: POST info-contr", "POST", f"/api/s2500/{pid}/info-contr", {
        "tpContr": "1",
        "indContr": "N",
        "codCateg": "101",
        "infoCompl": {
            "codCBO": "411010",
            "infoVinc": {
                "tpRegTrab": "1",
                "tpRegPrev": "1",
                "dtAdm": "2020-03-15"
            },
            "remuneracao": [
                {"dtRemun": "2020-03-15", "vrSalFx": "2500.00", "undSalFixo": "5"}
            ]
        },
        "ideEstab": {
            "tpInsc": "1",
            "nrInsc": "95591723000119",
            "infoVlr": {
                "compIni": "2020-04",
                "compFim": "2025-01",
                "indReperc": "1",
                "idePeriodo": [
                    {"perRef": "2024-01", "baseCalculo": {"vrBcCpMensal": "2500.00", "vrInss": "200.00"}},
                    {"perRef": "2024-02", "baseCalculo": {"vrBcCpMensal": "2500.00", "vrInss": "200.00"}}
                ]
            }
        }
    })

    # T7 - Save periodos separadamente
    print("\n--- SAVE PERIODOS ---")
    test("T7: POST periodos", "POST", f"/api/s2500/{pid}/periodos", {
        "periodos": [
            {"perRef": "2024-03", "baseCalculo": {"vrBcCpMensal": "3000.00", "vrInss": "240.00"}},
            {"perRef": "2024-04", "baseCalculo": {"vrBcCpMensal": "3000.00", "vrInss": "240.00"}}
        ]
    })

    # T8 - GET processo completo
    print("\n--- GET PROCESSO COMPLETO ---")
    r8 = test("T8: GET /api/s2500/processo/{id}", "GET", f"/api/s2500/processo/{pid}")
    if r8 and r8.status_code == 200:
        fd = r8.json().get("formData", {})
        print(f"   ideEvento.tpAmb: {fd.get('ideEvento', {}).get('tpAmb', 'N/A')}")
        print(f"   ideTrab.nmTrab: {fd.get('ideTrab', {}).get('nmTrab', 'N/A')}")
        print(f"   infoProcesso.nrProcTrab: {fd.get('infoProcesso', {}).get('nrProcTrab', 'N/A')}")
        periodos = fd.get("infoContr", {}).get("ideEstab", {}).get("infoVlr", {}).get("idePeriodo", [])
        print(f"   Periodos: {len(periodos)}")

    # T9 - Save-all (salvar tudo de uma vez)
    print("\n--- SAVE ALL ---")
    test("T9: POST save-all", "POST", f"/api/s2500/{pid}/save-all", {
        "ideEvento": {"indRetif": "1", "tpAmb": "2", "procEmi": "1", "verProc": "2.0"},
        "ideEmpregador": {"tpInsc": "1", "nrInsc": "95591723000119"},
        "infoProcesso": {
            "origem": "1",
            "nrProcTrab": "0012345-67.2024.5.15.0001",
            "dadosCompl": {"infoProcJud": {"dtSent": "2025-06-15", "ufVara": "SP", "codMunic": "3550308", "idVara": "0001"}}
        },
        "ideTrab": {"cpfTrab": "12345678901", "nmTrab": "TESTE SAVE ALL", "dtNascto": "1990-05-20"},
        "infoContr": {
            "tpContr": "1", "indContr": "N", "codCateg": "101",
            "infoCompl": {"codCBO": "411010", "infoVinc": {"tpRegTrab": "1", "tpRegPrev": "1", "dtAdm": "2020-03-15"}},
            "ideEstab": {
                "tpInsc": "1", "nrInsc": "95591723000119",
                "infoVlr": {"compIni": "2020-04", "compFim": "2025-01", "indReperc": "1", "idePeriodo": [
                    {"perRef": "2024-05", "baseCalculo": {"vrBcCpMensal": "3500.00", "vrInss": "280.00"}}
                ]}
            }
        }
    })

    # T10 - Verificar save-all
    print("\n--- VERIFICAR SAVE ALL ---")
    r10 = test("T10: GET processo após save-all", "GET", f"/api/s2500/processo/{pid}")
    if r10 and r10.status_code == 200:
        fd = r10.json().get("formData", {})
        print(f"   verProc: {fd.get('ideEvento', {}).get('verProc', 'N/A')} (esperado: 2.0)")
        print(f"   nmTrab: {fd.get('ideTrab', {}).get('nmTrab', 'N/A')} (esperado: TESTE SAVE ALL)")
        periodos = fd.get("infoContr", {}).get("ideEstab", {}).get("infoVlr", {}).get("idePeriodo", [])
        print(f"   Periodos: {len(periodos)} (esperado: 1)")

    # Cleanup
    print("\n--- CLEANUP ---")
    test("T11: DELETE draft de teste", "POST", f"", expected_status=0)  # skip
    # Usar o endpoint antigo de delete
    r_del = requests.delete(f"{BASE_URL}/api/s2500/draft/{pid}", headers=headers)
    print(f"{'✅' if r_del.status_code == 200 else '❌'} DELETE draft {pid}: {r_del.status_code}")

else:
    print("\n❌ ABORTADO: Não conseguiu criar processo")

print("\n" + "=" * 60)
print("TESTES CONCLUÍDOS")
