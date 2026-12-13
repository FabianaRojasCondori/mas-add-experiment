import json
import time
import statistics
from groq import Groq

API_KEY = "API_KEY_AQUI"
client = Groq(api_key=API_KEY)
MODELO = "openai/gpt-oss-120b"

with open("resultados_crudos.json", "r", encoding="utf-8") as f:
    datos = json.load(f)

def evaluar_respuesta(caso_nombre, propuesta_texto):
    prompt = f"""
    Evalúa esta arquitectura generada para '{caso_nombre}' (que tenía 5 escenarios EA-01 a EA-05 y 3 restricciones R-01 a R-03).
    Cuenta con rigor técnico y devuelve estrictamente este JSON:
    {{
      "ea_cubiertos": int (de 0 a 5, cuántos escenarios EA-01..EA-05 tienen una táctica real),
      "decisiones_totales": int (total de decisiones o patrones propuestos),
      "decisiones_trazables": int (cuántas decisiones indican explícitamente qué ID EA, RF o R resuelven),
      "afirmaciones_totales": int (total de afirmaciones técnicas verificables),
      "afirmaciones_erroneas": int (cuántas contradicen restricciones R-01..R-03 o tienen errores técnicos)
    }}
    Propuesta a evaluar:
    {propuesta_texto}
    """
    for _ in range(5):
        try:
            resp = client.chat.completions.create(
                model=MODELO,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                response_format={"type": "json_object"}
            )
            r = json.loads(resp.choices[0].message.content)
            ca = min(100.0, (r["ea_cubiertos"] / 5.0) * 100)
            it = min(100.0, (r["decisiones_trazables"] / max(1, r["decisiones_totales"])) * 100)
            tla = max(0.0, (1.0 - (r["afirmaciones_erroneas"] / max(1, r["afirmaciones_totales"]))) * 100)
            return ca, it, tla
        except Exception:
            time.sleep(8)
    return 0.0, 0.0, 0.0

por_caso = {}
for item in datos:
    cid = f"{item['caso_id']}: {item['caso_nombre']}"
    por_caso.setdefault(cid, {"single": [], "mas": [], "ciclos": []})
    
    print(f"Evaluando {cid} - Corrida {item['corrida']}...")
    por_caso[cid]["single"].append(evaluar_respuesta(cid, item["single_llm"]))
    time.sleep(3)
    por_caso[cid]["mas"].append(evaluar_respuesta(cid, item["mas_add"]["arquitectura_final"]))
    por_caso[cid]["ciclos"].append(item["mas_add"]["iteraciones_auditoria"])
    time.sleep(3)

print("\n=== TABLA II: PROMEDIOS POR CASO ===")
all_s_ca, all_s_it, all_s_tla = [], [], []
all_m_ca, all_m_it, all_m_tla = [], [], []

for cid, vals in por_caso.items():
    s_ca = statistics.mean(x[0] for x in vals["single"])
    s_it = statistics.mean(x[1] for x in vals["single"])
    s_tla = statistics.mean(x[2] for x in vals["single"])
    
    m_ca = statistics.mean(x[0] for x in vals["mas"])
    m_it = statistics.mean(x[1] for x in vals["mas"])
    m_tla = statistics.mean(x[2] for x in vals["mas"])
    ciclos = statistics.mean(vals["ciclos"])

    all_s_ca.append(s_ca); all_s_it.append(s_it); all_s_tla.append(s_tla)
    all_m_ca.append(m_ca); all_m_it.append(m_it); all_m_tla.append(m_tla)

    print(f"{cid}")
    print(f"  Single-LLM -> CA: {s_ca:.1f}% | IT: {s_it:.1f}% | TLA: {s_tla:.1f}%")
    print(f"  MAS-ADD    -> CA: {m_ca:.1f}% | IT: {m_it:.1f}% | TLA: {m_tla:.1f}% | Ciclos: {ciclos:.2f}")

print("\n=== TABLA III: CONSOLIDADO GLOBAL (MEDIA ± DESV. EST.) ===")
for nombre, s_list, m_list in [("CA", all_s_ca, all_m_ca), ("IT", all_s_it, all_m_it), ("TLA", all_s_tla, all_m_tla)]:
    s_mean, s_sd = statistics.mean(s_list), statistics.stdev(s_list)
    m_mean, m_sd = statistics.mean(m_list), statistics.stdev(m_list)
    print(f"{nombre}: Single={s_mean:.1f}% ± {s_sd:.1f}% | MAS-ADD={m_mean:.1f}% ± {m_sd:.1f}% | Mejora=+{m_mean - s_mean:.1f}%")