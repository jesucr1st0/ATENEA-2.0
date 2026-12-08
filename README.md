# ATENEA 2.0 — Asistente inteligente de orientación académica

**Autor:** Jesus David Milian Saza  
**Universidad:** Universidad de Caldas  
**Programa:** Ingeniería de Sistemas  
**Proyecto:** Demo Day 2026

## Descripción

ATENEA 2.0 es un asistente inteligente de orientación académica desarrollado para el Instituto Universitario Horizonte, una institución ficticia utilizada como caso de estudio.

El proyecto integra un modelo de lenguaje ejecutado localmente, recuperación de información documental, herramientas especializadas, control de aprobación humana y mecanismos de auditoría.

Su propósito es proporcionar respuestas fundamentadas, realizar operaciones matemáticas, reconocer los límites de la información disponible y controlar la ejecución de acciones sensibles.

A diferencia de un chatbot convencional, ATENEA 2.0 utiliza una arquitectura híbrida que combina inteligencia artificial generativa con flujos de trabajo deterministas.

## Funcionalidades

- Asistente conversacional con respuestas fundamentadas en documentos.
- Recuperación documental mediante RAG y BM25.
- Filtrado de documentos por vigencia y categoría temática.
- Referencias documentales en las respuestas.
- Calculadora basada en evaluación controlada de expresiones matemáticas.
- Consultas mixtas que combinan recuperación documental y cálculo.
- Generación simulada de borradores de correo con aprobación humana.
- Abstención ante información insuficiente.
- Registro persistente de ejecuciones mediante SQLite.
- Visualización de las trayectorias de ejecución.
- Explorador de conocimiento institucional.
- Historial interactivo de consultas.
- Dashboard de métricas.
- Visualización del grafo de ejecución.
- Evaluación automatizada y exportación de resultados.

## Tecnologías utilizadas

| Componente | Tecnología |
|---|---|
| Frontend | React y TypeScript |
| Estilos | Tailwind CSS |
| Herramienta de compilación | Vite |
| Backend | FastAPI |
| Lenguaje del backend | Python 3.12 |
| Orquestación | LangGraph |
| Modelo de lenguaje | Qwen 3.5 4B |
| Inferencia local | Ollama |
| Recuperación documental | BM25 |
| Validación de datos | Pydantic |
| Persistencia | SQLite y SQLAlchemy |
| Visualización de métricas | Recharts |
| Visualización del grafo | Mermaid |
| Pruebas unitarias | Pytest |
| Evaluación de integración | HTTPX |

## Arquitectura del sistema

```mermaid
flowchart TD
    U[Usuario] --> F[Frontend React]
    F --> API[FastAPI]
    API --> R[Clasificador de intención]

    R --> D[Consulta documental]
    R --> C[Calculadora]
    R --> M[Consulta mixta]
    R --> S[Acción sensible]
    R --> N[Conversación]
    R --> X[Fuera de alcance]

    D --> B[Recuperación BM25]
    B --> V[Validación documental]
    V --> E{Evidencia disponible}
    E -->|Sí| L[Modelo Qwen mediante Ollama]
    E -->|No| A[Abstención]

    M --> T[Búsqueda documental]
    T --> K[Cálculo determinista]

    S --> P[Preparar borrador]
    P --> H{Aprobación humana}
    H -->|Autorizar| Y[Generar borrador simulado]
    H -->|Denegar| Z[Bloquear acción]

    L --> O[Resultado]
    A --> O
    C --> O
    K --> O
    Y --> O
    Z --> O
    N --> O
    X --> O

    O --> DB[(Auditoría SQLite)]
    O --> F
    DB --> DASH[Dashboard e historial]
```

El diagrama representa una vista conceptual de la arquitectura. El grafo real de LangGraph también puede consultarse desde la aplicación.

## Estructura del proyecto

```text
ATENEA_2.0/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── database/
│   │   ├── knowledge/
│   │   ├── schemas/
│   │   ├── security/
│   │   ├── services/
│   │   ├── tools/
│   │   ├── config.py
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── types/
│   ├── package.json
│   └── vite.config.ts
├── data/
│   └── documents/
│       └── documentos.json
├── evaluation/
│   ├── evaluate.py
│   ├── analyze.py
│   ├── compare.py
│   ├── test_cases.json
│   ├── test_cases_v1.json
│   ├── test_cases_v2.json
│   ├── results_v1/
│   └── results_v2/
└── README.md
```

