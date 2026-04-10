#!/usr/bin/env python3
"""
Servicio de Generación de Imágenes Local - Cerebro v3.0

Servicio FastAPI independiente para generación de imágenes
usando Stable Diffusion local.
"""

import logging
import os
from typing import Dict, Any, Optional
from pathlib import Path
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
import base64
import io

# Importar nuestro servicio de imágenes
from app.services.image_gen import image_service, LocalImageGenerator

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crear app FastAPI
app = FastAPI(
    title="Cerebro Image Generation Service",
    description="Servicio soberano de generación de imágenes usando Stable Diffusion local",
    version="3.0.0"
)

class ImageRequest(BaseModel):
    prompt: str
    negative_prompt: str = ""
    width: int = 512
    height: int = 512
    num_inference_steps: int = 20
    guidance_scale: float = 7.5
    seed: Optional[int] = None
    model: str = "sd_2_1"  # 'sd_2_1' o 'sd_xl'

class ImageResponse(BaseModel):
    success: bool
    image_b64: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

@app.on_event("startup")
async def startup_event():
    """Inicializar servicio al arranque."""
    logger.info("🚀 Iniciando servicio de generación de imágenes...")

    # Asegurar que al menos un modelo esté cargado
    if not image_service.generators[image_service.current_model].is_loaded:
        logger.info("Cargando modelo por defecto...")
        success = image_service.generators[image_service.current_model].load_model()
        if not success:
            logger.error("❌ No se pudo cargar ningún modelo de imágenes")
        else:
            logger.info("✅ Modelo cargado exitosamente")

@app.get("/")
async def root():
    """Endpoint raíz."""
    return {
        "service": "Cerebro Image Generation",
        "version": "3.0.0",
        "status": "active",
        "models": list(image_service.generators.keys())
    }

@app.get("/health")
async def health_check():
    """Verificación de salud del servicio."""
    status = image_service.get_status()
    return {
        "status": "healthy" if status['models'][status['current_model']]['model_loaded'] else "unhealthy",
        "current_model": status['current_model'],
        "models_loaded": sum(1 for m in status['models'].values() if m['model_loaded'])
    }

@app.post("/generate", response_model=ImageResponse)
async def generate_image(request: ImageRequest):
    """
    Generar imagen desde prompt.

    Args:
        request: Solicitud de generación

    Returns:
        Respuesta con imagen en base64
    """
    try:
        logger.info(f"Generando imagen: '{request.prompt[:50]}...'")

        # Cambiar modelo si es necesario
        if request.model != image_service.current_model:
            success = image_service.switch_model(request.model)
            if not success:
                raise HTTPException(
                    status_code=400,
                    detail=f"No se pudo cambiar al modelo {request.model}"
                )

        # Generar imagen
        result = image_service.generate(
            prompt=request.prompt,
            negative_prompt=request.negative_prompt,
            width=request.width,
            height=request.height,
            num_inference_steps=request.num_inference_steps,
            guidance_scale=request.guidance_scale,
            seed=request.seed
        )

        if not result:
            raise HTTPException(
                status_code=500,
                detail="Error generando imagen"
            )

        # Convertir imagen PIL a base64
        image = result['image']
        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        image_b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

        logger.info("✅ Imagen generada exitosamente")

        return ImageResponse(
            success=True,
            image_b64=image_b64,
            metadata=result['metadata']
        )

    except Exception as e:
        logger.error(f"❌ Error en generación: {e}")
        return ImageResponse(
            success=False,
            error=str(e)
        )

@app.get("/models")
async def list_models():
    """Listar modelos disponibles."""
    status = image_service.get_status()
    return {
        "current_model": status['current_model'],
        "models": {
            name: {
                "loaded": info['model_loaded'],
                "device": info['device'],
                "model_name": info['model_name'],
                "use_sdxl": info['use_sdxl']
            }
            for name, info in status['models'].items()
        }
    }

@app.post("/switch-model")
async def switch_model(model_name: str):
    """
    Cambiar modelo activo.

    Args:
        model_name: Nombre del modelo ('sd_2_1', 'sd_xl')
    """
    success = image_service.switch_model(model_name)
    if not success:
        raise HTTPException(
            status_code=400,
            detail=f"No se pudo cambiar al modelo {model_name}"
        )

    return {"success": True, "current_model": model_name}

@app.get("/status")
async def get_status():
    """Estado completo del servicio."""
    return image_service.get_status()

if __name__ == "__main__":
    # Ejecutar servidor
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")

    logger.info(f"🚀 Iniciando servidor en {host}:{port}")
    uvicorn.run(
        "image_gen_service:app",
        host=host,
        port=port,
        reload=False,
        log_level="info"
    )