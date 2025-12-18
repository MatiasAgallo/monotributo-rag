from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import uuid
import os

from schemas import *
from rag_service import RAGService
from vector_store import VectorStore
from config import *

#Configuracion

logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

#Inicalizacion de FastApi

app = FastAPI(
    title="Sistema RAG - Monotributo AFIP",
    description="Asistente virtual para consultas sobre Monotributo de AFIP Argentina",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

#Cors
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#Inicializar Servicios

vector_store = VectorStore()
rag_service = RAGService()
documents_store = {}

#Los Endpoints

@app.get("/", tags=["General"])
async def root():
    """Endpoint raíz con información del sistema"""
    return {
        "message": "Sistema RAG - Monotributo AFIP",
        "version": "1.0.0",
        "description": "Asistente virtual para consultas sobre Monotributo",
        "endpoints": {
            "health": "/health",
            "query": "/query",
            "upload": "/upload",
            "docs": "/docs"
        }
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Verifica el estado del sistema"""
    try:
        docs_count = vector_store.get_documents_count()
        return HealthResponse(
            status="healthy" if docs_count > 0 else "empty",
            documents_count=docs_count,
            collection_name=COLLECTION_NAME
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El servicio no está disponible"
        )


@app.post("/query", response_model=QueryResponse, tags=["Consultas"])
async def query_system(request: QueryRequest):
    """
    Realiza una consulta al sistema RAG.
    
    El sistema:
    1. Busca documentos relevantes
    2. Prepara contexto enriquecido
    3. Genera respuesta basada en documentos oficiales
    4. Valida grounding y transparencia
    """
    try:
        logger.info(f"Nueva consulta recibida: {request.question[:50]}...")
        
        result = rag_service.query(request.question)
        
        return QueryResponse(**result)
    
    except Exception as e:
        logger.error(f"Error en consulta: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al procesar la consulta. Por favor intente nuevamente."
        )


@app.post("/upload", response_model=UploadResponse, tags=["Administración"])
async def upload_document(doc: DocumentUpload):
    """
    Carga un documento al sistema.
    El documento se indexa automáticamente en la base vectorial.
    """
    try:
        doc_id = str(uuid.uuid4())
        
        # Guardar documento original
        documents_store[doc_id] = {
            "title": doc.title,
            "content": doc.content,
            "category": doc.category
        }
        
        # Agregar a vector store
        vector_store.add_document(
            doc_id=doc_id,
            title=doc.title,
            content=doc.content,
            category=doc.category
        )
        
        logger.info(f"Documento cargado exitosamente: {doc_id}")
        
        return UploadResponse(
            message="Documento cargado y procesado correctamente",
            document_id=doc_id,
            title=doc.title
        )
    
    except Exception as e:
        logger.error(f"Error al cargar documento: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al procesar el documento"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Manejador global de excepciones"""
    logger.error(f"Error no manejado: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Ha ocurrido un error interno. Por favor intente nuevamente."}
    )

#Cargar los datos desde el txt

def cargar_datos_iniciales():
    """
    Carga datos iniciales desde monotributo.txt si la base está vacía.
    """
    try:
        count = vector_store.get_documents_count()
        
        if count == 0:
            logger.info("=" * 60)
            logger.info("Base de datos vacía. Cargando desde archivo TXT...")
            logger.info("=" * 60)
            
            # Verificar existencia del archivo
            if not os.path.exists(DATA_FILE):
                raise FileNotFoundError(f"No se encontró el archivo {DATA_FILE}")
            
            # Leer archivo TXT
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Validar contenido
            if not content.strip():
                raise ValueError(f"El archivo {DATA_FILE} está vacío")
            
            # Crear documento
            doc_id = str(uuid.uuid4())
            
            documents_store[doc_id] = {
                "title": "Guía Completa Monotributo AFIP",
                "content": content,
                "category": "Documentación Oficial"
            }
            
            # Lo indexamos con Chromadb
            logger.info("Generando embeddings... (esto puede tardar unos segundos)")
            vector_store.add_document(
                doc_id=doc_id,
                title="Guía Completa Monotributo AFIP",
                content=content,
                category="Documentación Oficial"
            )
            
            total_chars = len(content)
            
            logger.info("=" * 60)
            logger.info(f"✅ Documento cargado exitosamente")
            logger.info(f"📄 Archivo: {DATA_FILE}")
            logger.info(f"🆔 ID: {doc_id}")
            logger.info(f"📊 Caracteres: {total_chars:,}")
            logger.info("=" * 60)
        else:
            logger.info(f"✅ Base de datos lista con {count} documentos")
    
    except FileNotFoundError as e:
        logger.error(f"❌ {str(e)}")
        logger.warning(f"⚠️  Coloca el archivo {DATA_FILE} en la carpeta del proyecto")
        logger.warning("⚠️  El sistema iniciará sin datos. Usa /upload para cargar documentos manualmente")
    except Exception as e:
        logger.error(f"Error al cargar datos iniciales: {str(e)}")
        logger.warning("⚠️  El sistema iniciará sin datos")

#Uvicorn

if __name__ == "__main__":
    import uvicorn
    
    logger.info("🚀 Iniciando Sistema RAG - Monotributo AFIP")
    
    # Cargar datos automáticamente desde TXT
    cargar_datos_iniciales()
    
    logger.info(f"🌐 Servidor disponible en: http://{API_HOST}:{API_PORT}")
    logger.info(f"📚 Documentación en: http://{API_HOST}:{API_PORT}/docs")
    
    uvicorn.run(app, host=API_HOST, port=API_PORT)