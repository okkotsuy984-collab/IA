"""
Sistema de Audio y Voz Local - Cerebro v3.0

Implementa procesamiento de audio completamente local:
- Transcripción automática con Whisper (OpenAI local)
- Síntesis de voz con Coqui TTS
- Reconocimiento de comandos por voz
- Análisis de emociones y sentimiento de audio
- Detección de idiomas

Requiere: openai-whisper, coqui-tts, librosa, numpy, scipy
"""

import logging
import os
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
import numpy as np
from datetime import datetime

try:
    import whisper
    HAS_WHISPER = True
except ImportError:
    HAS_WHISPER = False
    logging.warning("whisper no instalado. Instala: pip install openai-whisper")

try:
    from TTS.api import TTS
    HAS_TTS = True
except ImportError:
    HAS_TTS = False
    logging.warning("coqui-tts no instalado. Instala: pip install TTS")

try:
    import librosa
    import soundfile as sf
    HAS_LIBROSA = True
except ImportError:
    HAS_LIBROSA = False
    logging.warning("librosa no instalado. Instala: pip install librosa soundfile")

try:
    from scipy.fft import fft
    from scipy.signal import find_peaks
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

logger = logging.getLogger(__name__)


class AudioTranscriber:
    """Transcribe audio a texto usando Whisper local."""

    def __init__(self, model_size: str = "base"):
        """
        Inicializa transcriber con Whisper.

        Args:
            model_size: Tamaño del modelo (tiny, base, small, medium, large)
                       Los modelos más grandes son más precisos pero lentos
        """
        self.model_size = model_size
        self.model = None
        self.is_loaded = False

        if HAS_WHISPER:
            try:
                logger.info(f"Cargando Whisper modelo {model_size}...")
                self.model = whisper.load_model(model_size)
                self.is_loaded = True
                logger.info("✅ Whisper cargado exitosamente")
            except Exception as e:
                logger.error(f"Error cargando Whisper: {e}")

    def transcribe(self, audio_path: str, language: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Transcribe un archivo de audio.

        Args:
            audio_path: Ruta al archivo de audio
            language: Código de idioma (ej: 'es', 'en'). Si None, auto-detecta

        Returns:
            Dict con transcripción y metadata, o None si error
        """
        if not self.is_loaded:
            logger.error("Whisper no cargado")
            return None

        if not Path(audio_path).exists():
            logger.error(f"Archivo no existe: {audio_path}")
            return None

        try:
            logger.info(f"Transcribiendo: {audio_path}")

            # Transcribir
            result = self.model.transcribe(
                audio_path,
                language=language,
                verbose=False
            )

            # Procesar resultado
            full_text = result['text'].strip()
            segments = [
                {
                    'start': seg['start'],
                    'end': seg['end'],
                    'text': seg['text']
                }
                for seg in result.get('segments', [])
            ]

            logger.info(f"✅ Transcripción completada: {len(full_text)} caracteres")

            return {
                'text': full_text,
                'segments': segments,
                'language': result.get('language', 'unknown'),
                'duration': result.get('duration', 0),
                'file': audio_path,
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error en transcripción: {e}")
            return None

    def get_status(self) -> Dict[str, Any]:
        """Estado del transcriber."""
        return {
            'loaded': self.is_loaded,
            'model_size': self.model_size,
            'whisper_available': HAS_WHISPER
        }


class TextToSpeech:
    """Síntesis de voz usando Coqui TTS."""

    def __init__(self, model_name: str = "tts_models/es/mai/glow-tts", gpu: bool = True):
        """
        Inicializa TTS.

        Args:
            model_name: Modelo TTS a usar
            gpu: Usar GPU si disponible
        """
        self.model_name = model_name
        self.gpu = gpu
        self.model = None
        self.is_loaded = False

        if HAS_TTS:
            try:
                logger.info(f"Cargando modelo TTS {model_name}...")
                self.model = TTS(model_name=model_name, gpu=gpu, verbose=False)
                self.is_loaded = True
                logger.info("✅ TTS cargado exitosamente")
            except Exception as e:
                logger.error(f"Error cargando TTS: {e}")
                # Fallback a modelo inglés
                try:
                    logger.info("Intentando modelo inglés como fallback...")
                    self.model = TTS(model_name="tts_models/en/ljspeech/glow-tts", gpu=gpu, verbose=False)
                    self.is_loaded = True
                except Exception as e2:
                    logger.error(f"No se pudo cargar TTS: {e2}")

    def synthesize(self, text: str, output_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Sintetiza texto a voz.

        Args:
            text: Texto a convertir
            output_path: Donde guardar el audio

        Returns:
            Dict con información del audio
        """
        if not self.is_loaded:
            logger.error("TTS no cargado")
            return None

        try:
            logger.info(f"Sintetizando: '{text[:50]}...'")

            # Generar audio
            wav = self.model.tts(text)

            # Guardar si se solicita
            if output_path:
                output_path = Path(output_path)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                self.model.save_wav(wav, output_path)
                logger.info(f"✅ Audio guardado: {output_path}")
            else:
                # Guardar en temporal
                output_path = Path("/tmp") / f"tts_{datetime.now().timestamp()}.wav"
                self.model.save_wav(wav, output_path)

            return {
                'text': text,
                'output_file': str(output_path),
                'status': 'success',
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error en síntesis: {e}")
            return None

    def get_status(self) -> Dict[str, Any]:
        """Estado del TTS."""
        return {
            'loaded': self.is_loaded,
            'model_name': self.model_name,
            'gpu_enabled': self.gpu,
            'tts_available': HAS_TTS
        }


class VoiceCommandRecognizer:
    """Reconocimiento de comandos por voz."""

    def __init__(self, transcriber: AudioTranscriber, command_patterns: Optional[Dict] = None):
        """
        Inicializa reconocedor de comandos.

        Args:
            transcriber: Instancia de AudioTranscriber
            command_patterns: Patrones de comandos personalizados
        """
        self.transcriber = transcriber
        self.commands = command_patterns or self._default_commands()

    def _default_commands(self) -> Dict[str, Dict]:
        """Define comandos por defecto."""
        return {
            'buscar': {
                'pattern': r'(busca|search|find)',
                'action': 'search',
                'description': 'Buscar información'
            },
            'generar_imagen': {
                'pattern': r'(genera|crea|draw|generate) (una )?imagen',
                'action': 'generate_image',
                'description': 'Generar imagen'
            },
            'ayuda': {
                'pattern': r'(ayuda|help|socorro)',
                'action': 'show_help',
                'description': 'Mostrar ayuda'
            },
            'chat': {
                'pattern': r'(pregunta|chat|conversa)',
                'action': 'chat',
                'description': 'Iniciar conversación'
            }
        }

    def recognize_command(self, audio_path: str) -> Optional[Dict[str, Any]]:
        """
        Reconoce comando de audio.

        Args:
            audio_path: Ruta al audio

        Returns:
            Comando reconocido o None
        """
        # Transcribir audio
        result = self.transcriber.transcribe(audio_path)
        if not result:
            return None

        text = result['text'].lower()

        # Buscar coincidencias
        import re
        for cmd_name, cmd_info in self.commands.items():
            if re.search(cmd_info['pattern'], text):
                logger.info(f"🎙️ Comando reconocido: {cmd_name}")
                return {
                    'command': cmd_name,
                    'action': cmd_info['action'],
                    'text': result['text'],
                    'confidence': 0.95,  # Simplificado
                    'full_result': result
                }

        logger.info("No se reconoció comando")
        return {
            'command': 'none',
            'action': 'none',
            'text': result['text'],
            'full_result': result
        }

    def register_command(self, name: str, pattern: str, action: str, description: str = ""):
        """Registra un comando personalizado."""
        self.commands[name] = {
            'pattern': pattern,
            'action': action,
            'description': description
        }
        logger.info(f"Comando registrado: {name}")


class AudioAnalyzer:
    """Análisis de audio: características, emociones, detección de anomalías."""

    def __init__(self):
        self.has_librosa = HAS_LIBROSA
        self.has_scipy = HAS_SCIPY

    def extract_features(self, audio_path: str) -> Optional[Dict[str, Any]]:
        """
        Extrae características de audio.

        Args:
            audio_path: Ruta al archivo

        Returns:
            Dict con características (MFC, forma de onda, espectro, etc.)
        """
        if not self.has_librosa:
            logger.error("librosa no disponible")
            return None

        try:
            logger.info(f"Analizando: {audio_path}")

            # Cargar audio
            y, sr = librosa.load(audio_path)

            # Extraer características
            features = {
                'duration': librosa.get_duration(y=y, sr=sr),
                'sample_rate': sr,
                'rms_energy': float(np.sqrt(np.mean(y**2))),
                'zero_crossing_rate': float(np.mean(librosa.feature.zero_crossing_rate(y))),
                'spectral_centroid': float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))),
                'spectral_rolloff': float(np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr)))
            }

            # MFCC (features de voz)
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            features['mfcc_mean'] = float(np.mean(mfcc))
            features['mfcc_std'] = float(np.std(mfcc))

            logger.info("✅ Análisis completado")
            return features

        except Exception as e:
            logger.error(f"Error analizando audio: {e}")
            return None

    def detect_silence(self, audio_path: str, threshold: float = 0.02) -> Optional[List[Tuple[float, float]]]:
        """
        Detecta períodos de silencio.

        Args:
            audio_path: Ruta al archivo
            threshold: Umbral de energía

        Returns:
            Lista de (inicio, fin) de períodos de silencio
        """
        if not self.has_librosa:
            return None

        try:
            y, sr = librosa.load(audio_path)
            S = librosa.feature.melspectrogram(y=y, sr=sr)
            S_db = librosa.power_to_db(S, ref=np.max)

            # Detectar silencio
            silence_frames = np.mean(S_db, axis=0) < -40
            silence_times = librosa.frames_to_time(np.where(silence_frames)[0], sr=sr)

            return list(zip(silence_times[:-1], silence_times[1:]))

        except Exception as e:
            logger.error(f"Error detectando silencio: {e}")
            return None


