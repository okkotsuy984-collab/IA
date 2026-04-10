"""
Rutas API para Soberanía - Cerebro v3.0

Endpoints para verificar estado y capacidades soberanas.
"""

from fastapi import APIRouter, HTTPException, status
from app.services.sovereignty_integration import (
    sovereignty,
    sovereign_search_query,
    enrich_with_sovereignty,
    generate_sovereign_image
)

router = APIRouter(prefix="/api/sovereignty", tags=["Soberanía"])


@router.get("/status")
async def get_sovereignty_status():
    """
    Obtiene estado completo de todos los servicios soberanos.
    
    Returns:
        Dict con estado de cada servicio y nivel de soberanía
    """
    return sovereignty.get_status()


@router.get("/capabilities")
async def get_sovereign_capabilities():
    """
    Obtiene lista de capacidades soberanas disponibles.
    
    Returns:
        Dict con disponibilidad de cada capacidad
    """
    return sovereignty.get_sovereign_capabilities()


@router.post("/search")
async def sovereign_search(query: str):
    """
    Búsqueda soberana integrada (SearXNG + Wikipedia offline).
    
    Args:
        query: Término a buscar
        
    Returns:
        Resultados de búsqueda de múltiples fuentes
    """
    if not query or len(query.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="query no puede estar vacía"
        )
    
    results = sovereign_search_query(query)
    
    if not results.get("sources"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Ningún servicio de búsqueda disponible"
        )
    
    return results


@router.post("/image")
async def generate_image(prompt: str, width: int = 512, height: int = 512, steps: int = 20):
    """
    Genera imagen usando Stable Diffusion local (100% soberano).
    
    Args:
        prompt: Descripción de la imagen
        width: Ancho (512 o 768)
        height: Alto (512 o 768)
        steps: Pasos de inferencia (20-50)
        
    Returns:
        Dict con ruta de imagen y metadata
    """
    if not prompt or len(prompt.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="prompt no puede estar vacío"
        )
    
    if width not in [512, 768] or height not in [512, 768]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="width y height deben ser 512 o 768"
        )
    
    if not (20 <= steps <= 50):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="steps debe estar entre 20 y 50"
        )
    
    result = generate_sovereign_image(
        prompt,
        width=width,
        height=height,
        num_inference_steps=steps
    )
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Servicio de generación de imágenes no disponible"
        )
    
    return {
        "status": "success",
        "message": "Imagen generada localmente",
        "metadata": result.get("metadata")
    }


@router.get("/health")
async def sovereignty_health():
    """
    Health check rápido de soberanía.
    
    Returns:
        Estado simplificado y nivel de soberanía
    """
    status = sovereignty.get_status()
    level = status.get("sovereignty_level", 0)
    
    health_status = "healthy" if level >= 75 else "degraded" if level >= 50 else "critical"
    
    return {
        "status": health_status,
        "sovereignty_level": level,
        "message": f"Sistema {health_status}. Soberanía: {level}%"
    }