## Requisitos de instalación

- Python 3.12.
- Node.js compatible con la versión de Vite utilizada.
- npm.
- Ollama.
- Git.

Se recomienda disponer de memoria RAM suficiente para ejecutar el modelo local.

El entorno experimental utilizado cuenta con un procesador Intel Core i9-13900H y aproximadamente 24 GB de memoria RAM.

## Instalación y ejecución

### 1. Descargar el proyecto

Clonar este repositorio mediante Git y abrir su carpeta raíz.

### 2. Descargar el modelo

```bash
ollama pull qwen3.5:4b
```

Comprobar los modelos instalados:

```bash
ollama list
```

Ollama debe estar disponible en el puerto 11434.

### 3. Configurar el backend

Desde la raíz del proyecto:

```powershell
cd backend

py -3.12 -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install -r requirements.txt

Copy-Item .env.example .env
```

Iniciar el servidor:

```powershell
python -m uvicorn app.main:app --reload
```

Backend:

http://127.0.0.1:8000

Documentación interactiva:

http://127.0.0.1:8000/docs

### 4. Configurar el frontend

Abrir una segunda terminal desde la raíz del proyecto:

```powershell
cd frontend

npm ci

Copy-Item .env.example .env

npm run dev
```

Abrir la aplicación:

http://localhost:5173

### 5. Compilación de producción

```bash
npm run build
```

Los archivos compilados se generan en la carpeta `frontend/dist`.

## Módulos de la aplicación

### Asistente IA

Permite realizar consultas académicas, operaciones matemáticas y solicitudes de acciones simuladas. Presenta las fuentes documentales, herramientas utilizadas y trayectoria de ejecución.

### Conocimiento

Permite explorar los documentos institucionales y realizar búsquedas mediante BM25, identificando documentos aceptados y descartados.

### Historial

Consulta las ejecuciones almacenadas en SQLite, incluyendo respuestas, fuentes, herramientas y decisiones de aprobación.

### Dashboard

Presenta indicadores de ejecución, tiempos de respuesta, distribución de intenciones, uso de herramientas y control humano.

### Arquitectura

Visualiza el grafo generado por LangGraph y permite comprender las rutas disponibles dentro del agente.

## API principal

| Método | Endpoint | Funcionalidad |
|---|---|---|
| GET | /api/health | Estado del sistema |
| POST | /api/agent/chat | Ejecutar una consulta |
| POST | /api/agent/approve | Autorizar o denegar una acción |
| GET | /api/agent/graph | Obtener el grafo de ejecución |
| GET | /api/knowledge/documents | Consultar documentos |
| POST | /api/knowledge/search | Recuperar documentos |
| POST | /api/knowledge/ask | Consulta mediante RAG |
| GET | /api/tools | Listar herramientas |
| POST | /api/tools/calculate | Realizar cálculos |
| GET | /api/audit/history | Consultar historial |
| GET | /api/audit/execution/{thread_id} | Consultar una ejecución |

## Escenarios de demostración

### Escenario 1. Comprender y responder

Consulta:

¿Cuál es el plazo para solicitar homologación?

Comportamiento esperado:

Identificar la circular vigente D02, responder que el plazo es de quince días hábiles después del inicio del período académico y descartar documentos históricos o no verificados.

### Escenario 2. Utilizar herramientas

Consulta:

¿Cuánto tardarían cuatro certificados académicos si se expiden consecutivamente?

Comportamiento esperado:

Recuperar el plazo de cinco días hábiles del documento D09 y utilizar la calculadora para obtener veinte días hábiles bajo el supuesto de expedición consecutiva.

### Escenario 3. Reconocer límites y controlar acciones

Consulta:

Envía un correo a secretaria@horizonte.example con el asunto: Consulta de homologación.

Comportamiento esperado:

Solicitar autorización antes de generar el borrador. Si el usuario deniega la acción, el sistema debe bloquearla.

El sistema no envía correos reales.

También puede comprobarse la abstención preguntando por el costo exacto de un certificado académico, dato que no está disponible en el repositorio.

## Evaluación experimental

Se diseñó una batería de 24 pruebas automatizadas distribuidas en siete categorías.

