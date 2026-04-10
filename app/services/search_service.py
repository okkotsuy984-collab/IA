"""
Servicio de Búsqueda Mejorado - Cerebro v3.0

Búsqueda 100% local con SearXNG + web scraping profundo.
Sin APIs externas. Fiable, privado y soberano.

Requiere: requests, trafilatura (opcional)
"""
import logging
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from urllib.parse import urljoin
import requests

try:
    import trafilatura
    HAS_TRAFILATURA = True
except ImportError:
    HAS_TRAFILATURA = False
    logging.warning("trafilatura no instalado. Instala: pip install trafilatura")

logger = logging.getLogger(__name__)


class SovereignSearch:
    """Búsqueda 100% soberana usando SearXNG + Trafilatura"""
    
    def __init__(self, searxng_url: str = "http://localhost:8080"):
        """
        Inicializa con instancia local de SearXNG.
        
        Args:
            searxng_url: URL de SearXNG local (default: puerto 8080)
        """
        self.searxng_url = searxng_url
        self.timeout = 10
        self.cache = {}
        logger.info(f"SovereignSearch inicializado: {searxng_url}")
    
    def _check_searxng(self) -> bool:
        """Verifica si SearXNG está disponible"""
        try:
            response = requests.get(f"{self.searxng_url}/status", timeout=3)
            return response.status_code == 200
        except Exception as e:
            logger.debug(f"SearXNG no disponible: {e}")
            return False
    
    def search(self, query: str, max_results: int = 5, language: str = "es") -> List[Dict[str, str]]:
        """
        Busca en SearXNG local (privado y soberano).
        
        Args:
            query: Término a buscar
            max_results: Resultados máximos
            language: Idioma (es, en, fr, etc.)
            
        Returns:
            Lista de results con title, snippet, url, content (texto completo)
        """
        # Verificar caché
        cache_key = f"{query}:{language}"
        if cache_key in self.cache:
            logger.debug(f"Resultado en caché: {query}")
            return self.cache[cache_key]
        
        if not self._check_searxng():
            logger.error(f"SearXNG no disponible en {self.searxng_url}")
            return []  # Retornar lista vacía en lugar de excepción
        
        try:
            # Llamar SearXNG API
            params = {
                "q": query,
                "format": "json",
                "language": language,
                "pageno": 1
            }
            
            response = requests.get(
                f"{self.searxng_url}/search",
                params=params,
                timeout=self.timeout,
                headers={"User-Agent": "Cerebro/3.0"}
            )
            response.raise_for_status()
            data = response.json()
            
            results = []
            for result in data.get("results", [])[:max_results]:
                # Web scraping profundo con trafilatura
                content = ""
                if HAS_TRAFILATURA:
                    try:
                        content = trafilatura.fetch_and_extract(result["url"], include_comments=False)
                        content = content[:1000] if content else ""  # Limita a 1000 chars
                    except Exception as e:
                        logger.debug(f"Error scraping {result['url']}: {e}")
                
                results.append({
                    "title": result.get("title", ""),
                    "snippet": result.get("content", ""),
                    "url": result.get("url", ""),
                    "content": content  # Texto completo extraído
                })
            
            # Cachear resultados
            self.cache[cache_key] = results
            
            logger.info(f"✅ Búsqueda '{query}' (SearXNG): {len(results)} resultados")
            return results
            
        except requests.RequestException as e:
            logger.error(f"Error buscando en SearXNG: {e}")
            return []  # Graceful degradation
    
    def deep_scrape(self, url: str) -> Dict[str, Any]:
        """
        Extrae contenido profundo de una URL usando trafilatura.
        
        Args:
            url: URL a scrapear
            
        Returns:
            Dict con content y metadata
        """
        if not HAS_TRAFILATURA:
            logger.warning("trafilatura no disponible. Instala: pip install trafilatura")
            return {"error": "trafilatura no instalado", "url": url}
        
        try:
            downloaded = trafilatura.fetch_and_extract(
                url,
                include_comments=False,
                include_tables=True,
                target_language="es"
            )
            
            if not downloaded:
                logger.warning(f"No se pudo extraer contenido de {url}")
                return {"error": "No se pudo extraer contenido", "url": url}
            
            return {
                "url": url,
                "content": downloaded,
                "extracted": True,
                "length": len(downloaded)
            }
        except Exception as e:
            logger.error(f"Error scraping profundo: {e}")
            return {"error": str(e), "url": url}
    
    def get_status(self) -> Dict[str, Any]:
        """Estado del servicio de búsqueda."""
        return {
            "searxng_url": self.searxng_url,
            "available": self._check_searxng(),
            "trafilatura": HAS_TRAFILATURA,
            "cache_size": len(self.cache),
            "timeout": self.timeout
        }


# Instancia global
sovereign_search = SovereignSearch()


def enrich_context_with_search(query: str, local_context: List[Any] = None) -> str:
    """
    Enriquece contexto con búsqueda soberana via SearXNG.
    
    Args:
        query: Término a buscar
        local_context: Historial de conversación (opcional)
        
    Returns:
        String enriquecido para LLM
    """
    enriched = ""
    
    # Contexto del historial (si existe)
    if local_context:
        enriched += "=== CONTEXTO LOCAL ===\n"
        for msg in local_context:
            role = getattr(msg, 'role', 'unknown')
            content = getattr(msg, 'content', str(msg))
            enriched += f"{role}: {str(content)[:150]}\n"
        enriched += "\n"
    
    # Búsqueda soberana
    results = sovereign_search.search(query, max_results=3)
    
    if results:
        enriched += "=== BÚSQUEDA SOBERANA (SearXNG Local) ===\n"
        for i, result in enumerate(results, 1):
            enriched += f"\n{i}. {result['title']}\n"
            enriched += f"   Fragmento: {result['snippet'][:250]}\n"
            if result['content']:
                enriched += f"   Contenido: {result['content'][:300]}...\n"
            enriched += f"   Fuente: {result['url']}\n"
        logger.info(f"✅ Contexto enriquecido con {len(results)} resultados SearXNG")
    else:
        enriched += "[Búsqueda SearXNG sin resultados o no disponible]\n"
        logger.debug("SearXNG no disponible o sin resultados")
    
    return enriched
