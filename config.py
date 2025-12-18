import os
from pathlib import Path

#Api Keys desde el .env
COHERE_API_KEY = os.getenv("COHERE_API_KEY")
if not COHERE_API_KEY:
    raise RuntimeError("Falta COHERE_API_KEY en el entorno (.env o variables del sistema).")


#Modelos de Cohere
EMBEDDING_MODEL = "embed-multilingual-v3.0"
GENERATION_MODEL = "command-a-03-2025"




#ChromaDb
CHROMA_PERSIST_DIR = "./chroma_db"
COLLECTION_NAME = "monotributo_afip"

#Busqueda
TOP_K_RESULTS = 5
SIMILARITY_THRESHOLD = 0.6

#Generacion de respuestas
TEMPERATURE = 0.1
MAX_TOKENS = 1000

#Sistema
LOG_LEVEL = "INFO"
API_HOST = "0.0.0.0"
API_PORT = 8000

#Archivo txt
DATA_FILE = "monotributo.txt"