import os
import json
import time
from groq import Groq

API_KEY = "API_KEY_AQUI"
client = Groq(api_key=API_KEY)
MODELO = "openai/gpt-oss-120b"

CASOS_ESTUDIO = [
    {
        "id": "Caso 1",
        "nombre": "Sistema de pagos en línea",
        "especificacion": """
        Dominio: Pasarela transaccional financiera para comercios electrónicos.
        Requisitos Funcionales:
        RF-01: Procesar pagos con tarjeta y billeteras digitales.
        RF-02: Validar fraude en tiempo real antes de aprobar cobros.
        RF-03: Ejecutar reembolsos totales y parciales.
        RF-04: Generar comprobantes y conciliación diaria automática.
        RF-05: Notificar estados de transacción vía webhooks a comercios.
        RF-06: Consultar historial de movimientos por comercio.
        Restricciones:
        R-01: Cumplimiento estricto de PCI-DSS (datos cifrados en tránsito y reposo).
        R-02: Base de datos relacional ACID obligatoria para el libro mayor (ledger).
        R-03: Prohibido procesar transacciones duplicadas ante reintentos de red.
        Escenarios de Atributos de Calidad:
        EA-01 (Seguridad): Un atacante intenta interceptar o alterar payloads de pago en tránsito; el sistema rechaza la petición y cifra datos sensibles en <10ms.
        EA-02 (Consistencia/Integridad): Ocurre un fallo de red durante un cobro; el sistema garantiza idempotencia sin duplicar cargos al cliente.
        EA-03 (Disponibilidad): Un proveedor externo de validación antifraude deja de responder; el sistema aísla el fallo y mantiene disponibilidad del 99.95%.
        EA-04 (Rendimiento): Se reciben 1,500 transacciones por segundo en horario pico; el sistema procesa el 95% en menos de 400ms.
        EA-05 (Auditabilidad): Un auditor solicita el rastro completo de una transacción disputada; el sistema entrega logs inmutables en menos de 5 segundos.
        """
    },
    {
        "id": "Caso 2",
        "nombre": "Plataforma de telemedicina",
        "especificacion": """
        Dominio: Sistema de consultas médicas remotas e historial clínico electrónico.
        Requisitos Funcionales:
        RF-01: Agendar y gestionar citas médicas virtuales.
        RF-02: Realizar videollamadas clínicas encriptadas.
        RF-03: Registrar diagnósticos y recetas electrónicas.
        RF-04: Consultar historial clínico unificado del paciente.
        RF-05: Intercambiar expedientes con laboratorios externos.
        RF-06: Enviar recordatorios de medicación y citas.
        Restricciones:
        R-01: Interoperabilidad obligatoria mediante estándar HL7/FHIR.
        R-02: Cumplimiento de privacidad médica (HIPAA / Ley de protección de datos de salud).
        R-03: Almacenamiento de archivos médicos (imágenes/PDF) separado de datos transaccionales.
        Escenarios de Atributos de Calidad:
        EA-01 (Confidencialidad): Un usuario sin permisos intenta acceder al expediente de otro paciente; el sistema bloquea el acceso y registra la alerta de seguridad.
        EA-02 (Interoperabilidad): Un laboratorio externo envía resultados en formato HL7/FHIR; el sistema los integra sin pérdida de datos en <2 segundos.
        EA-03 (Disponibilidad): Cae un servidor regional durante horario de consulta; el sistema conmuta automáticamente manteniendo activas las sesiones en <15 segundos.
        EA-04 (Rendimiento): 500 médicos consultan historiales con imágenes diagnósticas simultáneamente; la carga inicial ocurre en menos de 1.5 segundos.
        EA-05 (Trazabilidad clínica): Un médico modifica una prescripción; el sistema versiona el cambio conservando el autor y marca de tiempo original.
        """
    },
    {
        "id": "Caso 3",
        "nombre": "Sistema de transporte en tiempo real",
        "especificacion": """
        Dominio: Plataforma de seguimiento GPS de flotas urbanas y despacho dinámico.
        Requisitos Funcionales:
        RF-01: Ingerir coordenadas GPS de vehículos cada 3 segundos.
        RF-02: Asignar dinámicamente vehículos cercanos a solicitudes de pasajeros.
        RF-03: Calcular tiempos estimados de llegada (ETA) según tráfico.
        RF-04: Visualizar ubicación en vivo de la flota en mapas.
        RF-05: Emitir alertas de desvío de ruta o exceso de velocidad.
        RF-06: Generar reportes de kilómetros recorridos por turno.
        Restricciones:
        R-01: Procesamiento basado en flujos de eventos (event streaming) para telemetría.
        R-02: Los dispositivos móviles de los conductores operan en redes 3G/4G intermitentes.
        R-03: No utilizar consultas SQL síncronas directas para actualizar posiciones en vivo.
        Escenarios de Atributos de Calidad:
        EA-01 (Baja latencia): 10,000 vehículos envían telemetría simultánea; la posición se refleja en el panel de monitoreo en menos de 500ms.
        EA-02 (Tolerancia a fallos de red): Un vehículo pierde señal en un túnel por 2 minutos; al reconectar, sincroniza el buffer local sin perder la ruta.
        EA-03 (Escalabilidad): La flota crece un 200% en horas punta; los consumidores de eventos escalan horizontalmente sin acumular retraso (lag).
        EA-04 (Disponibilidad): Falla un nodo del broker de mensajería; el sistema continúa procesando despachos sin pérdida de mensajes.
        EA-05 (Rendimiento de consulta): Un pasajero solicita un vehículo; el sistema calcula los 5 conductores más cercanos en menos de 200ms.
        """
    },
    {
        "id": "Caso 4",
        "nombre": "E-commerce de alta concurrencia",
        "especificacion": """
        Dominio: Plataforma minorista online orientada a eventos masivos (Cyber Days).
        Requisitos Funcionales:
        RF-01: Buscar y filtrar catálogo de 500,000 productos.
        RF-02: Gestionar carrito de compras persistente.
        RF-03: Procesar órdenes de compra y reserva de stock.
        RF-04: Aplicar cupones y reglas de descuentos dinámicos.
        RF-05: Rastrear estado de envío de pedidos.
        RF-06: Publicar reseñas y calificaciones de productos.
        Restricciones:
        R-01: Separar la carga de lectura del catálogo de la escritura de órdenes.
        R-02: Uso obligatorio de caché distribuida para sesiones y catálogo caliente.
        R-03: Despliegue en contenedores orquestados en la nube.
        Escenarios de Atributos de Calidad:
        EA-01 (Elasticidad): El tráfico sube de 500 a 50,000 usuarios concurrentes en 5 minutos; la plataforma autoescala instancias automáticamente.
        EA-02 (Rendimiento bajo carga): Durante un pico de ventas, las búsquedas de catálogo responden en menos de 150ms.
        EA-03 (Consistencia eventual): Dos usuarios compran la última unidad simultáneamente; el sistema evita sobreventa mediante reserva temporal y reconciliación.
        EA-04 (Degradación elegante): El servicio de reseñas colapsa por sobrecarga; el flujo de compra (checkout) sigue operando al 100%.
        EA-05 (Disponibilidad): Se despliega una nueva versión durante horario comercial; la actualización ocurre con cero tiempo de inactividad (zero-downtime).
        """
    },
    {
        "id": "Caso 5",
        "nombre": "Sistema académico distribuido",
        "especificacion": """
        Dominio: Infraestructura universitaria multi-sede de gestión curricular y matrículas.
        Requisitos Funcionales:
        RF-01: Gestionar matrícula en línea por periodos académicos.
        RF-02: Registrar calificaciones y actas oficiales por docente.
        RF-03: Administrar planes de estudio independientes por facultad/sede.
        RF-04: Emitir certificados de estudios verificables.
        RF-05: Sincronizar asistencia y horarios entre sedes regionales.
        RF-06: Integrar autenticación institucional única (SSO).
        Restricciones:
        R-01: Arquitectura multi-tenant con aislamiento lógico de datos por sede.
        R-02: Permitir agregar nuevas reglas de evaluación sin recompilar el núcleo.
        R-03: RPO (Punto Objetivo de Recuperación) máximo de 15 minutos ante desastres.
        Escenarios de Atributos de Calidad:
        EA-01 (Modificabilidad): Una facultad cambia su fórmula de cálculo de notas; el cambio se despliega mediante configuración/plugins en menos de 1 día sin afectar otras sedes.
        EA-02 (Multitenencia/Aislamiento): Un administrador de la Sede A ejecuta un reporte pesado; el rendimiento de la Sede B no se degrada.
        EA-03 (Recuperación ante desastres): Un fallo eléctrico deja inoperativo el centro de datos principal; el sistema restaura operaciones en sede secundaria en <30 minutos.
        EA-04 (Concurrencia): 15,000 estudiantes ingresan en el primer minuto de matrícula; el sistema gestiona cupos mediante colas sin caídas.
        EA-05 (Seguridad): Un docente intenta modificar notas de un curso no asignado; el control de acceso basado en roles (RBAC) deniega y audita el intento.
        """
    }
]


