"""
Integración de Servicios Avanzados - Cerebro v3.0

Punto central para usar nuevos servicios especializados:
- Análisis de código (code_analyzer.py)
- Análisis de datos (analytics_service.py)
- Sistema de plugins (plugin_manager.py)
- Agentes especializados (specialized_agents.py)
- Audio/Voz (audio_service.py)

Este módulo actúa como fachada para los servicios, permitiendo
integración fácil con el pipeline principal de Cerebro.
"""

import logging
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class ServiceIntegration:
    """Integración central de servicios avanzados."""

    def __init__(self):
        """Inicializa integradores de servicios."""
        self.services = {}
        self._initialize_services()

    def _initialize_services(self):
        """Inicializa todos los servicios disponibles."""
        # Cargar servicios con graceful degradation
        
        # 1. Audio Service
        try:
            from app.services.audio_service import audio_service
            self.services['audio'] = audio_service
            logger.info("✅ Audio Service disponible")
        except ImportError:
            logger.warning("❌ Audio Service no disponible")

        # 2. Code Analyzer
        try:
            from app.services.code_analyzer import code_analysis_service
            self.services['code_analyzer'] = code_analysis_service
            logger.info("✅ Code Analyzer Service disponible")
        except ImportError:
            logger.warning("❌ Code Analyzer Service no disponible")

        # 3. Analytics Service
        try:
            from app.services.analytics_service import analytics_service
            self.services['analytics'] = analytics_service
            logger.info("✅ Analytics Service disponible")
        except ImportError:
            logger.warning("❌ Analytics Service no disponible")

        # 4. Plugin Manager
        try:
            from app.services.plugin_manager import plugin_manager, initialize_plugins
            self.services['plugins'] = plugin_manager
            self._plugin_initializer = initialize_plugins
            logger.info("✅ Plugin Manager disponible")
        except ImportError:
            logger.warning("❌ Plugin Manager no disponible")

        # 5. Specialized Agents
        try:
            from app.agents.specialized_agents import get_agent, list_agents
            self.services['agents'] = {
                'get': get_agent,
                'list': list_agents
            }
            logger.info("✅ Specialized Agents disponibles")
        except ImportError:
            logger.warning("❌ Specialized Agents no disponibles")

    def initialize(self) -> Dict[str, bool]:
        """Inicializa todos los servicios."""
        status = {}

        # Inicializar plugins si existe plugin manager
        if 'plugins' in self.services:
            try:
                if self._plugin_initializer():
                    status['plugins'] = True
                    logger.info("✅ Plugins inicializados")
            except Exception as e:
                status['plugins'] = False
                logger.error(f"Error inicializando plugins: {e}")

        return status

    # ========== AUDIO SERVICE METHODS ==========

    def transcribe_audio(self, audio_file: str) -> Optional[Dict[str, Any]]:
        """
        Transcribe audio a texto.

        Args:
            audio_file: Ruta al archivo de audio

        Returns:
            Dict con transcripción
        """
        if 'audio' not in self.services:
            logger.error("Audio Service no disponible")
            return None

        try:
            service = self.services['audio']
            from app.services.audio_service import transcribe_audio
            return transcribe_audio(audio_file)
        except Exception as e:
            logger.error(f"Error transcribiendo audio: {e}")
            return None

    def synthesize_speech(self, text: str, language: str = "es") -> Optional[str]:
        """
        Sintetiza voz desde texto.

        Args:
            text: Texto a sintetizar
            language: Idioma (default: español)

        Returns:
            Ruta al archivo de audio generado
        """
        if 'audio' not in self.services:
            return None

        try:
            service = self.services['audio']
            from app.services.audio_service import speak
            return speak(text, language)
        except Exception as e:
            logger.error(f"Error sintetizando voz: {e}")
            return None

    def analyze_audio(self, audio_file: str) -> Optional[Dict[str, Any]]:
        """
        Analiza características de audio.

        Args:
            audio_file: Ruta al archivo de audio

        Returns:
            Features de audio
        """
        if 'audio' not in self.services:
            return None

        try:
            service = self.services['audio']
            return service.analyzer.analyze(audio_file)
        except Exception as e:
            logger.error(f"Error analizando audio: {e}")
            return None

    # ========== CODE ANALYZER METHODS ==========

    def analyze_code(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Analiza código Python.

        Args:
            file_path: Ruta al archivo

        Returns:
            Resultados del análisis
        """
        if 'code_analyzer' not in self.services:
            logger.error("Code Analyzer no disponible")
            return None

        try:
            service = self.services['code_analyzer']
            return service.reviewer.analyze_file(file_path)
        except Exception as e:
            logger.error(f"Error analizando código: {e}")
            return None

    def generate_tests(self, source_file: str) -> Optional[str]:
        """
        Genera tests para archivo.

        Args:
            source_file: Archivo fuente

        Returns:
            Código de tests
        """
        if 'code_analyzer' not in self.services:
            return None

        try:
            service = self.services['code_analyzer']
            return service.test_generator.generate_tests(source_file)
        except Exception as e:
            logger.error(f"Error generando tests: {e}")
            return None

    def analyze_repository(self, repo_dir: str) -> Optional[Dict[str, Any]]:
        """
        Analiza repositorio completo.

        Args:
            repo_dir: Directorio del repositorio

        Returns:
            Análisis de todos los archivos
        """
        if 'code_analyzer' not in self.services:
            return None

        try:
            service = self.services['code_analyzer']
            return service.analyze_repository(repo_dir)
        except Exception as e:
            logger.error(f"Error analizando repositorio: {e}")
            return None

    # ========== ANALYTICS SERVICE METHODS ==========

    def load_data(self, file_path: str) -> Optional[Any]:
        """
        Carga datos de archivo.

        Args:
            file_path: Ruta al archivo de datos

        Returns:
            DataFrame cargado
        """
        if 'analytics' not in self.services:
            logger.error("Analytics Service no disponible")
            return None

        try:
            service = self.services['analytics']
            return service.load_data(file_path)
        except Exception as e:
            logger.error(f"Error cargando datos: {e}")
            return None

    def analyze_data(self) -> Optional[Dict[str, Any]]:
        """
        Executa análisis completo de datos.

        Returns:
            Resultados del análisis
        """
        if 'analytics' not in self.services:
            return None

        try:
            service = self.services['analytics']
            return service.analyze()
        except Exception as e:
            logger.error(f"Error analizando datos: {e}")
            return None

    def detect_anomalies(self, data=None) -> Optional[Dict[str, Any]]:
        """
        Detecta anomalías en datos.

        Args:
            data: Datos a analizar (si no hay cargados)

        Returns:
            Anomalías detectadas
        """
        if 'analytics' not in self.services:
            return None

        try:
            service = self.services['analytics']
            current_data = data or service.current_df

            if current_data is None:
                logger.error("No hay datos cargados")
                return None

            return service.anomaly_detector.detect_anomalies(current_data)
        except Exception as e:
            logger.error(f"Error detectando anomalías: {e}")
            return None

    def train_ml_model(self, model_type: str = 'classifier', **kwargs) -> Optional[Dict[str, Any]]:
        """
        Entrena modelo ML.

        Args:
            model_type: 'classifier' o 'regressor'
            **kwargs: X, y, name, etc.

        Returns:
            Métricas del modelo
        """
        if 'analytics' not in self.services:
            return None

        try:
            service = self.services['analytics']
            ml = service.ml_models

            if model_type == 'classifier':
                return ml.train_classifier(**kwargs)
            elif model_type == 'regressor':
                return ml.train_regressor(**kwargs)
            else:
                logger.error(f"Tipo de modelo no soportado: {model_type}")
                return None
        except Exception as e:
            logger.error(f"Error entrenando modelo: {e}")
            return None

    # ========== PLUGIN MANAGER METHODS ==========

    def get_plugin(self, plugin_name: str) -> Optional[Any]:
        """
        Obtiene plugin cargado.

        Args:
            plugin_name: Nombre del plugin

        Returns:
            Instancia del plugin
        """
        if 'plugins' not in self.services:
            return None

        try:
            manager = self.services['plugins']
            return manager.registry.get_plugin(plugin_name)
        except Exception as e:
            logger.error(f"Error obteniendo plugin: {e}")
            return None

    def execute_plugin(self, plugin_name: str, *args, **kwargs) -> Optional[Any]:
        """
        Ejecuta plugin.

        Args:
            plugin_name: Nombre del plugin
            *args, **kwargs: Argumentos para el plugin

        Returns:
            Resultado de ejecución
        """
        if 'plugins' not in self.services:
            logger.error("Plugin Manager no disponible")
            return None

        try:
            manager = self.services['plugins']
            return manager.execute_plugin(plugin_name, *args, **kwargs)
        except Exception as e:
            logger.error(f"Error ejecutando plugin: {e}")
            return None

    def list_plugins(self) -> Optional[Dict[str, Any]]:
        """Lista todos los plugins cargados."""
        if 'plugins' not in self.services:
            return None

        try:
            manager = self.services['plugins']
            return manager.registry.list_plugins()
        except Exception as e:
            logger.error(f"Error listando plugins: {e}")
            return None

    def load_plugin(self, plugin_name: str) -> Optional[Any]:
        """Carga un plugin."""
        if 'plugins' not in self.services:
            return None

        try:
            manager = self.services['plugins']
            return manager.registry.load_plugin(plugin_name)
        except Exception as e:
            logger.error(f"Error cargando plugin: {e}")
            return None

    # ========== SPECIALIZED AGENTS METHODS ==========

    def get_agent(self, agent_name: str) -> Optional[Any]:
        """
        Obtiene agente especializado.

        Args:
            agent_name: Nombre del agente

        Returns:
            Instancia del agente
        """
        if 'agents' not in self.services:
            logger.error("Specialized Agents no disponibles")
            return None

        try:
            agents_service = self.services['agents']
            return agents_service['get'](agent_name)
        except Exception as e:
            logger.error(f"Error obteniendo agente: {e}")
            return None

    def execute_agent(self, agent_name: str, action: str, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Ejecuta acción en agente especializado.

        Args:
            agent_name: Nombre del agente
            action: Acción a ejecutar
            **kwargs: Parámetros de la acción

        Returns:
            Resultado de la acción
        """
        agent = self.get_agent(agent_name)
        if not agent:
            return None

        try:
            return agent.execute(action, **kwargs)
        except Exception as e:
            logger.error(f"Error ejecutando agente: {e}")
            return None

    def list_agents(self) -> Optional[List[str]]:
        """Lista agentes disponibles."""
        if 'agents' not in self.services:
            return None

        try:
            agents_service = self.services['agents']
            return agents_service['list']()
        except Exception as e:
            logger.error(f"Error listando agentes: {e}")
            return None

    # ========== GENERAL METHODS ==========

    def get_service_status(self) -> Dict[str, Any]:
        """Retorna estado de todos los servicios."""
        status = {
            'timestamp': datetime.now().isoformat(),
            'services': {}
        }

        for service_name in self.services:
            try:
                service = self.services[service_name]
                if hasattr(service, 'get_status'):
                    status['services'][service_name] = service.get_status()
                else:
                    status['services'][service_name] = {'status': 'available'}
            except Exception as e:
                status['services'][service_name] = {'error': str(e)}

        return status

    def get_available_services(self) -> List[str]:
        """Lista servicios disponibles."""
        return list(self.services.keys())


# Instancia global
service_integration = ServiceIntegration()


def get_integration() -> ServiceIntegration:
    """Obtiene instancia global de integración."""
    return service_integration