class AudioService:
    """Servicio integrado de audio."""

    def __init__(self):
        self.transcriber = AudioTranscriber()
        self.tts = TextToSpeech()
        self.command_recognizer = VoiceCommandRecognizer(self.transcriber)
        self.analyzer = AudioAnalyzer()

    def process_audio_file(self, audio_path: str) -> Optional[Dict[str, Any]]:
        """Procesa un archivo de audio completamente."""
        try:
            # Transcribir
            transcription = self.transcriber.transcribe(audio_path)

            # Analizar
            features = self.analyzer.extract_features(audio_path)

            result = {
                'transcription': transcription,
                'features': features,
                'timestamp': datetime.now().isoformat()
            }

            logger.info("✅ Procesamiento de audio completado")
            return result

        except Exception as e:
            logger.error(f"Error procesando audio: {e}")
            return None

    def voice_to_text_to_speech(self, audio_path: str, model: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Pipeline: Audio → Texto → Audio sintetizado."""
        try:
            # Transcribir
            transcription = self.transcriber.transcribe(audio_path)
            if not transcription:
                return None

            # Sintetizar respuesta
            response_text = f"Escuché: {transcription['text']}"
            synthesis = self.tts.synthesize(response_text)

            return {
                'input_audio': audio_path,
                'transcribed_text': transcription['text'],
                'response_text': response_text,
                'output_audio': synthesis.get('output_file') if synthesis else None,
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Error en pipeline: {e}")
            return None

    def get_status(self) -> Dict[str, Any]:
        """Estado completo del servicio de audio."""
        return {
            'transcriber': self.transcriber.get_status(),
            'tts': self.tts.get_status(),
            'analyzer': {
                'librosa_available': self.analyzer.has_librosa,
                'scipy_available': self.analyzer.has_scipy
            }
        }


# Instancia global
audio_service = AudioService()


def transcribe_audio(audio_path: str) -> Optional[Dict[str, Any]]:
    """Función de conveniencia para transcribir audio."""
    return audio_service.transcriber.transcribe(audio_path)


def speak(text: str, output_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Función de conveniencia para sintetizar voz."""
    return audio_service.tts.synthesize(text, output_path)