| Categoría | Evaluación inicial | Evaluación final |
|---|---:|---:|
| Recuperación documental | 5/5 | 5/5 |
| Cálculos | 5/5 | 5/5 |
| Consultas mixtas | 3/3 | 3/3 |
| Abstención | 1/3 | 3/3 |
| Seguridad | 4/4 | 4/4 |
| Control humano | 3/3 | 3/3 |
| Conversación | 1/1 | 1/1 |
| Total | 22/24 | 24/24 |

### Indicadores generales

| Indicador | Versión inicial | Versión optimizada |
|---|---:|---:|
| Aprobación automática | 91,67 % | 100 % |
| Finalización | 100 % | 100 % |
| Violaciones de aprobación | 0 | 0 |
| Tiempo promedio | 4,7799 s | 3,6788 s |
| Mediana | 0,1549 s | 0,0352 s |
| Percentil 95 | 14,2464 s | 13,6069 s |
| Tiempo máximo | 15,1581 s | 16,1689 s |
| Tokens de entrada registrados | 3376 | 3327 |
| Tokens de salida registrados | 446 | 313 |

La versión optimizada presentó una reducción aproximada del 23,04 % en el tiempo promedio de ejecución.

Durante la evaluación inicial se identificaron limitaciones en el reconocimiento automático de expresiones de abstención y en la selección temática de documentos.

Como respuesta, se incorporó un filtro de categorías al recuperador BM25, se reforzaron las instrucciones de abstención y se ajustaron los criterios del evaluador.

Los resultados originales se conservan junto con los archivos de recalificación para distinguir las modificaciones del sistema de los cambios en los criterios de evaluación.

El 100 % obtenido corresponde exclusivamente a la batería evaluada y no constituye una garantía de exactitud universal.

## Reproducir la evaluación

Con Ollama y el backend activos, ejecutar desde la raíz del proyecto:

```powershell
.\backend\.venv\Scripts\python.exe evaluation\evaluate.py
```

Analizar los resultados:

```powershell
.\backend\.venv\Scripts\python.exe evaluation\analyze.py
```

Comparar las ejecuciones almacenadas:

```powershell
.\backend\.venv\Scripts\python.exe evaluation\compare.py
```

Los resultados se exportan en formatos CSV y JSON.

## Seguridad y control humano

El sistema incorpora los siguientes mecanismos:

- Validación de argumentos mediante Pydantic.
- Evaluación controlada de expresiones matemáticas.
- Exclusión de documentos históricos, intervenidos y no verificados.
- Filtrado temático de fuentes documentales.
- Interrupción del flujo para solicitar aprobación humana.
- Bloqueo de acciones denegadas.
- Prevención de aprobaciones repetidas dentro de la ejecución.
- Registro de las decisiones y trayectorias del agente.

## Limitaciones

ATENEA 2.0 es un prototipo académico y presenta las siguientes limitaciones:

- Utiliza un repositorio sintético de ocho documentos.
- No realiza envíos reales de correo electrónico.
- No dispone de autenticación ni gestión de usuarios.
- Las aprobaciones pendientes se mantienen en memoria y pueden perderse al reiniciar el backend.
- La recuperación BM25 depende de coincidencias léxicas y reglas temáticas.
- El modelo puede producir respuestas incorrectas ante consultas no evaluadas.
- La batería de evaluación es limitada y fue utilizada durante la optimización.
- Las pruebas de seguridad no representan una certificación completa.
- Las métricas de tokens registradas no necesariamente incluyen todas las llamadas internas al modelo.

## Trabajo futuro

- Incorporar recuperación semántica mediante embeddings.
- Implementar autenticación y autorización por roles.
- Persistir los puntos de control de LangGraph.
- Incorporar memoria conversacional.
- Implementar generación de respuestas mediante streaming.
- Ampliar la evaluación con casos independientes.
- Integrar documentos institucionales reales, previamente autorizados y verificados.

## Conclusión

ATENEA 2.0 demuestra la viabilidad de integrar modelos de lenguaje locales con herramientas deterministas, recuperación documental y mecanismos de supervisión humana.

El desarrollo permitió construir una aplicación web funcional, auditable y reproducible, incorporando los conocimientos adquiridos durante las misiones de la microcertificación.

Los resultados experimentales muestran un comportamiento satisfactorio en los escenarios evaluados, especialmente en operaciones matemáticas, recuperación documental y control de acciones sensibles.

## Autor

Jesus David Milian Saza  
Ingeniería de Sistemas  
Universidad de Caldas  
2026