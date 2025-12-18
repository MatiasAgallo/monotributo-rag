import streamlit as st
import requests
from typing import Optional


st.set_page_config(
    page_title="Asistente Monotributo AFIP",
    page_icon="🤖",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

st.markdown("""
<style>
    .main-title {
        text-align: center;
        color: #1e3a8a;
        padding: 20px 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #2563eb;
        color: white;
        font-weight: bold;
        border-radius: 8px;
        padding: 10px;
    }
    .stButton>button:hover {
        background-color: #1d4ed8;
    }
    .answer-box {
        background-color: #f0f9ff;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #2563eb;
        color: #1e293b;    
    }
    .source-box {
        background-color: #fefce8;
        padding: 15px;
        border-radius: 8px;
        margin-top: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Título y descripción
st.markdown("<h1 class='main-title'>🤖 Asistente Virtual - Monotributo AFIP</h1>", unsafe_allow_html=True)
st.markdown("""
<div style='text-align: center; color: #64748b; margin-bottom: 30px;'>
Bienvenido al asistente virtual para consultas sobre el <b>Régimen de Monotributo</b> de AFIP Argentina.<br>
Hacé tu pregunta y obtené respuestas basadas en documentación oficial.
</div>
""", unsafe_allow_html=True)

# Barra Del Costado
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/000000/chatbot.png", width=80)
    st.header("ℹ️ Información del Sistema")
    
    st.markdown("""
    ### 🎯 Sistema RAG con IA Responsable
    
    **Características:**
    - ✅ Respuestas basadas en documentos oficiales
    - ✅ Transparencia en las fuentes
    - ✅ Sin información inventada
    - ✅ Siempre en español
    - ✅ Grounding verificado
    
    ---
    
    ### 🛠️ Tecnologías
    - **Backend**: FastAPI
    - **LLM**: Cohere Command R+
    - **Embeddings**: Cohere Multilingual
    - **Vector DB**: ChromaDB
    - **Frontend**: Streamlit
    
    ---
    """)
    
    # Verificar estado de la API
    st.subheader("📊 Estado del Sistema")
    try:
        health = requests.get(f"{API_URL}/health", timeout=5)
        if health.status_code == 200:
            data = health.json()
            st.success("✅ API Conectada")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Estado", data["status"])
            with col2:
                st.metric("Documentos", data["documents_count"])
        else:
            st.error("❌ API no disponible")
    except Exception as e:
        st.error("❌ No conectado")
        st.caption("Asegúrate de que la API esté corriendo:")
        st.code("python main.py", language="bash")
    
    st.markdown("---")
    st.caption("💡 **Tip**: Prueba las preguntas sugeridas abajo")

# Área principal
col_left, col_right = st.columns([2, 1])

with col_left:
    st.subheader("💬 Hacé tu consulta")
    
    # Input de la pregunta con estado
    if 'question_input' not in st.session_state:
        st.session_state.question_input = ""
    
    question = st.text_area(
        "Escribe tu pregunta:",
        value=st.session_state.question_input,
        placeholder="Escribe tu pregunta",
        help="Hacé preguntas sobre inscripción, categorías, facturación, recategorización, obra social, etc.",
        height=100,
        key="question_area"
    )
    
    # Botón de consulta
    consultar = st.button("🔍 Consultar", type="primary", use_container_width=True)

with col_right:
    st.subheader("💡 Sugerencias")
    
    ejemplos = [
        "¿Qué es el monotributo?",
        "¿Cuánto pago en categoría B?",
        "¿Cómo me inscribo?",
        "¿Cómo facturo?",
        "¿Cuándo recategorizar?",
        "¿Qué pasa si supero el límite?"
    ]
    
    for ejemplo in ejemplos:
        if st.button(ejemplo, key=f"btn_{ejemplo}", use_container_width=True):
            st.session_state.question_input = ejemplo
            st.rerun()

# Procesamos la consulta
if consultar and question:
    with st.spinner("🔄 Buscando respuesta en los documentos..."):
        try:
            response = requests.post(
                f"{API_URL}/query",
                json={"question": question},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Separador visual
                st.markdown("---")
                
                # Mostrar respuesta en un contenedor destacado
                st.markdown("### 📝 Respuesta")
                st.markdown(f"""
                <div class='answer-box'>
                    {data['answer'].replace(chr(10), '<br>')}
                </div>
                """, unsafe_allow_html=True)
                
                # Métricas de confianza en columnas
                st.markdown("### 📊 Métricas de Confianza")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    confidence_percent = data['confidence'] * 100
                    st.metric(
                        "Confianza", 
                        f"{confidence_percent:.1f}%",
                        delta=None
                    )
                
                with col2:
                    grounded_emoji = "✅" if data['grounded'] else "⚠️"
                    grounded_text = "Grounded" if data['grounded'] else "Baja confianza"
                    st.metric(
                        "Estado",
                        grounded_text,
                        delta=None
                    )
                
                with col3:
                    sources_count = len(data['sources'])
                    st.metric(
                        "Fuentes",
                        sources_count,
                        delta=None
                    )
                
                # Advertencia si hay
                if data.get("warning"):
                    st.warning(f"⚠️ {data['warning']}")
                
                if data["sources"]:
                    st.markdown("### 📚 Fuentes Consultadas")
                    with st.expander("🔎 Ver documentos utilizados", expanded=False):
                        for i, source in enumerate(data["sources"], 1):
                            st.markdown(f"""
                            <div class='source-box'>
                                <h4>📄 Fuente {i}: {source['title']}</h4>
                                <p><b>Similitud:</b> {source['similarity_score']:.2%}</p>
                                <p><b>Categoría:</b> {source.get('category', 'N/A')}</p>
                                <p><b>Fragmento:</b></p>
                                <blockquote>{source['content_snippet']}</blockquote>
                            </div>
                            """, unsafe_allow_html=True)
                
                # Feedback
                st.markdown("---")
                st.markdown("### 💬 ¿Te fue útil esta respuesta?")
                col_feedback1, col_feedback2 = st.columns(2)

                with col_feedback1:
                    if st.button("👍 Útil", key="btn_util_simple"):
                        st.toast("¡Gracias por tu feedback positivo! 🎉", icon="✅")

                with col_feedback2:
                    if st.button("👎 No útil", key="btn_no_util_simple"):
                        st.toast("Gracias, trabajaremos en mejorar 📝", icon="💙")
                
            else:
                st.error(f"❌ Error {response.status_code}: No se pudo procesar la consulta")
                st.code(response.text)
                
        except requests.exceptions.ConnectionError:
            st.error("❌ **No se pudo conectar con la API**")
            st.info("""
            **Solución:**
            1. Asegúrate de que la API esté corriendo en otra terminal:
```bash
            python main.py
```
            2. Verifica que la URL sea correcta: `http://127.0.0.1:8000`
            """)
        except requests.exceptions.Timeout:
            st.error("⏱️ **Tiempo de espera agotado**")
            st.info("La consulta está tardando mucho. Intenta con una pregunta más específica.")
        except Exception as e:
            st.error(f"❌ **Error inesperado:** {str(e)}")

elif consultar and not question:
    st.warning("⚠️ Por favor, escribe una pregunta antes de consultar.")

# Pie de Pagina
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #94a3b8; padding: 20px;'>
    <p><b>Sistema RAG - Monotributo AFIP</b></p>
    <p>Challenge Final Get Talent 2025 | Desarrollado con IA Responsable</p>
    <p style='font-size: 12px;'>
        FastAPI • Cohere • ChromaDB • Streamlit<br>
        ⚠️ Este sistema es educativo. Para consultas oficiales, visite 
        <a href='https://www.afip.gob.ar' target='_blank'>www.afip.gob.ar</a>
    </p>
</div>
""", unsafe_allow_html=True)