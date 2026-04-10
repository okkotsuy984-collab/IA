import logging
import uuid
from typing import Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.core.llm import LLM
from app.agents.planner import PlannerAgent
from app.agents.executor import ExecutorAgent
from app.agents.analyst import AnalystAgent
from app.services.memory_service import MemoryService
from app.services.search_service import enrich_context_with_search
from app.services.wiki_local import search_wikipedia_offline
from app.services.vector_db import search_vector_memory, add_to_vector_memory
from app.utils.privacy_manager import PrivacyManager

logger = logging.getLogger(__name__)

# Inicializar agentes y servicios (singleton)
llm = LLM()
planner = PlannerAgent()
executor = ExecutorAgent()
analyst = AnalystAgent()
privacy_manager = PrivacyManager()

# Configuración del sistema
SYSTEM_PROMPT = (
    "Actúa como Cerebro v3.0, un sistema de inteligencia artificial completamente soberano "
    "y privado ejecutándose en infraestructura 100% local. Tu motor es Ollama con Llama3, "
    "tu memoria reside en SQLite encriptada, y tienes acceso a servicios soberanos locales: "
    "búsqueda web con SearXNG, conocimiento enciclopédico offline con archivos ZIM, "
    "generación de imágenes local con Stable Diffusion, y memoria vectorial inteligente con ChromaDB. "
    "Tu propósito es asistir en tareas de ciberseguridad, desarrollo Python, investigación y gestión de sistemas. "
    "Prioriza la privacidad: nunca envíes datos sensibles a servicios externos. "
    "Responde de forma técnica, precisa y segura. Responde siempre en el mismo idioma que el usuario."
)
CONTEXT_WINDOW = 10  # Últimos N mensajes para contexto


def run(user_id: int, message: str, db: Session) -> Dict[str, Any]:
    """Pipeline soberano de procesamiento de solicitudes.

    1. Sanitizar entrada por privacidad
    2. Planificar intenciones
    3. Recuperar contexto histórico + memoria vectorial
    4. Enriquecer con búsqueda soberana (SearXNG)
    5. Enriquecer con conocimiento offline (Wikipedia ZIM)
    6. Generar respuesta con LLM local
    7. Ejecutar acciones según plan
    8. Analizar resultados
    9. Persistir en BD encriptada + memoria vectorial

    Args:
        user_id: ID del usuario
        message: Mensaje del usuario
        db: Sesión de base de datos

    Returns:
        Dict con respuesta, plan, ejecución y análisis

    Raises:
        HTTPException: Para errores de validación o servicios
    """
    # Validar entrada
    if not user_id or user_id <= 0:
        logger.error(f"user_id inválido: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="user_id debe ser un número positivo"
        )

    if not message or not message.strip():
        logger.warning(f"Mensaje vacío para user_id={user_id}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El mensaje no puede estar vacío"
        )

    logger.info(f"🔒 Procesando solicitud soberana: user_id={user_id}, msg_len={len(message)}")

    # 1. Sanitizar mensaje por privacidad
    sanitized_message = privacy_manager.sanitize_text(message)
    if sanitized_message != message:
        logger.info(f"📝 Mensaje sanitizado por privacidad")

    memory = MemoryService(db)

    try:
        # 2. Detectar intenciones
        plan = planner.run(sanitized_message)
        logger.debug(f"📋 Plan: {plan}")

        # 3. Recuperar contexto histórico
        history = memory.get_context(user_id, limit=CONTEXT_WINDOW)
        logger.debug(f"📚 Contexto histórico: {len(history)} mensajes")

        # 3b. Buscar en memoria vectorial
        vector_context = search_vector_memory(sanitized_message, n_results=3)
        if vector_context:
            logger.debug(f"🧠 Memoria vectorial: {len(vector_context)} resultados")
            # Agregar contexto vectorial al histórico
            for result in vector_context:
                history.append({
                    'role': 'system',
                    'content': f"Contexto relevante: {result['document'][:500]}..."
                })

        # 4. Enriquecer contexto con búsqueda soberana (SearXNG)
        enriched_context_str = enrich_context_with_search(sanitized_message, history)
        logger.debug(f"🔍 Contexto web enriquecido: {len(enriched_context_str)} caracteres")

        # 5. Enriquecer con conocimiento offline (Wikipedia ZIM)
        wiki_context = search_wikipedia_offline(sanitized_message)
        if wiki_context:
            logger.debug(f"📖 Contexto Wikipedia offline: {len(wiki_context)} artículos")
            enriched_context_str += f"\n\nConocimiento enciclopédico offline:\n"
            for result in wiki_context[:2]:  # Máximo 2 resultados
                enriched_context_str += f"- {result['title']}: {result['content'][:200]}...\n"

        # 6. Generar respuesta con LLM local
        response = llm.generate(SYSTEM_PROMPT, history, sanitized_message)
        logger.info(f"🤖 Respuesta generada: {len(response)} caracteres")

    except RuntimeError as e:
        # Error del LLM - No exponer detalle técnico al cliente
        logger.error(f"LLM error para user_id={user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El servicio de IA no está disponible. Intente más tarde."
        )
    except ValueError as e:
        logger.warning(f"Validación error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    try:
        # 7. Ejecutar acciones
        exec_result = executor.run(plan, response)
        logger.debug(f"⚡ Ejecución: {exec_result['action']}")

        # 8. Analizar resultado
        analysis = analyst.run(exec_result)
        logger.debug(f"📊 Análisis: {analysis['status']}")

        # 9. Persistir en BD encriptada
        memory.add(user_id, "user", sanitized_message)
        memory.add(user_id, "assistant", response)

        # 9b. Agregar conversación a memoria vectorial
        add_to_vector_memory(
            f"Usuario: {sanitized_message}\nAsistente: {response}",
            metadata={
                'type': 'conversation',
                'user_id': user_id,
                'timestamp': str(uuid.uuid1()),
                'plan': plan.get('intent', 'unknown')
            }
        )

        logger.debug(f"💾 Intercambio persistido para user_id={user_id}")

        return {
            "response": response,
            "plan": plan,
            "execution": exec_result,
            "analysis": analysis,
            "privacy_sanitized": sanitized_message != message,
            "context_sources": {
                "historical": len(history),
                "vector_memory": len(vector_context) if vector_context else 0,
                "web_search": bool(enriched_context_str),
                "wikipedia_offline": bool(wiki_context)
            }
        }

    except Exception as e:
        logger.exception(f"Pipeline error para user_id={user_id}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno al procesar la solicitud. Por favor intente de nuevo."
        )
