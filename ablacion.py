import os
import json
import time
import statistics
from groq import Groq

# 1. PEGA AQUÍ TU API KEY DE GROQ (bórrala antes de subir a GitHub)
API_KEY = "api_key_aqui"
client = Groq(api_key=API_KEY)

MODELO_GEN = "openai/gpt-oss-120b"
MODELO_JUEZ = "qwen/qwen3.8-27b"

CASOS_ESTUDIO = [
    {
        "id": "Caso 1",
        "nombre": "Sistema de pagos en línea",
        "especificacion": """Dominio: Pasarela transaccional financiera. RF-01: Procesar pagos. RF-02: Validar fraude en tiempo real. RF-03: Ejecutar reembolsos. RF-04: Conciliación diaria. RF-05: Webhooks. RF-06: Historial. R-01: Cumplimiento PCI-DSS. R-02: Base de datos relacional ACID para ledger. R-03: Prohibido duplicar transacciones. EA-01 (Seguridad): Rechazar/cifrar payloads en <10ms. EA-02 (Integridad): Idempotencia ante fallo de red. EA-03 (Disponibilidad): Aislar fallo de antifraude (99.95%). EA-04 (Rendimiento): 1,500 TPS en <400ms. EA-05 (Auditabilidad): Logs inmutables en <5s."""
    },
    {
        "id": "Caso 2",
        "nombre": "Plataforma de telemedicina",
        "especificacion": """Dominio: Consultas médicas remotas e historial clínico. RF-01: Agendar citas. RF-02: Videollamadas encriptadas. RF-03: Recetas electrónicas. RF-04: Historial unificado. RF-05: Intercambio con laboratorios. RF-06: Recordatorios. R-01: Estándar HL7/FHIR. R-02: Privacidad HIPAA. R-03: Archivos médicos separados de datos transaccionales. EA-01 (Confidencialidad): Bloquear acceso no autorizado y auditar. EA-02 (Interoperabilidad): Integrar HL7/FHIR en <2s. EA-03 (Disponibilidad): Conmutar servidor caído en <15s. EA-04 (Rendimiento): 500 médicos cargando imágenes en <1.5s. EA-05 (Trazabilidad): Versionar cambios de prescripción."""
    },
    {
        "id": "Caso 3",
        "nombre": "Sistema de transporte en tiempo real",
        "especificacion": """Dominio: Seguimiento GPS de flotas y despacho dinámico. RF-01: Ingerir GPS cada 3s. RF-02: Asignar vehículos cercanos. RF-03: Calcular ETA. RF-04: Mapa en vivo. RF-05: Alertas de desvío. RF-06: Reportes de kilómetros. R-01: Event streaming para telemetría. R-02: Redes 3G/4G intermitentes. R-03: Prohibido SQL síncrono directo para posiciones en vivo. EA-01 (Baja latencia): 10,000 vehículos reflejados en <500ms. EA-02 (Tolerancia a fallos): Buffer local offline por 2 min sin perder ruta. EA-03 (Escalabilidad): +200% flota sin lag. EA-04 (Disponibilidad): Fallo de nodo broker sin perder mensajes. EA-05 (Rendimiento): 5 conductores cercanos en <200ms."""
    },
    {
        "id": "Caso 4",
        "nombre": "E-commerce de alta concurrencia",
        "especificacion": """Dominio: Tienda online para Cyber Days. RF-01: Buscar catálogo de 500k productos. RF-02: Carrito persistente. RF-03: Órdenes y reserva de stock. RF-04: Cupones dinámicos. RF-05: Rastreo de envío. RF-06: Reseñas. R-01: Separar lectura de catálogo de escritura de órdenes. R-02: Caché distribuida obligatoria. R-03: Contenedores orquestados. EA-01 (Elasticidad): De 500 a 50,000 usuarios en 5 min. EA-02 (Rendimiento): Búsquedas en <150ms. EA-03 (Consistencia eventual): Evitar sobreventa de última unidad. EA-04 (Degradación elegante): Si cae reseñas, checkout sigue al 100%. EA-05 (Disponibilidad): Despliegue zero-downtime."""
    },
    {
        "id": "Caso 5",
        "nombre": "Sistema académico distribuido",
        "especificacion": """Dominio: Plataforma universitaria multi-sede. RF-01: Matrícula en línea. RF-02: Calificaciones y actas. RF-03: Planes por facultad. RF-04: Certificados verificables. RF-05: Sincronizar asistencia. RF-06: SSO institucional. R-01: Multi-tenant con aislamiento lógico por sede. R-02: Reglas de evaluación sin recompilar núcleo. R-03: RPO máximo 15 min. EA-01 (Modificabilidad): Cambiar fórmula de notas por configuración en <1 día. EA-02 (Aislamiento): Reporte pesado en Sede A no degrada Sede B. EA-03 (Recuperación): Restaurar centro de datos en <30 min. EA-04 (Concurrencia): 15,000 estudiantes en primer minuto de matrícula. EA-05 (Seguridad): RBAC deniega y audita acceso a cursos no asignados."""
    }
]

ESQUEMA_ID = """Devuelve estrictamente JSON: {"adrs": [{"id": "ADR-01", "patron_o_tactica": "...", "ids_resueltos": ["EA-01", "RF-01", "R-01"], "justificacion": "..."}]}. Cada ADR debe citar explícitamente los IDs exactos (EA, RF, R) que resuelve."""

