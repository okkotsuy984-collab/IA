#!/usr/bin/env python3
"""
Demo de Soberanía Completa - Cerebro v3.0

Demuestra el funcionamiento completo del sistema soberano:
- Privacidad avanzada con sanitización automática
- Búsqueda web soberana con SearXNG
- Conocimiento offline con archivos ZIM
- Memoria vectorial inteligente con ChromaDB
- Generación de imágenes local con Stable Diffusion
"""

import logging
import asyncio
import os
from pathlib import Path

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def demo_soberania_completa():
    """Demostrar funcionamiento completo del sistema soberano."""

    print("🧠 === DEMO SOBERANÍA COMPLETA - CEREBRO v3.0 ===\n")

    # 1. Demo de Privacidad
    print("1️⃣ 🔒 DEMO PRIVACIDAD AVANZADA")
    print("-" * 50)

    try:
        from app.utils.privacy_manager import PrivacyManager
        privacy = PrivacyManager()

        test_messages = [
            "Mi email es usuario@gmail.com y mi teléfono 555-1234",
            "Mi dirección IP es 192.168.1.100 y uso VPN NordVPN",
            "Trabajo en Google con ID empleado 12345",
            "Mensaje normal sin datos sensibles"
        ]

        for msg in test_messages:
            sanitized = privacy.sanitize_text(msg)
            print(f"Original: {msg}")
            print(f"Sanitizado: {sanitized}")
            print(f"¿Modificado?: {msg != sanitized}")
            print()

    except Exception as e:
        print(f"❌ Error en demo privacidad: {e}")

    # 2. Demo de Búsqueda Soberana
    print("\n2️⃣ 🔍 DEMO BÚSQUEDA SOBERANA (SearXNG)")
    print("-" * 50)

    try:
        from app.services.search_service import SovereignSearch
        search = SovereignSearch()

        query = "inteligencia artificial soberana"
        print(f"Buscando: '{query}'")

        results = await search.search(query, max_results=3)
        if results:
            print(f"✅ Encontrados {len(results)} resultados:")
            for i, result in enumerate(results[:3], 1):
                print(f"{i}. {result['title'][:60]}...")
                print(f"   URL: {result['url']}")
                print(f"   Contenido: {result['content'][:100]}...")
                print()
        else:
            print("⚠️ No se encontraron resultados (¿SearXNG ejecutándose?)")

    except Exception as e:
        print(f"❌ Error en demo búsqueda: {e}")

    # 3. Demo de Wikipedia Offline
    print("\n3️⃣ 📖 DEMO WIKIPEDIA OFFLINE (Archivos ZIM)")
    print("-" * 50)

    try:
        from app.services.wiki_local import search_wikipedia_offline

        query = "inteligencia artificial"
        print(f"Buscando en Wikipedia offline: '{query}'")

        results = search_wikipedia_offline(query)
        if results:
            print(f"✅ Encontrados {len(results)} artículos:")
            for i, result in enumerate(results[:2], 1):
                print(f"{i}. {result['title']}")
                print(f"   Extracto: {result['extract'][:200]}...")
                print(f"   URL: {result['url']}")
                print()
        else:
            print("⚠️ No se encontraron resultados (¿Archivos ZIM disponibles?)")

    except Exception as e:
        print(f"❌ Error en demo Wikipedia: {e}")

    # 4. Demo de Memoria Vectorial
    print("\n4️⃣ 🧠 DEMO MEMORIA VECTORIAL (ChromaDB)")
    print("-" * 50)

    try:
        from app.services.vector_db import vector_memory

        # Agregar algunos documentos de ejemplo
        docs = [
            "La inteligencia artificial soberana es un sistema que opera completamente offline sin depender de servicios externos.",
            "Stable Diffusion es un modelo de generación de imágenes que puede ejecutarse localmente.",
            "ChromaDB es una base de datos vectorial para embeddings de texto y documentos.",
            "SearXNG es un meta-buscador web que puede ejecutarse en un servidor local."
        ]

        print("Agregando documentos a memoria vectorial...")
        for doc in docs:
            vector_memory.add_document(doc, metadata={'type': 'demo', 'source': 'test'})

        # Buscar
        query = "sistema offline sin dependencias externas"
        print(f"Buscando: '{query}'")

        results = vector_memory.search(query, n_results=2)
        if results:
            print(f"✅ Encontrados {len(results)} resultados relevantes:")
            for i, result in enumerate(results, 1):
                print(f"{i}. {result['document'][:100]}...")
                print(f"   Distancia: {result['distance']:.3f}")
                print()
        else:
            print("⚠️ No se encontraron resultados")

        # Estadísticas
        stats = vector_memory.get_stats()
        print(f"📊 Estadísticas: {stats['total_documents']} documentos, Embedder: {stats['embedder_loaded']}")

    except Exception as e:
        print(f"❌ Error en demo memoria vectorial: {e}")

    # 5. Demo de Generación de Imágenes (solo si hay GPU o CPU disponible)
    print("\n5️⃣ 🎨 DEMO GENERACIÓN DE IMÁGENES (Stable Diffusion)")
    print("-" * 50)

    try:
        from app.services.image_gen import image_service

        status = image_service.get_status()
        print(f"Estado del servicio: {status}")

        if status['models'][status['current_model']]['model_loaded']:
            prompt = "un cerebro futurista con circuitos neuronales, estilo cyberpunk"
            print(f"Generando imagen: '{prompt}'")

            result = image_service.generate(prompt, width=256, height=256, num_inference_steps=10)
            if result:
                print("✅ Imagen generada exitosamente")
                print(f"📏 Dimensiones: {result['metadata']['width']}x{result['metadata']['height']}")
                print(f"🎯 Pasos: {result['metadata']['steps']}")
                print("💾 Imagen guardada en memoria")
            else:
                print("❌ Error generando imagen")
        else:
            print("⚠️ Modelo de imágenes no cargado (requiere GPU o mucho tiempo en CPU)")

    except Exception as e:
        print(f"❌ Error en demo imágenes: {e}")

    # 6. Demo de Integración Completa
    print("\n6️⃣ 🔄 DEMO INTEGRACIÓN COMPLETA")
    print("-" * 50)

    try:
        from app.core.orchestrator import run as run_pipeline
        from sqlalchemy.orm import sessionmaker
        from app.db.database import engine

        # Crear sesión de BD
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()

        test_user_id = 999
        test_message = "Explica qué es la soberanía digital en IA"

        print(f"Usuario {test_user_id}: '{test_message}'")

        result = run_pipeline(test_user_id, test_message, db)

        print("✅ Pipeline completado exitosamente")
        print(f"📝 Respuesta: {result['response'][:200]}...")
        print(f"📋 Plan: {result['plan']}")
        print(f"🔍 Fuentes de contexto: {result['context_sources']}")
        print(f"🔒 ¿Mensaje sanitizado?: {result['privacy_sanitized']}")

        db.close()

    except Exception as e:
        print(f"❌ Error en demo integración: {e}")

    print("\n🎉 === DEMO COMPLETADA ===")
    print("Cerebro v3.0 está listo para uso soberano y privado.")
    print("Recuerda: ¡Nunca envíes datos sensibles a servicios externos!")

if __name__ == "__main__":
    # Ejecutar demo
    asyncio.run(demo_soberania_completa())