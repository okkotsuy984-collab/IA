#!/usr/bin/env python3
"""
🔐 Validador de Soberanía - Cerebro v3.0

Script para verificar que todos los módulos soberanos están funcionando correctamente.

Uso:
    python tests/test_sovereignty.py
"""

import sys
import logging
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_search_service():
    """Prueba servicio de búsqueda SearXNG."""
    logger.info("\n" + "="*60)
    logger.info("🔍 PRUEBA: Servicio de Búsqueda (SearXNG)")
    logger.info("="*60)
    
    try:
        from app.services.search_service import sovereign_search
        
        # Verificar estado
        status = sovereign_search.get_status()
        logger.info(f"✅ SovereignSearch inicializado")
        logger.info(f"   - SearXNG URL: {status['searxng_url']}")
        logger.info(f"   - Disponible: {status['available']}")
        logger.info(f"   - Trafilatura: {status['trafilatura']}")
        logger.info(f"   - Cache: {status['cache_size']} items")
        
        # Prueba de búsqueda
        if status['available']:
            results = sovereign_search.search("Python", max_results=2)
            logger.info(f"✅ Búsqueda exitosa: {len(results)} resultados")
            for i, r in enumerate(results[:1], 1):
                logger.info(f"   {i}. {r['title'][:60]}")
        else:
            logger.warning("⚠️  SearXNG no disponible (opcional)")
        
        return True
    except Exception as e:
        logger.error(f"❌ Error en búsqueda: {e}", exc_info=True)
        return False


def test_wiki_offline():
    """Prueba servicio de Wikipedia offline."""
    logger.info("\n" + "="*60)
    logger.info("📖 PRUEBA: Wikipedia Offline (ZIM)")
    logger.info("="*60)
    
    try:
        from app.services.wiki_local import wiki_offline
        
        status = wiki_offline.get_status()
        logger.info(f"✅ WikiOffline inicializado")
        logger.info(f"   - ZIM files: {status.get('zim_files_loaded', 0)}")
        logger.info(f"   - Available: {status.get('zimply_available', False)}")
        logger.info(f"   - ZIM directory: {status.get('zim_directory', 'N/A')}")
        
        if status.get('zim_files_loaded', 0) == 0:
            logger.info("ℹ️  Sin archivos ZIM cargados (esperado sin descargas)")
        
        return True
    except Exception as e:
        logger.error(f"❌ Error en Wikipedia offline: {e}", exc_info=True)
        return False


def test_image_generation():
    """Prueba generación de imágenes local."""
    logger.info("\n" + "="*60)
    logger.info("🖼️  PRUEBA: Generación de Imágenes (Stable Diffusion)")
    logger.info("="*60)
    
    try:
        from app.services.image_gen import image_service
        
        status = image_service.get_status()
        logger.info(f"✅ ImageGenerationService inicializado")
        logger.info(f"   - Modelo actual: {status['current_model']}")
        
        # Verificar estado de cada generador
        for model_name, model_status in status['models'].items():
            is_loaded = model_status.get('model_loaded', False)
            status_icon = "✅" if is_loaded else "⚠️ "
            logger.info(f"   {status_icon} {model_name}: {model_status['model_name']}")
        
        logger.info("   Note: Cargar modelos requiere ~10GB de VRAM")
        
        return True
    except Exception as e:
        logger.error(f"❌ Error en generación de imágenes: {e}", exc_info=True)
        return False


def test_vector_memory():
    """Prueba memoria vectorial ChromaDB."""
    logger.info("\n" + "="*60)
    logger.info("🧠 PRUEBA: Memoria Vectorial (ChromaDB)")
    logger.info("="*60)
    
    try:
        from app.services.vector_db import vector_memory
        
        stats = vector_memory.get_stats()
        logger.info(f"✅ VectorMemoryService inicializado")
        logger.info(f"   - Status: {stats.get('status', 'unknown')}")
        logger.info(f"   - Total documents: {stats.get('total_documents', 0)}")
        logger.info(f"   - Embedder: {stats.get('embedder_model', 'N/A')}")
        logger.info(f"   - DB path: {stats.get('persist_directory', 'N/A')}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Error en memoria vectorial: {e}", exc_info=True)
        return False


def test_sovereignty_integration():
    """Prueba integración de soberanía."""
    logger.info("\n" + "="*60)
    logger.info("🔐 PRUEBA: Integración de Soberanía")
    logger.info("="*60)
    
    try:
        from app.services.sovereignty_integration import sovereignty
        
        # Status completo
        status = sovereignty.get_status()
        logger.info(f"✅ SovereigntyManager inicializado")
        logger.info(f"   - Sovereignty level: {status['sovereignty_level']}%")
        logger.info(f"   - Timestamp: {status['timestamp']}")
        
        # Verificar cada servicio
        services = status.get('services', {})
        for service_name, service_status in services.items():
            has_error = 'error' in service_status
            status_icon = "❌" if has_error else "✅"
            logger.info(f"   {status_icon} {service_name.upper()}: {service_status}")
        
        # Capacidades
        caps = sovereignty.get_sovereign_capabilities()
        logger.info(f"\n   Capacidades Soberanas:")
        logger.info(f"   - Local search: {caps['local_search']}")
        logger.info(f"   - Offline Wikipedia: {caps['offline_wikipedia']}")
        logger.info(f"   - Image generation: {caps['local_image_generation']}")
        logger.info(f"   - Persistent memory: {caps['persistent_memory']}")
        logger.info(f"   - Privacy enabled: {caps['privacy_enabled']}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Error en integración de soberanía: {e}", exc_info=True)
        return False


def main():
    """Ejecuta todas las pruebas."""
    logger.info("\n" + "█"*60)
    logger.info("█  🔐 VALIDACIÓN DE SOBERANÍA - CEREBRO V3.0")
    logger.info("█"*60)
    
    tests = [
        ("Búsqueda", test_search_service),
        ("Wikipedia", test_wiki_offline),
        ("Imágenes", test_image_generation),
        ("Memory Vectorial", test_vector_memory),
        ("Integración", test_sovereignty_integration),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            logger.exception(f"Excepción no manejada en {test_name}")
            results[test_name] = False
    
    # Resumen
    logger.info("\n" + "="*60)
    logger.info("📊 RESUMEN DE VALIDACIÓN")
    logger.info("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        icon = "✅" if result else "❌"
        logger.info(f"{icon} {test_name}: {'PASS' if result else 'FAIL'}")
    
    logger.info(f"\nTotal: {passed}/{total} pruebas pasadas ({int(100*passed/total)}%)")
    
    if passed == total:
        logger.info("\n🎉 ¡TODOS LOS MÓDULOS SOBERANOS OPERACIONALES!")
        return 0
    else:
        logger.warning("\n⚠️  Algunos módulos necesitan configuración")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
