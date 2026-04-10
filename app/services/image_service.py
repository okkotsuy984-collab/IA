import os
import logging
import requests
from typing import Optional, Dict, Any
from config.settings import HUGGINGFACE_API_KEY, IMAGE_GENERATION_MODEL
from app.services.image_gen import image_service as local_image_service

logger = logging.getLogger(__name__)


class ImageService:
    """Servicio para generar imágenes - LOCAL FIRST, fallback a HuggingFace.
    
    Prioridad:
    1. Generación LOCAL con Stable Diffusion (image_gen.py)
    2. Fallback a HuggingFace API si no disponible localmente
    
    Soberanía: 100% local si es posible, mínima dependencia externa.
    """

    @staticmethod
    def generate(prompt: str, model: str = IMAGE_GENERATION_MODEL, local_first: bool = True) -> Optional[Dict[str, Any]]:
        """Genera imagen con fallback escalado.
        
        Args:
            prompt: Descripción de la imagen a generar
            model: Modelo a usar (ignorado si local)
            local_first: Intentar generación local primero
            
        Returns:
            Dict con 'image' (PIL Image) y 'metadata', o bytes si HuggingFace, o None
            
        Raises:
            RuntimeError: Si ambas fallan y se requiere
            ValueError: Si el prompt está vacío
        """
        if not prompt or not prompt.strip():
            logger.error("Prompt vacío para generación de imagen")
            raise ValueError("El prompt no puede estar vacío")

        # 1. Intentar generación LOCAL si está habilitada
        if local_first:
            logger.info(f"🖼️  Intentando imagen LOCAL: {prompt[:50]}...")
            local_result = ImageService._generate_local(prompt)
            if local_result:
                logger.info("✅ Imagen generada localmente")
                return local_result
            else:
                logger.warning("❌ Generación local fallida, intentando fallback...")

        # 2. Fallback a HuggingFace API
        logger.info(f"🌐 Fallback a HuggingFace API: {prompt[:50]}...")
        api_result = ImageService._generate_huggingface(prompt, model)
        if api_result:
            logger.info("✅ Imagen generada via HuggingFace API")
            return api_result
        
        logger.error("❌ Ambos métodos de generación fallaron")
        return None

    @staticmethod
    def _generate_local(prompt: str) -> Optional[Dict[str, Any]]:
        """Genera imagen usando Stable Diffusion local."""
        try:
            # Asegurar que el modelo está cargado
            if not local_image_service.generators[local_image_service.current_model].is_loaded:
                logger.debug("Cargando modelo Stable Diffusion...")
                local_image_service.generators[local_image_service.current_model].load_model()
            
            # Generar imagen
            result = local_image_service.generate(
                prompt=prompt,
                negative_prompt="blurry, low quality, logo, watermark",
                width=512,
                height=512,
                num_inference_steps=20,
                guidance_scale=7.5
            )
            
            return result
        except Exception as e:
            logger.warning(f"Error en generación local: {e}")
            return None

    @staticmethod
    def _generate_huggingface(prompt: str, model: str) -> Optional[bytes]:
        """Fallback a HuggingFace API si local no disponible."""
        if not HUGGINGFACE_API_KEY:
            logger.warning("HUGGINGFACE_API_KEY no configurada - continuando sin API")
            return None

        try:
            url = f"https://api-inference.huggingface.co/models/{model}"
            headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
            payload = {"inputs": prompt}

            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=60
            )

            if response.status_code == 200:
                logger.info(f"Imagen generada via API: {len(response.content)} bytes")
                return response.content
            else:
                logger.error(f"Error HuggingFace {response.status_code}: {response.text[:200]}")
                return None

        except requests.Timeout:
            logger.error("Timeout generando imagen via API")
            return None
        except requests.RequestException as e:
            logger.error(f"Error conexión API: {e}")
            return None

    @staticmethod
    def save_image(image_data: Any, path: str) -> str:
        """Guarda imagen en path y retorna la ruta.
        
        Args:
            image_data: PIL Image (local) o bytes (API)
            path: Ruta donde guardar
            
        Returns:
            Ruta del archivo guardado
        """
        try:
            dir_path = os.path.dirname(path)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)

            # Manejo de PIL Image vs bytes
            if hasattr(image_data, 'save'):
                # Es una PIL Image
                image_data.save(path)
                logger.info(f"PIL Image guardada en: {path}")
            elif isinstance(image_data, bytes):
                # Son bytes
                with open(path, "wb") as f:
                    f.write(image_data)
                logger.info(f"Imagen (bytes) guardada en: {path}")
            else:
                raise ValueError(f"Tipo de imagen no soportado: {type(image_data)}")

            return path

        except Exception as e:
            logger.error(f"Error guardando imagen en {path}: {e}")
            raise
