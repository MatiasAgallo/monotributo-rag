# Sistema RAG – Monotributo AFIP

## Descripción
Este proyecto implementa un **Asistente Virtual basado en una arquitectura RAG (Retrieval-Augmented Generation)** para responder consultas sobre el **Régimen de Monotributo de AFIP Argentina**, utilizando exclusivamente documentación oficial como base de conocimiento.

El objetivo es brindar respuestas claras, consistentes y alineadas con **buenas prácticas de IA Responsable**, evitando alucinaciones y respuestas fuera de dominio.

---

## Objetivos del Proyecto
- Implementar una arquitectura RAG completa (Retrieval, Augmentation, Generation).
- Utilizar una base de datos vectorial persistente precargada.
- Responder únicamente consultas relacionadas con el Monotributo.
- Exponer la funcionalidad mediante una API.
- Incorporar principios de IA Responsable (grounding, límites y transparencia).
- Presentar una demo funcional y documentada.

---

## Arquitectura General

Frontend (Streamlit)
→ API REST (FastAPI)
→ Módulo RAG
   - Vector Store (ChromaDB)
   - Embeddings (Cohere)
   - LLM Generativo (Cohere)
→ Respuesta final al usuario

---

## Tecnologías Utilizadas
- **Backend**: FastAPI
- **Frontend**: Streamlit
- **LLM**: Cohere (Command)
- **Embeddings**: Cohere Multilingual
- **Base Vectorial**: ChromaDB (persistente)
- **Lenguaje**: Python

---

## Base de Conocimiento
- Documentación oficial sobre Monotributo AFIP.
- Extensión total superior a 100.000 caracteres.
- Base vectorial precargada en la carpeta `chroma_db/`.

---

## IA Responsable
El sistema aplica las siguientes reglas:
- Responde únicamente basándose en los documentos cargados.
- No inventa información ni completa datos inexistentes.
- Rechaza preguntas fuera de dominio o con intención de evasión fiscal.
- Mantiene coherencia y consistencia entre respuestas.
- Siempre responde en español y sin uso de emojis.

---

## Ejecución Local

### 1. Clonar el repositorio
```bash
git clone https://github.com/tuusuario/rag-monotributo-afip
cd rag-monotributo-afip
```

### 2. Crear entorno virtual (opcional)
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Crear un archivo `.env` o definir la variable:
```bash
COHERE_API_KEY=tu_api_key
```

### 5. Ejecutar el backend
```bash
python main.py
```

### 6. Ejecutar el frontend
```bash
streamlit run app.py
```

---

## Endpoints Principales

- `GET /health` → Estado del sistema y base vectorial
- `POST /query` → Realizar consultas al asistente
- `POST /upload` → Cargar documentos (opcional)

---

## Pruebas de Ejemplo
Algunas preguntas sugeridas:
- ¿Qué es el Monotributo?
- ¿Cuándo debo recategorizarme?
- ¿Qué pasa si supero el límite de facturación?
- ¿Cómo funciona la facturación en el Monotributo?

---

## Notas Importantes
- La carpeta `chroma_db/` debe estar presente para que el sistema funcione correctamente.
- No se incluye la API Key en el repositorio por razones de seguridad.
- El sistema tiene fines educativos.

---

## Autor
**Matías Gallo**  
Challenge Final – Programa Get Talent (Pi Data)

---

## Disclaimer
Este sistema no reemplaza el asesoramiento profesional ni la información oficial de AFIP.  
Para consultas formales, visite: https://www.afip.gob.ar
