"""
Módulo de Conocimiento Enciclopédico Offline - Cerebro v3.0

Implementa consulta de archivos ZIM (Wikipedia dumps) para acceso
enciclopédico completo sin conexión a internet.

Requiere: zimply (pip install zimply)
"""

import logging
import os
from typing import List, Dict, Any, Optional
from pathlib import Path

try:
    import zimply
    HAS_ZIMPLY = True
except ImportError:
    HAS_ZIMPLY = False
    logging.warning("zimply no instalado. Instala: pip install zimply")

logger = logging.getLogger(__name__)


class ZimReader:
    """Lector de archivos ZIM para acceso offline a Wikipedia."""

    def __init__(self, zim_path: str):
        """
        Inicializa el lector ZIM.

        Args:
            zim_path: Ruta al archivo .zim
        """
        self.zim_path = Path(zim_path)
        self.zim_file = None
        self.article_count = 0

        if not self.zim_path.exists():
            raise FileNotFoundError(f"Archivo ZIM no encontrado: {zim_path}")

        if HAS_ZIMPLY:
            try:
                self.zim_file = zimply.ZimFile(str(self.zim_path))
                self.article_count = len(self.zim_file)
                logger.info(f"ZIM cargado: {self.article_count} artículos")
            except Exception as e:
                logger.error(f"Error cargando ZIM: {e}")
                raise
        else:
            logger.warning("zimply no disponible - funcionalidad limitada")

    def search_articles(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Busca artículos que contengan la query.

        Args:
            query: Término de búsqueda
            max_results: Número máximo de resultados

        Returns:
            Lista de artículos encontrados
        """
        if not self.zim_file:
            return []

        results = []
        query_lower = query.lower()

        try:
            # Buscar en títulos primero
            for entry in self.zim_file:
                if len(results) >= max_results:
                    break

                try:
                    title = entry.title.decode('utf-8', errors='ignore') if isinstance(entry.title, bytes) else str(entry.title)
                    if query_lower in title.lower():
                        content = self._get_article_content(entry)
                        if content:
                            results.append({
                                'title': title,
                                'content': content[:1000],  # Limitar contenido
                                'url': entry.url if hasattr(entry, 'url') else title,
                                'namespace': entry.namespace if hasattr(entry, 'namespace') else 'A'
                            })
                except Exception as e:
                    continue

        except Exception as e:
            logger.error(f"Error en búsqueda: {e}")

        return results

    def _get_article_content(self, entry) -> str:
        """Extrae contenido de un artículo."""
        try:
            if hasattr(entry, 'read') and callable(entry.read):
                content_bytes = entry.read()
                if isinstance(content_bytes, bytes):
                    return content_bytes.decode('utf-8', errors='ignore')
            return ""
        except Exception as e:
            logger.error(f"Error leyendo artículo: {e}")
            return ""

    def get_article(self, title: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene artículo por título exacto.

        Args:
            title: Título del artículo

        Returns:
            Artículo o None si no encontrado
        """
        if not self.zim_file:
            return None

        try:
            for entry in self.zim_file:
                entry_title = entry.title.decode('utf-8', errors='ignore') if isinstance(entry.title, bytes) else str(entry.title)
                if entry_title == title:
                    content = self._get_article_content(entry)
                    return {
                        'title': entry_title,
                        'content': content,
                        'url': entry.url if hasattr(entry, 'url') else title
                    }
        except Exception as e:
            logger.error(f"Error obteniendo artículo {title}: {e}")

        return None


class EncyclopediaService:
    """Servicio de enciclopedia que maneja múltiples archivos ZIM."""

    def __init__(self, zim_dir: str = "./data/zim_files"):
        """
        Inicializa el servicio de enciclopedia.

        Args:
            zim_dir: Directorio con archivos .zim
        """
        self.zim_dir = Path(zim_dir)
        self.zim_dir.mkdir(parents=True, exist_ok=True)
        self.readers: Dict[str, ZimReader] = {}

        self._load_zim_files()

    def _load_zim_files(self):
        """Carga todos los archivos ZIM del directorio."""
        if not HAS_ZIMPLY:
            logger.warning("zimply no disponible - servicio limitado")
            return

        zim_files = list(self.zim_dir.glob("*.zim"))
        logger.info(f"Encontrados {len(zim_files)} archivos ZIM")

        for zim_path in zim_files:
            try:
                name = zim_path.stem
                reader = ZimReader(str(zim_path))
                self.readers[name] = reader
                logger.info(f"Cargado ZIM: {name}")
            except Exception as e:
                logger.error(f"Error cargando {zim_path}: {e}")

    def search(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Busca en todos los archivos ZIM cargados.

        Args:
            query: Término de búsqueda
            max_results: Número máximo de resultados por ZIM

        Returns:
            Lista de resultados de todos los ZIM
        """
        all_results = []

        for name, reader in self.readers.items():
            try:
                results = reader.search_articles(query, max_results)
                for result in results:
                    result['source'] = name
                    all_results.append(result)
            except Exception as e:
                logger.error(f"Error buscando en {name}: {e}")

        # Ordenar por relevancia (títulos que contienen la query primero)
        query_lower = query.lower()
        all_results.sort(key=lambda x: (
            query_lower not in x['title'].lower(),  # Títulos exactos primero
            len(x['content'])  # Luego por longitud de contenido
        ), reverse=True)

        # Limitar resultados totales
        return all_results[:max_results * 2]  # Máximo doble por ZIM

    def get_article(self, title: str) -> Optional[Dict[str, Any]]:
        """
        Busca artículo por título en todos los ZIM.

        Args:
            title: Título exacto

        Returns:
            Artículo encontrado o None
        """
        for name, reader in self.readers.items():
            try:
                article = reader.get_article(title)
                if article:
                    article['source'] = name
                    return article
            except Exception as e:
                logger.error(f"Error obteniendo artículo de {name}: {e}")

        return None

    def get_status(self) -> Dict[str, Any]:
        """Estado del servicio de enciclopedia."""
        return {
            'zim_files_loaded': len(self.readers),
            'zim_names': list(self.readers.keys()),
            'total_articles': sum(reader.article_count for reader in self.readers.values()),
            'zim_directory': str(self.zim_dir),
            'zimply_available': HAS_ZIMPLY
        }


# Instancia global
encyclopedia = EncyclopediaService()

# Alias para compatibilidad con otros servicios
wiki_offline = encyclopedia


def enrich_context_with_wiki(query: str, local_context: List[Any]) -> str:
    """
    Enriquece contexto con conocimiento enciclopédico offline.

    Args:
        query: Término a buscar
        local_context: Contexto local

    Returns:
        Contexto enriquecido con Wikipedia offline
    """
    enriched = "=== CONTEXTO LOCAL ===\n"

    # Contexto del historial
    for msg in local_context:
        enriched += f"{msg.role}: {msg.content[:150]}\n"

    # Búsqueda enciclopédica
    try:
        results = encyclopedia.search(query, max_results=2)
        enriched += "\n=== CONOCIMIENTO ENCICLOPÉDICO (Wikipedia Offline) ===\n"
        for i, result in enumerate(results, 1):
            enriched += f"\n{i}. {result['title']} (Fuente: {result['source']})\n"
            enriched += f"   {result['content'][:400]}...\n"
        logger.info("Contexto enriquecido con Wikipedia offline")
    except Exception as e:
        enriched += f"\n[Wikipedia offline no disponible: {e}]\n"
        logger.warning(f"Búsqueda enciclopédica fallida: {e}")

    return enriched


def search_wikipedia_offline(query: str, max_results: int = 3) -> Optional[List[Dict[str, Any]]]:
    """
    Función de conveniencia para búsqueda en Wikipedia offline.

    Args:
        query: Término a buscar
        max_results: Número máximo de resultados

    Returns:
        Lista de resultados o None si error
    """
    try:
        return encyclopedia.search(query, max_results=max_results)
    except Exception as e:
        logger.error(f"Error en búsqueda Wikipedia offline: {e}")
        return None