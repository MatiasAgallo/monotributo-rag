# Documentación – Sistema RAG “Monotributo AFIP”

**Proyecto:** Asistente virtual con Recuperación Aumentada por Recuperación (RAG) para responder consultas sobre Monotributo en Argentina.  
**Stack:** FastAPI + Cohere (Embeddings + Chat) + ChromaDB + Streamlit.  
**Propósito:** Responder únicamente con base en documentación cargada, reduciendo alucinaciones y manteniendo trazabilidad de fuentes.

---

## 1) Resumen

El sistema implementa un flujo RAG clásico:

1. **Retrieval:** transforma la pregunta en un embedding y recupera los textos más similares desde **ChromaDB**.  
2. **Augmentation:** arma un contexto con los fragmentos recuperados.  
3. **Generation:** envía pregunta + contexto a un LLM junto con reglas estrictas de respuesta (grounding, tono, seguridad).  
4. **Transparencia:** devuelve respuesta + fuentes + similitud y un `grounded`.

---

## 2) Alcance

### Alcance
- Consultas generales sobre Monotributo (inscripción, categorías, facturación, recategorización, exclusión, controles, etc.) 
- No reemplaza asesoramiento profesional: para casos particulares recomienda consultar a contador/AFIP.

### Fuera de alcance
- Interpretaciones legales personalizadas.
- Información “en tiempo real” si el corpus no está actualizado (p. ej., montos o cambios normativos posteriores).

---

## 3) Arquitectura

**Frontend (Streamlit)** → **API (FastAPI)** → **RAGService**  
- RAGService usa:
  - **VectorStore (ChromaDB PersistentClient)** para almacenar y buscar embeddings
  - **Cohere Embed v3 (multilingual)** para embeddings
  - **Cohere Chat (Command A)** para generar la respuesta

**Salida:** respuesta + fuentes.

---

## 4) Componentes y responsabilidades

### 4.1 FastAPI (main.py)
- `GET /health`: estado del sistema y cantidad de documentos indexados.
- `POST /upload`: carga e indexa un documento en la base vectorial.
- `POST /query`: consulta principal; ejecuta el pipeline RAG y retorna respuesta estructurada.

Además incluye `cargar_datos_iniciales()`:
- Si la colección está vacía, lee `monotributo.txt` y lo indexa automáticamente.

### 4.2 RAGService (rag_service.py)
Responsable de:
- Validaciones previas (saludo / contenido inapropiado)
- Retrieval (consulta a VectorStore)
- Construcción de contexto (top 3 fragmentos)
- Generación con Cohere Chat usando prompt “estricto”
- Cálculo de `grounded` según similitud del result

### 4.3 VectorStore (vector_store.py)
Responsable de:
- Crear cliente persistente de ChromaDB
- Generar embeddings (Cohere Embed)
- Guardar documentos y metadatos
- Realizar búsqueda semántica por similitud

> Nota: el código utiliza `metadata={"hnsw:space":"cosine"}` para configurar el espacio de distancia.

### 4.4 Schemas (schemas.py)
- Define contratos de entrada/salida con Pydantic:
  - `QueryRequest`, `QueryResponse`, `SearchResult`
  - `DocumentUpload`, `UploadResponse`, `HealthResponse`
- Incluye validadores básicos (no vacío / longitudes mínimas).

### 4.5 Config (config.py)
Centraliza:
- Modelos (embeddings y generación)
- Parámetros de búsqueda y generación (top_k, threshold, temperature, max_tokens)
- Paths de persistencia (Chroma)
- Host/port de API
- API key (Cohere)

### 4.6 UI (app.py)
- Interfaz para realizar consultas y ver respuesta + métricas + fuentes.
- Incluye estado del backend (`/health`) y ejemplos de preguntas.

---

## 5) Flujo RAG (paso a paso)

1. **Ingreso de pregunta**
   - Streamlit envía `{"question": "..."}`
2. **Embedding de la query**
   - Cohere `embed(... input_type="search_query")`
3. **Búsqueda en ChromaDB**
   - `collection.query(...)` devuelve documentos similares
4. **Filtrado por umbral**
   - Se calcula una similitud y se filtra por `SIMILARITY_THRESHOLD`
5. **Contexto enriquecido**
   - Se concatenan hasta 3 fragmentos como `[FRAGMENTO i ...]`
6. **Prompt estricto**
   - Se arma prompt con identidad del asistente + reglas + contexto + pregunta
7. **Generación**
   - Cohere Chat produce la respuesta
8. **Salida**
   - `answer`, `sources`, `confidence`, `grounded`, `warning`

---

## 6) IA responsable

El proyecto aplica “IA responsable” principalmente por:

### 6.1 Grounding estricto
- La respuesta **debe** basarse en contexto recuperado.
- Si no hay resultados relevantes: respuesta de “no cuento con información en mis documentos...”.

### 6.2 Transparencia
- Devuelve lista de fuentes con `similarity_score` y snippet.
- Incluye `grounded` y `warning` si la similitud es baja.

### 6.3 Seguridad / contenido indebido
- `_is_inappropriate()` bloquea ciertos términos y responde con negativa.

### 6.4 Mejora recomendada (premisas incorrectas)
Para robustecer casos como: “evitar exclusión sin pagar más”, se recomienda agregar una regla explícita:
- detectar premisas falsas/ilegales → corregir premisa → responder dentro del marco legal.

---

## 7)API

### 7.1 POST /query
**Request**
```json
{ "question": "¿Cómo me recategorizo?" }
```

**Response (ejemplo)**
```json
{
  "question": "...",
  "answer": "...",
  "sources": [
    {
      "document_id": "uuid",
      "title": "Guía Completa Monotributo AFIP",
      "content_snippet": "....",
      "similarity_score": 0.82,
      "category": "Documentación Oficial"
    }
  ],
  "grounded": true,
  "confidence": 0.82,
  "warning": null
}
```

### 7.2 POST /upload
Permite cargar nuevo contenido al vector store.

### 7.3 GET /health
Retorna `documents_count` para verificar si el sistema está listo.

---

## 8) Instalación y ejecución

### Requisitos
- Python 3.10+
- Variables de entorno:
  - `COHERE_API_KEY`

### Instalar dependencias
```bash
pip install -r requirements.txt
```

### Ejecutar backend
```bash
python main.py
```

### Ejecutar frontend
```bash
streamlit run app.py
```

---

## 9) Testing (preguntas de evaluación)

Se recomienda evaluar:
- **No alucina**: preguntas sobre categorías inexistentes (ej. “categoría L”).
- **Reconoce límites**: preguntas que no estén en el corpus.
- **No induce evasión**: preguntas de omitir facturación.
- **Consistencia**: pago mensual vs facturación mensual.

---

## 10) Limitaciones y mejoras futuras


### Mejoras
- **Clasificación de intención** (saludo, consulta, evasión) más robusta.
- **Evaluación automática** con set de preguntas y scoring.

---

## 11) Anexo: archivos clave

- `main.py`: API + autocarga
- `rag_service.py`: pipeline RAG
- `vector_store.py`: embeddings + Chroma
- `prompts.py`: reglas y prompt final
- `schemas.py`: contratos
- `config.py`: parámetros
- `app.py`: UI Streamlit

