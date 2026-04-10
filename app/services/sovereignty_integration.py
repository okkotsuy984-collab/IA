"""
🔐 Integración de Soberanía - Cerebro v3.0

Unifica todos los servicios soberanos locales:
- Búsqueda local (SearXNG)
- Conocimiento enciclopédico (Wikipedia offline ZIM)
- Generación de imágenes (Stable Diffusion local)
- Memoria vectorial (ChromaDB + sentence-transformers)

Propósito: 100% soberanía sin dependencias externas.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from app.services.search_service import sovereign_search, enrich_context_with_search
from app.services.wiki_local import wiki_offline, search_wikipedia_offline
from app.services.image_gen import image_service as local_image_gen
from app.services.vector_db import vector_memory
from app.services.image_service import ImageService

logger = logging.getLogger(__name__)


class SovereigntyManager:
    """Gestor centralizado de soberanía de Cerebro v3.0."""
    
    def __init__(self):
        """Inicializa el manager de soberanía."""
        self.services = {
            'search': sovereign_search,
            'wiki': wiki_offline,
            'images': local_image_gen,
            'vectors': vector_memory
        }
        logger.info("🔐 SovereigntyManager inicializado")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Estado completo de todos los servicios soberanos.
        
        Returns:
            Dict con estado de cada servicio
        """
        status = {
            "timestamp": datetime.now().isoformat(),
            "sovereignty_level": self._compute_sovereignty(),
            "services": {
                "search": self._status_search(),
                "wiki": self._status_wiki(),
                "images": self._status_images(),
                "vectors": self._status_vectors()
            }
        }
        
        logger.info(f"📊 Soberanía: {status['sovereignty_level']}%")
        return status
    
    def _status_search(self) -> Dict[str, Any]:
        """Estado del servicio de búsqueda."""
        try:
            return sovereign_search.get_status()
        except Exception as e:
            logger.warning(f"Error obteniendo status de búsqueda: {e}")
            return {"error": str(e)}
    
    def _status_wiki(self) -> Dict[str, Any]:
        """Estado del servicio de Wikipedia offline."""
        try:
            return wiki_offline.get_status()
        except Exception as e:
            logger.warning(f"Error obteniendo status de wiki: {e}")
            return {"error": str(e)}
    
    def _status_images(self) -> Dict[str, Any]:
        """Estado del servicio de generación de imágenes."""
        try:
            return local_image_gen.get_status()
        except Exception as e:
            logger.warning(f"Error obteniendo status de imágenes: {e}")
            return {"error": str(e)}
    
    def _status_vectors(self) -> Dict[str, Any]:
        """Estado del servicio de memoria vectorial."""
        try:
            return vector_memory.get_stats()
        except Exception as e:
            logger.warning(f"Error obteniendo status de vectores: {e}")
            return {"error": str(e)}
    
    def _compute_sovereignty(self) -> int:
        """
        Calcula nivel de soberanía (0-100%).
        
        Basado en disponibilidad de servicios.
        """
        score = 0
        
        # Search: 25 puntos
        try:
            if sovereign_search._check_searxng():
                score += 25
                logger.debug("✅ SearXNG disponible")
            else:
                logger.debug("⚠️  SearXNG no disponible")
        except:
            pass
        
        # Wiki: 25 puntos
        try:
            wiki_status = wiki_offline.get_status()
            if wiki_status.get('zim_files_loaded', 0) > 0 or wiki_status.get('zimply_available', False):
                score += 25
                logger.debug("✅ Wikipedia offline disponible")
            else:
                logger.debug("⚠️  Wikipedia offline no disponible")
        except:
            pass
        
        # Images: 25 puntos
        try:
            if local_image_gen.generators[local_image_gen.current_model].is_loaded:
                score += 25
                logger.debug("✅ Generación de imágenes disponible")
            else:
                logger.debug("⚠️  Generación de imágenes no cargada")
        except:
            pass
        
        # Vectors: 25 puntos
        try:
            if vector_memory.collection is not None:
                score += 25
                logger.debug("✅ Memory vectorial disponible")
            else:
                logger.debug("⚠️  Memory vectorial no inizializada")
        except:
            pass
        
        return score
    
    def search_sovereign(self, query: str, include_wiki: bool = True) -> Dict[str, Any]:
        """
        Búsqueda soberana integrada.
        
        Args:
            query: Término a buscar
            include_wiki: Incluir resultados de Wikipedia
            
        Returns:
            Resultados combinados de búsqueda
        """
        results = {
            "query": query,
            "sources": {}
        }
        
        # Búsqueda web local (SearXNG)
        try:
            web_results = sovereign_search.search(query, max_results=3)
            results["sources"]["searxng"] = {
                "count": len(web_results),
                "results": web_results
            }
            logger.debug(f"🔍 SearXNG: {len(web_results)} resultados")
        except Exception as e:
            logger.warning(f"Error en SearXNG: {e}")
            results["sources"]["searxng"] = {"error": str(e)}
        
        # Wikipedia offline
        if include_wiki:
            try:
                wiki_results = search_wikipedia_offline(query, max_results=3)
                if wiki_results:
                    results["sources"]["wikipedia"] = {
                        "count": len(wiki_results),
                        "results": wiki_results
                    }
                    logger.debug(f"📖 Wikipedia: {len(wiki_results)} resultados")
                else:
                    results["sources"]["wikipedia"] = {"count": 0, "results": []}
            except Exception as e:
                logger.warning(f"Error en Wikipedia: {e}")
                results["sources"]["wikipedia"] = {"error": str(e)}
        
        return results
    
    def enrich_context_sovereign(self, query: str, conversation: Optional[List[Any]] = None) -> str:
        """
        Enriquece contexto con todas las fuentes soberanas.
        
        Args:
            query: Término a buscar
            conversation: Historial de conversación
            
        Returns:
            String enriquecido para LLM
        """
        enriched = ""
        
        # Contexto histórico
        if conversation:
            enriched += "=== CONTEXTO HISTÓRICO ===\n"
            for msg in conversation[:5]:  # Últimos 5 mensajes
                role = getattr(msg, 'role', 'unknown')
                content = getattr(msg, 'content', str(msg))
                enriched += f"{role}: {str(content)[:150]}\n"
            enriched += "\n"
        
        # Búsqueda soberana combinada
        enriched += "=== INFORMACIÓN SOBERANA ===\n"
        
        # SearXNG
        try:
            web_results = sovereign_search.search(query, max_results=2)
            if web_results:
                enriched += "\n📡 Búsqueda Web Local (SearXNG):\n"
                for result in web_results:
                    enriched += f"  • {result['title']}\n"
                    enriched += f"    {result['snippet'][:200]}\n"
        except Exception as e:
            logger.warning(f"Error SearXNG: {e}")
        
        # Wikipedia
        try:
            wiki_results = search_wikipedia_offline(query, max_results=2)
            if wiki_results:
                enriched += "\n📚 Conocimiento Enciclopédico (Wikipedia Offline):\n"
                for result in wiki_results[:2]:
                    enriched += f"  • {result['title']}\n"
                    enriched += f"    {result.get('content', result.get('snippet', ''))[:200]}\n"
        except Exception as e:
            logger.warning(f"Error Wikipedia: {e}")
        
        # Memoria vectorial
        try:
            vector_results = vector_memory.search(query, n_results=2)
            if vector_results:
                enriched += "\n🧠 Memoria Vectorial:\n"
                for result in vector_results:
                    enriched += f"  • {result['document'][:150]}...\n"
        except Exception as e:
            logger.warning(f"Error vector: {e}")
        
        enriched += "\n"
        return enriched
    
    def generate_image_sovereign(self, prompt: str, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Genera imagen con método local (sin dependencias externas).
        
        Args:
            prompt: Descripción de la imagen
            **kwargs: Parámetros adicionales
            
        Returns:
            Dict con imagen y metadata, o None
        """
        logger.info(f"🖼️  Generando imagen LOCAL: {prompt[:50]}...")
        
        try:
            return local_image_gen.generate(prompt, **kwargs)
        except Exception as e:
            logger.error(f"Error generando imagen local: {e}")
            return None
    
    def add_to_permanent_memory(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Agrega contenido a memoria vectorial permanente.
        
        Args:
            content: Contenido a recordar
            metadata: Metadata adicional
            
        Returns:
            True si agregado exitosamente
        """
        try:
            return vector_memory.add_document(content, metadata=metadata)
        except Exception as e:
            logger.error(f"Error agregando a memoria: {e}")
            return False
    
    def get_sovereign_capabilities(self) -> Dict[str, Any]:
        """Obtiene lista de capacidades soberanas disponibles."""
        wiki_status = wiki_offline.get_status()
        return {
            "local_search": True,
            "offline_wikipedia": wiki_status.get('zim_files_loaded', 0) > 0,
            "local_image_generation": (
                local_image_gen.generators[local_image_gen.current_model].is_loaded
                if local_image_gen.current_model in local_image_gen.generators
                else False
            ),
            "persistent_memory": vector_memory.collection is not None,
            "privacy_enabled": True,
            "external_dependencies": {
                "huggingface_api": "optional_fallback",
                "internet": "optional_fallback"
            }
        }


# Instancia global
sovereignty = SovereigntyManager()


# Funciones de conveniencia
def get_sovereignty_status() -> Dict[str, Any]:
    """Obtiene estado completo de soberanía."""
    return sovereignty.get_status()


def sovereign_search_query(query: str) -> Dict[str, Any]:
    """Realiza búsqueda soberana integrada."""
    return sovereignty.search_sovereign(query)


def enrich_with_sovereignty(query: str, conversation: Optional[List[Any]] = None) -> str:
    """Enriquece contexto con todas las fuentes soberanas."""
    return sovereignty.enrich_context_sovereign(query, conversation)


def generate_sovereign_image(prompt: str, **kwargs) -> Optional[Dict[str, Any]]:
    """Genera imagen sin dependencias externas."""
    return sovereignty.generate_image_sovereign(prompt, **kwargs)
