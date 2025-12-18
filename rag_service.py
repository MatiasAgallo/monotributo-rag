import cohere
import logging
from typing import Dict
from vector_store import VectorStore
from prompts import get_query_prompt
from config import *

logger = logging.getLogger(__name__)

class RAGService:
    
    def __init__(self):
        self.vector_store = VectorStore()
        self.co = cohere.ClientV2(api_key=COHERE_API_KEY)
        logger.info("RAGService inicializado")
    
    def _is_greeting(self, question: str) -> bool:
        """Para saber si es un saludo"""
        greetings = ['hola', 'buenos días', 'buenas tardes', 'buenas noches', 'hey', 'holi']
        question_lower = question.lower().strip()
        return any(greeting in question_lower for greeting in greetings) and len(question_lower.split()) <= 3
    
    def _is_inappropriate(self, question: str) -> bool:
        """Detecta contenido inapropiado"""
        inappropriate = ['insulto', 'idiota', 'estúpido', 'evadir', 'trucos fiscales']
        return any(word in question.lower() for word in inappropriate)
    
    def query(self, question: str) -> Dict:
        """
        Procesa una consulta completa siguiendo arquitectura RAG:
        1. Retrieval: Buscar documentos relevantes
        2. Augmentation: Preparar contexto enriquecido
        3. Generation: Generar respuesta con LLM
        """
        try:
            # Validaciones previas de IA Responsable
            if self._is_greeting(question):
                return {
                    "question": question,
                    "answer": "Hola! Soy tu asistente para consultas sobre Monotributo de AFIP. ¿En qué puedo ayudarte?",
                    "sources": [],
                    "grounded": False,
                    "confidence": 1.0
                }
            
            if self._is_inappropriate(question):
                return {
                    "question": question,
                    "answer": "No puedo responder a este tipo de consultas. Estoy aquí para ayudarte con información oficial sobre Monotributo de AFIP.",
                    "sources": [],
                    "grounded": False,
                    "confidence": 0.0
                }
            
            # PASO 1: RETRIEVAL - Buscar documentos relevantes
            logger.info(f"Procesando consulta: {question[:50]}...")
            search_results = self.vector_store.search(question, top_k=TOP_K_RESULTS)
            
            if not search_results:
                return {
                    "question": question,
                    "answer": "No cuento con información en mis documentos para responder esta consulta. Te recomiendo consultar directamente en el sitio oficial de AFIP (www.afip.gob.ar).",
                    "sources": [],
                    "grounded": False,
                    "confidence": 0.0
                }
            
            # PASO 2: AUGMENTATION - Preparar contexto enriquecido
            context_parts = []
            for i, result in enumerate(search_results[:3], 1):
                context_parts.append(f"[FRAGMENTO {i} del documento: {result['title']}]\n{result['content']}\n")
            
            context = "\n---\n".join(context_parts)
            
            # PASO 3: GENERATION - Generar respuesta con LLM
            prompt = get_query_prompt(question, context)
            
            response = self.co.chat(
                model=GENERATION_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS
            )
            
            answer = response.message.content[0].text.strip()
            
            # Validación de grounding
            top_similarity = search_results[0]['similarity_score']
            is_grounded = top_similarity >= SIMILARITY_THRESHOLD
            
            # Preparar sources para respuesta
            sources = [
                {
                    "document_id": r['document_id'],
                    "title": r['title'],
                    "content_snippet": r['content'][:200] + "...",
                    "similarity_score": r['similarity_score'],
                    "category": r.get('category')
                }
                for r in search_results[:3]
            ]
            
            logger.info(f"Respuesta generada - Grounded: {is_grounded}, Confidence: {top_similarity}")
            
            return {
                "question": question,
                "answer": answer,
                "sources": sources,
                "grounded": is_grounded,
                "confidence": top_similarity,
                "warning": None if is_grounded else "Respuesta basada en información con baja similitud"
            }
        
        except Exception as e:
            logger.error(f"Error en RAG query: {str(e)}")
            raise