def llamar(modelo, mensajes, temp=0.2):
    for _ in range(5):
        try:
            t0 = time.perf_counter()
            r = client.chat.completions.create(
                model=modelo, messages=mensajes, temperature=temp,
                response_format={"type": "json_object"}
            )
            return r.choices[0].message.content, (r.usage.total_tokens if r.usage else 0), (time.perf_counter() - t0)
        except Exception as e:
            print(f"  [Reintento: {e}]")
            time.sleep(8)
    return "{}", 0, 0.0

def juzgar(esp, prop):
    p = f"""Evalúa en JSON: {{"ea_cubiertos": int(0..5), "tot": int, "trazables": int, "afirm_tot": int, "afirm_err": int}}.
    ea_cubiertos: escenarios EA-01..05 atendidos. tot: total ADRs. trazables: ADRs que citan IDs reales (EA/RF/R). afirm_tot: afirmaciones técnicas. afirm_err: contradicciones con R-01..03.
    Esp: {esp}\nProp: {prop}"""
    txt, _, _ = llamar(MODELO_JUEZ, [{"role": "user", "content": p}], temp=0.0)
    try:
        r = json.loads(txt)
        ca = min(100.0, (r["ea_cubiertos"] / 5.0) * 100)
        it = min(100.0, (r["trazables"] / max(1, r["tot"])) * 100)
        tla = max(0.0, (1.0 - r["afirm_err"] / max(1, r["afirm_tot"])) * 100)
        return ca, it, tla
    except Exception:
        return 0.0, 0.0, 100.0

res = {k: {"ca": [], "it": [], "tla": [], "tok": [], "lat": []} for k in ["single_esquema", "self_refine", "mas_sin_auditor", "mas_completo"]}
salida_raw = []

for c in CASOS_ESTUDIO:
    print(f"Procesando {c['id']}...")
    esp = c["especificacion"]

    # 1. Single-LLM + Mismo Esquema IDs
    t1, tok1, l1 = llamar(MODELO_GEN, [{"role": "system", "content": f"Arquitecto ADD. {ESQUEMA_ID}"}, {"role": "user", "content": esp}])
    time.sleep(3)

    # 2. Single-LLM + Self-Refine (2 turnos)
    t2_a, tok2a, l2a = llamar(MODELO_GEN, [{"role": "system", "content": f"Arquitecto ADD. {ESQUEMA_ID}"}, {"role": "user", "content": esp}])
    time.sleep(3)
    t2, tok2b, l2b = llamar(MODELO_GEN, [
        {"role": "system", "content": f"Arquitecto ADD. {ESQUEMA_ID}"},
        {"role": "user", "content": esp},
        {"role": "assistant", "content": t2_a},
        {"role": "user", "content": f"Revisa tu salida, corrige omisiones de EA, citas de IDs y violaciones a R. Devuelve JSON final.\n{ESQUEMA_ID}"}
    ])
    time.sleep(3)

    # 3. MAS-ADD sin Auditor (A1 -> A2)
    a1, tok_a1, l_a1 = llamar(MODELO_GEN, [{"role": "system", "content": "Analista ADD. Extrae RF, R y EA en JSON."}, {"role": "user", "content": esp}])
    time.sleep(3)
    a2, tok_a2, l_a2 = llamar(MODELO_GEN, [{"role": "system", "content": f"Arquitecto ADD. {ESQUEMA_ID}"}, {"role": "user", "content": a1}])
    time.sleep(3)

    # 4. MAS-ADD Completo (+ Auditor A3)
    a3, tok_a3, l_a3 = llamar(MODELO_GEN, [{"role": "system", "content": 'Auditor ADD. Verifica EA-01..05, IDs y restricciones R. JSON: {"aprobado": bool, "hallazgos": []}'}, {"role": "user", "content": f"Esp:{esp}\nProp:{a2}"}])
    time.sleep(3)
    aud = json.loads(a3)
    a2_final, tok_fix, l_fix = a2, 0, 0.0
    if not aud.get("aprobado", True) and aud.get("hallazgos"):
        a2_final, tok_fix, l_fix = llamar(MODELO_GEN, [{"role": "system", "content": f"Arquitecto ADD. {ESQUEMA_ID}"}, {"role": "user", "content": f"Drivers:{a1}\nProp:{a2}\nCorrige:{aud['hallazgos']}"}])
        time.sleep(3)

    pares = [
        ("single_esquema", t1, tok1, l1),
        ("self_refine", t2, tok2a + tok2b, l2a + l2b),
        ("mas_sin_auditor", a2, tok_a1 + tok_a2, l_a1 + l_a2),
        ("mas_completo", a2_final, tok_a1 + tok_a2 + tok_a3 + tok_fix, l_a1 + l_a2 + l_a3 + l_fix)
    ]
    for nombre, prop, tk, lt in pares:
        ca, it, tla = juzgar(esp, prop)
        res[nombre]["ca"].append(ca); res[nombre]["it"].append(it); res[nombre]["tla"].append(tla)
        res[nombre]["tok"].append(tk); res[nombre]["lat"].append(lt)
        time.sleep(2)

    salida_raw.append({"caso": c["id"], "single_esquema": t1, "self_refine": t2, "mas_sin_auditor": a2, "mas_completo": a2_final})

with open("resultados_ablacion.json", "w", encoding="utf-8") as f:
    json.dump(salida_raw, f, indent=2, ensure_ascii=False)

print("\n=== TABLA IV: ESTUDIO DE ABLACIÓN Y COSTO COMPUTACIONAL ===")
for k, v in res.items():
    print(f"{k:16s} | CA: {statistics.mean(v['ca']):5.1f}% | IT: {statistics.mean(v['it']):5.1f}% | TLA: {statistics.mean(v['tla']):5.1f}% | Tokens: {statistics.mean(v['tok']):6.0f} | Latencia: {statistics.mean(v['lat']):4.1f}s")