# MAS-ADD

**Orquestación multiagente guiada por Attribute-Driven Design (ADD)**

Repositorio de artefactos experimentales, plantillas de prompts y registros
crudos del artículo:

> **¿Pueden los agentes de IA diseñar arquitecturas de software confiables?**

**Autores:** Fabiana Paola Rojas Condori y Flor de Liz Velazque Quispe  
**Institución:** Escuela Profesional de Ingeniería de Sistemas, Universidad Nacional
de San Agustín, Arequipa, Perú.

## 1. Descripción del experimento

Este proyecto compara dos enfoques de diseño arquitectónico bajo el método
Attribute-Driven Design:

- **MAS-ADD:** Orquestación secuencial de tres agentes con auditoría acotada.
- **Single-LLM:** Enfoque individual sin orquestación ni auditoría.

### Configuración experimental

| Parámetro | Valor |
| --- | --- |
| Modelo fundacional | `openai/gpt-oss-120b` |
| Proveedor | Groq API |
| Temperatura del experimento | `0.2` |
| Evaluación determinista | `0.0` |
| Formato de intercambio | JSON estricto |
| Casos de estudio | 5 dominios |
| Corridas por caso | 3 |
| Ejecuciones totales | 30 arquitecturas |

Los casos evaluados son:

1. Sistema de pagos en línea.
2. Plataforma de telemedicina.
3. Sistema de transporte en tiempo real.
4. E-commerce de alta concurrencia.
5. Sistema académico distribuido.

## 2. Estructura del repositorio

```text
experimento_mas_add/
├── README.md               # Documentación del experimento
├── .gitignore              # Archivos excluidos del control de versiones
├── experimento.py          # Orquestación MAS-ADD y línea base
├── calcular_metricas.py    # Cálculo de CA, IT y TLA
└── resultados_crudos.json  # Salidas completas de las ejecuciones
```

## 3. Plantillas de prompts

### Línea base: Single-LLM

**System prompt**

```text
Eres un arquitecto de software experto en Attribute-Driven Design (ADD).
Responde únicamente en formato JSON.
```

**User prompt**

```text
Diseña la arquitectura de software para la siguiente especificación siguiendo
el método ADD. Devuelve un JSON con las claves:
"patrones_seleccionados", "tacticas_por_atributo", "decisiones_adr" y
"justificacion_general".
```

### Arquitectura propuesta: MAS-ADD

#### Agente 1: Analista de Drivers Arquitectónicos (`A1`)

**System prompt**

```text
Eres el Agente 1 (Analista de Drivers Arquitectónicos). Extrae y estructura en
JSON los requisitos funcionales (RF), restricciones (R) y escenarios de
atributos de calidad (EA) priorizados.
```

**Salida esperada**

Un objeto JSON con las listas `RF`, `R` y `EA`.

#### Agente 2: Arquitecto ADD (`A2`)

**System prompt**

```text
Eres el Agente 2 (Arquitecto ADD). Selecciona patrones y tácticas para cada EA
y RF, respetando estrictamente las restricciones R. Genera ADRs con
trazabilidad explícita, indicando exactamente qué ID de EA, RF o R resuelve
cada decisión.
```

Después de recibir hallazgos críticos del auditor, el Agente 2 refina su
propuesta durante una de las dos iteraciones de corrección permitidas.

#### Agente 3: Auditor de Fiabilidad (`A3`)

**System prompt**

```text
Eres el Agente 3 (Auditor de Fiabilidad). Verifica rigurosamente:

1. ¿Están cubiertos todos los escenarios EA-01 a EA-05?
2. ¿Cada decisión tiene trazabilidad explícita hacia un ID EA, RF o R?
3. ¿Hay alucinaciones técnicas o violaciones a las restricciones R?

Devuelve estrictamente el siguiente JSON:
{"aprobado": true/false, "hallazgos_criticos": ["lista de errores"]}
```

## 4. Instrucciones de reproducción

### Clonar el repositorio

```bash
git clone https://github.com/FabianaRojasCondori/mas-add-experiment.git
cd mas-add-experiment
```

### Crear un entorno y instalar dependencias

```bash
python -m venv venv
```

En Windows:

```bat
venv\Scripts\activate
pip install groq
```

En Linux o macOS:

```bash
source venv/bin/activate
pip install groq
```

### Configurar la API

Reemplace el valor de `API_KEY` en `experimento.py` y
`calcular_metricas.py` por una clave válida de Groq:

```python
API_KEY = "API_KEY_AQUI"
```

### Ejecutar el experimento

```bash
python experimento.py
python calcular_metricas.py
```

El primer comando genera `resultados_crudos.json`. El segundo carga ese archivo
y muestra los resultados consolidados por caso y de forma global.

## 5. Métricas evaluadas

| Métrica | Definición |
| --- | --- |
| **CA**: Cobertura de atributos | Porcentaje de escenarios de calidad cubiertos por tácticas reales |
| **IT**: Índice de trazabilidad | Porcentaje de decisiones que indican explícitamente sus IDs de trazabilidad |
| **TLA**: Tasa libre de alucinaciones | Porcentaje de afirmaciones técnicas que no contradicen restricciones ni contienen errores técnicos |

## 6. Resumen de resultados consolidados

| Métrica | Single-LLM | MAS-ADD | Mejora |
| --- | ---: | ---: | ---: |
| Cobertura de atributos (`CA`) | 97.3% ± 3.7% | 100.0% ± 0.0% | +2.7% |
| Índice de trazabilidad (`IT`) | 26.7% ± 11.1% | 91.0% ± 20.1% | +64.3% |
| Tasa libre de alucinaciones (`TLA`) | 99.5% ± 1.0% | 99.8% ± 0.4% | +0.3% |
