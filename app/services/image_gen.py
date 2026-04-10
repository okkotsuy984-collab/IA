"""
Pipeline de Generación de Imágenes Local - Cerebro v3.0

Implementa generación de imágenes usando Stable Diffusion local
con la librería diffusers de HuggingFace.

Requiere: diffusers, torch, transformers, accelerate
"""

import logging
import os
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
import torch

try:
    from diffusers import StableDiffusionPipeline, StableDiffusionXLPipeline
    from diffusers import EulerDiscreteScheduler, DPMSolverMultistepScheduler
    HAS_DIFFUSERS = True
except ImportError:
    HAS_DIFFUSERS = False
    logging.warning("diffusers no instalado. Instala: pip install diffusers torch transformers accelerate")

logger = logging.getLogger(__name__)


class LocalImageGenerator:
    """Generador de imágenes local usando Stable Diffusion."""

    def __init__(self,
                 model_name: str = "stabilityai/stable-diffusion-2-1",
                 use_sdxl: bool = False,
                 device: str = "auto"):
        """
        Inicializa el generador de imágenes.

        Args:
            model_name: Nombre del modelo SD
            use_sdxl: Usar SDXL en lugar de SD 2.1
            device: Dispositivo ('auto', 'cpu', 'cuda', 'mps')
        """
        self.model_name = model_name
        self.use_sdxl = use_sdxl
        self.device = self._get_device(device)
        self.pipeline = None
        self.is_loaded = False

        logger.info(f"ImageGenerator inicializado: {model_name}, device: {self.device}")

    def _get_device(self, device: str) -> str:
        """Determina el dispositivo óptimo."""
        if device != "auto":
            return device

        # Auto-detectar
        if torch.cuda.is_available():
            return "cuda"
        elif hasattr(torch, 'mps') and torch.mps.is_available():
            return "mps"  # Apple Silicon
        else:
            return "cpu"

    def load_model(self) -> bool:
        """
        Carga el modelo de Stable Diffusion.

        Returns:
            True si carga exitosa
        """
        if not HAS_DIFFUSERS:
            logger.error("diffusers no disponible")
            return False

        try:
            logger.info(f"Cargando modelo {self.model_name} en {self.device}...")

            # Configurar scheduler optimizado
            scheduler = DPMSolverMultistepScheduler.from_pretrained(
                self.model_name,
                subfolder="scheduler"
            )

            # Cargar pipeline
            if self.use_sdxl:
                self.pipeline = StableDiffusionXLPipeline.from_pretrained(
                    self.model_name,
                    scheduler=scheduler,
                    torch_dtype=torch.float16 if self.device != "cpu" else torch.float32,
                    use_safetensors=True
                )
            else:
                self.pipeline = StableDiffusionPipeline.from_pretrained(
                    self.model_name,
                    scheduler=scheduler,
                    torch_dtype=torch.float16 if self.device != "cpu" else torch.float32,
                    use_safetensors=True
                )

            # Mover a dispositivo
            self.pipeline = self.pipeline.to(self.device)

            # Optimizaciones
            if self.device != "cpu":
                self.pipeline.enable_attention_slicing()  # Reduce VRAM
                if hasattr(self.pipeline, 'enable_xformers_memory_efficient_attention'):
                    try:
                        self.pipeline.enable_xformers_memory_efficient_attention()
                        logger.info("xFormers activado para eficiencia de memoria")
                    except Exception as e:
                        logger.warning(f"xFormers no disponible: {e}")

            self.is_loaded = True
            logger.info("✅ Modelo cargado exitosamente")
            return True

        except Exception as e:
            logger.error(f"❌ Error cargando modelo: {e}")
            return False

    def generate_image(self,
                      prompt: str,
                      negative_prompt: str = "",
                      width: int = 512,
                      height: int = 512,
                      num_inference_steps: int = 20,
                      guidance_scale: float = 7.5,
                      seed: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Genera imagen desde prompt.

        Args:
            prompt: Descripción de la imagen
            negative_prompt: Lo que NO debe incluir
            width: Ancho de la imagen
            height: Alto de la imagen
            num_inference_steps: Pasos de inferencia
            guidance_scale: Escala de guía
            seed: Semilla para reproducibilidad

        Returns:
            Dict con imagen PIL y metadata, o None si error
        """
        if not self.is_loaded:
            logger.error("Modelo no cargado. Llama load_model() primero")
            return None

        try:
            logger.info(f"Generando imagen: '{prompt[:50]}...'")

            # Configurar generador para reproducibilidad
            generator = None
            if seed is not None:
                generator = torch.Generator(device=self.device).manual_seed(seed)

            # Generar imagen
            with torch.autocast(self.device) if self.device != "cpu" else torch.no_grad():
                result = self.pipeline(
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    width=width,
                    height=height,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                    generator=generator
                )

            image = result.images[0]

            # Metadata
            metadata = {
                'prompt': prompt,
                'negative_prompt': negative_prompt,
                'width': width,
                'height': height,
                'steps': num_inference_steps,
                'guidance_scale': guidance_scale,
                'seed': seed,
                'model': self.model_name,
                'device': self.device
            }

            logger.info("✅ Imagen generada exitosamente")
            return {
                'image': image,
                'metadata': metadata
            }

        except Exception as e:
            logger.error(f"❌ Error generando imagen: {e}")
            return None

    def unload_model(self):
        """Libera memoria del modelo."""
        if self.pipeline:
            del self.pipeline
            self.pipeline = None
            self.is_loaded = False
            torch.cuda.empty_cache() if torch.cuda.is_available() else None
            logger.info("Modelo descargado de memoria")

    def get_status(self) -> Dict[str, Any]:
        """Estado del generador de imágenes."""
        return {
            'model_loaded': self.is_loaded,
            'model_name': self.model_name,
            'device': self.device,
            'use_sdxl': self.use_sdxl,
            'diffusers_available': HAS_DIFFUSERS,
            'cuda_available': torch.cuda.is_available(),
            'mps_available': hasattr(torch, 'mps') and torch.mps.is_available(),
            'memory_info': self._get_memory_info()
        }

    def _get_memory_info(self) -> Dict[str, Any]:
        """Información de memoria disponible."""
        info = {}

        if torch.cuda.is_available():
            info['cuda_memory_allocated'] = f"{torch.cuda.memory_allocated()/1024**3:.2f}GB"
            info['cuda_memory_reserved'] = f"{torch.cuda.memory_reserved()/1024**3:.2f}GB"

        # Memoria RAM
        try:
            import psutil
            memory = psutil.virtual_memory()
            info['ram_total'] = f"{memory.total/1024**3:.2f}GB"
            info['ram_available'] = f"{memory.available/1024**3:.2f}GB"
            info['ram_percent'] = f"{memory.percent}%"
        except ImportError:
            info['ram_info'] = 'psutil no disponible'

        return info


class ImageGenerationService:
    """Servicio completo de generación de imágenes con gestión de modelos."""

    def __init__(self, models_dir: str = "./models"):
        """
        Inicializa servicio con directorio de modelos.

        Args:
            models_dir: Directorio para cache de modelos
        """
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True)

        # Modelos disponibles
        self.generators = {
            'sd_2_1': LocalImageGenerator("stabilityai/stable-diffusion-2-1", use_sdxl=False),
            'sd_xl': LocalImageGenerator("stabilityai/stable-diffusion-xl-base-1.0", use_sdxl=True),
        }

        self.current_model = 'sd_2_1'
        self._ensure_models_loaded()

    def _ensure_models_loaded(self):
        """Asegura que al menos un modelo esté cargado."""
        for name, generator in self.generators.items():
            if not generator.is_loaded:
                try:
                    if generator.load_model():
                        self.current_model = name
                        logger.info(f"Modelo {name} cargado por defecto")
                        break
                except Exception as e:
                    logger.warning(f"No se pudo cargar {name}: {e}")

    def generate(self, prompt: str, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Genera imagen usando el modelo actual.

        Args:
            prompt: Descripción de la imagen
            **kwargs: Parámetros adicionales

        Returns:
            Resultado de generación
        """
        generator = self.generators.get(self.current_model)
        if not generator or not generator.is_loaded:
            logger.error("No hay modelo cargado disponible")
            return None

        return generator.generate_image(prompt, **kwargs)

    def switch_model(self, model_name: str) -> bool:
        """
        Cambia el modelo activo.

        Args:
            model_name: Nombre del modelo ('sd_2_1', 'sd_xl')

        Returns:
            True si cambio exitoso
        """
        if model_name not in self.generators:
            logger.error(f"Modelo {model_name} no disponible")
            return False

        # Descargar modelo actual
        if self.generators[self.current_model].is_loaded:
            self.generators[self.current_model].unload_model()

        # Cargar nuevo modelo
        if self.generators[model_name].load_model():
            self.current_model = model_name
            logger.info(f"Modelo cambiado a {model_name}")
            return True

        return False

    def get_status(self) -> Dict[str, Any]:
        """Estado completo del servicio."""
        return {
            'current_model': self.current_model,
            'models': {name: gen.get_status() for name, gen in self.generators.items()},
            'models_dir': str(self.models_dir)
        }


# Instancia global
image_service = ImageGenerationService()


def generate_local_image(prompt: str, **kwargs) -> Optional[Dict[str, Any]]:
    """
    Función de conveniencia para generar imágenes localmente.

    Args:
        prompt: Descripción de la imagen
        **kwargs: Parámetros adicionales

    Returns:
        Resultado de generación
    """
    return image_service.generate(prompt, **kwargs)