import chromadb
from chromadb.config import Settings
import cohere
import logging
from typing import List, Dict
from config import *
from chunker import dividir_en_fragmentos

LOTE_EMBEDDINGS = 96  # Cohere acepta hasta 96 textos por llamada a embed

logger = logging.getLogger(__name__)

class VectorStore:
    """Gestiona la base de datos vectorial ChromaDB"""
    
    def __init__(self):
        self.co = cohere.ClientV2(api_key=COHERE_API_KEY)
        self.client = chromadb.PersistentClient(
            path=CHROMA_PERSIST_DIR,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )
        logger.info(f"VectorStore inicializado. Documentos: {self.collection.count()}")
    
    def add_document(self, doc_id: str, title: str, content: str, category: str = None) -> int:
        """Divide el documento en fragmentos y guarda cada uno con su embedding"""
        try:
            fragmentos = dividir_en_fragmentos(content, CHUNK_SIZE, CHUNK_OVERLAP)
            logger.info(f"Documento dividido en {len(fragmentos)} fragmentos")

            # Procesamos de a lotes porque Cohere tiene un límite por llamada
            for inicio in range(0, len(fragmentos), LOTE_EMBEDDINGS):
                lote = fragmentos[inicio:inicio + LOTE_EMBEDDINGS]

                response = self.co.embed(
                    texts=lote,
                    model=EMBEDDING_MODEL,
                    input_type="search_document",
                    embedding_types=["float"]
                )

                # Cada fragmento necesita un id único: id del documento + número de fragmento
                ids = [f"{doc_id}_{inicio + i}" for i in range(len(lote))]

                metadatas = []
                for i in range(len(lote)):
                    metadata = {"title": title, "document_id": doc_id, "chunk_index": inicio + i}
                    if category:
                        metadata["category"] = category
                    metadatas.append(metadata)

                self.collection.add(
                    embeddings=response.embeddings.float,
                    documents=lote,
                    metadatas=metadatas,
                    ids=ids
                )

            logger.info(f"Documento agregado: {doc_id}")
            return len(fragmentos)

        except Exception as e:
            logger.error(f"Error al agregar documento: {str(e)}")
            raise
    
    def search(self, query: str, top_k: int = TOP_K_RESULTS) -> List[Dict]:
        """Busca documentos similares a la consulta"""
        try:
            response = self.co.embed(
                texts=[query],
                model=EMBEDDING_MODEL,
                input_type="search_query",
                embedding_types=["float"]
            )
            #Acceder al embedding
            query_embedding = response.embeddings.float[0]
            
            # Buscar en ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            if not results['ids'][0]:
                return []
            
            # Formatear resultados
            search_results = []
            for i in range(len(results['ids'][0])):
                distance = results['distances'][0][i]
                similarity = 1 / (1 + distance)
                
                if similarity >= SIMILARITY_THRESHOLD:
                    search_results.append({
                        "document_id": results['metadatas'][0][i].get('document_id', results['ids'][0][i]),
                        "title": results['metadatas'][0][i].get('title', 'Sin título'),
                        "content": results['documents'][0][i],
                        "similarity_score": round(similarity, 4),
                        "category": results['metadatas'][0][i].get('category')
                    })
            
            logger.info(f"Búsqueda: {len(search_results)} resultados relevantes")
            return search_results
        
        except Exception as e:
            logger.error(f"Error en búsqueda: {str(e)}")
            raise
    
    def get_documents_count(self) -> int:
        """Retorna el número de documentos en la colección"""
        return self.collection.count()