def llamar_llm(prompt_sistema, prompt_usuario, json_mode=True):
    if json_mode and "json" not in prompt_usuario.lower():
        prompt_usuario += "\nResponde estrictamente en formato JSON."

    kwargs = {
        "model": MODELO,
        "messages": [
            {"role": "system", "content": prompt_sistema},
            {"role": "user", "content": prompt_usuario}
        ],
        "temperature": 0.2
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    for intento in range(6):
        try:
            resp = client.chat.completions.create(**kwargs)
            return resp.choices[0].message.content
        except Exception as e:
            espera = (intento + 1) * 10
            print(f"    [Detalle: {e} | Reintentando en {espera}s...]")
            time.sleep(espera)
    raise RuntimeError("No se pudo conectar tras varios intentos.")


# LÍNEA BASE: SINGLE-LLM (Zero-Shot)
def ejecutar_single_llm(especificacion):
    sys_prompt = "Eres un arquitecto de software experto en Attribute-Driven Design (ADD). Responde únicamente en formato JSON."
    user_prompt = f"""
    Diseña la arquitectura de software para la siguiente especificación siguiendo el método ADD.
    Devuelve un JSON con las claves: "patrones_seleccionados", "tacticas_por_atributo", "decisiones_adr", "justificacion_general".

    Especificación:
    {especificacion}
    """
    return llamar_llm(sys_prompt, user_prompt, json_mode=True)


# ARQUITECTURA PROPUESTA: MAS-ADD (3 Agentes + Bucle máx. 2 iteraciones)
def ejecutar_mas_add(especificacion):
    # AGENTE 1: Analista de Drivers Arquitectónicos
    p1_sys = "Eres el Agente 1 (Analista de Drivers Arquitectónicos). Extrae y estructura en JSON los RF, Restricciones (R) y Escenarios de Calidad (EA) priorizados."
    salida_a1 = llamar_llm(p1_sys, f"Analiza esta especificación y devuelve JSON con 'RF', 'R' y 'EA':\n{especificacion}")
    time.sleep(5)

    # AGENTE 2: Arquitecto ADD
    p2_sys = """Eres el Agente 2 (Arquitecto ADD). Selecciona patrones y tácticas para cada EA y RF, respetando estrictamente las restricciones R.
    Genera ADRs con trazabilidad explícita (indicando exactamente qué ID de EA, RF y R resuelve cada decisión). Devuelve JSON."""

    hallazgos = ""
    iteraciones_usadas = 0
    salida_a2 = ""

    for t in range(3):  # t = 0 (inicial), t = 1 (corrección 1), t = 2 (corrección 2)
        prompt_a2 = f"Drivers estructurados:\n{salida_a1}\n"
        if hallazgos:
            prompt_a2 += f"\nCORRIGE ESTOS HALLAZGOS DEL AUDITOR (Iteración {t}):\n{hallazgos}"
        prompt_a2 += "\nDevuelve tu propuesta en formato JSON."

        salida_a2 = llamar_llm(p2_sys, prompt_a2)
        time.sleep(5)

        # AGENTE 3: Auditor de Fiabilidad
        p3_sys = """Eres el Agente 3 (Auditor de Fiabilidad). Verifica rigurosamente:
        1) ¿Están cubiertos TODOS los EA (EA-01 a EA-05)?
        2) ¿Cada decisión tiene trazabilidad explícita hacia un ID (EA, RF o R)?
        3) ¿Hay alucinaciones técnicas o violaciones a las restricciones R?
        Devuelve estrictamente este JSON: {"aprobado": true/false, "hallazgos_criticos": ["lista de errores si aprobado es false"]}"""

        prompt_a3 = f"Especificación original:\n{especificacion}\n\nPropuesta del Arquitecto:\n{salida_a2}\n\nDevuelve el dictamen en JSON."
        salida_a3_raw = llamar_llm(p3_sys, prompt_a3)
        time.sleep(5)

        try:
            auditoria = json.loads(salida_a3_raw)
            if auditoria.get("aprobado", False) or len(auditoria.get("hallazgos_criticos", [])) == 0:
                break
            hallazgos = json.dumps(auditoria["hallazgos_criticos"], ensure_ascii=False)
            iteraciones_usadas += 1
        except Exception:
            break

    return {
        "iteraciones_auditoria": iteraciones_usadas,
        "drivers_a1": salida_a1,
        "arquitectura_final": salida_a2
    }


# EJECUCIÓN DEL EXPERIMENTO (5 casos x 3 corridas)
if __name__ == "__main__":
    K_CORRIDAS = 3
    resultados_totales = []

    for caso in CASOS_ESTUDIO:
        print(f"=== Ejecutando {caso['id']}: {caso['nombre']} ===")
        for k in range(1, K_CORRIDAS + 1):
            print(f"  Corrida {k}/{K_CORRIDAS}...")
            res_single = ejecutar_single_llm(caso["especificacion"])
            time.sleep(6)
            res_mas = ejecutar_mas_add(caso["especificacion"])
            time.sleep(6)

            resultados_totales.append({
                "caso_id": caso["id"],
                "caso_nombre": caso["nombre"],
                "corrida": k,
                "single_llm": res_single,
                "mas_add": res_mas
            })

            # Guardado progresivo tras cada corrida
            with open("resultados_crudos.json", "w", encoding="utf-8") as f:
                json.dump(resultados_totales, f, indent=2, ensure_ascii=False)

    print("\n¡Listo! Revisa el archivo 'resultados_crudos.json'.")