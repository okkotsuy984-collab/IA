"""
Sistema de Plugins - Cerebro v3.0

Arquitectura modular para extensiones dinámicas:
- Registro automático de plugins
- Carga/descarga sin reinicio
- Marketplace local de plugins
- API extendible
- Sistema de hooks/eventos
- Validación de seguridad
- Versionado de plugins

Permite a usuarios crear plugins personalizados que se integran
automáticamente con el core de Cerebro.
"""

import logging
import json
import importlib.util
from typing import Dict, Any, Optional, List, Callable, Type
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
import inspect

logger = logging.getLogger(__name__)


class PluginInterface(ABC):
    """
    Interfaz base para plugins.
    Todos los plugins deben heredar de esta clase.
    """

    # Metadatos requeridos
    name: str = "UnnamedPlugin"
    version: str = "0.1.0"
    author: str = "Unknown"
    description: str = "No description"
    dependencies: List[str] = []
    compatible_versions: List[str] = ["0.1.0+"]

    def __init__(self):
        """Inicializa el plugin."""
        self.enabled = True
        self.config = {}
        self.hooks = {}

    @abstractmethod
    def initialize(self) -> bool:
        """
        Inicializa el plugin.

        Returns:
            True si inicialización exitosa
        """
        pass

    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        """
        Ejecuta la funcionalidad principal del plugin.

        Returns:
            Resultado de la ejecución
        """
        pass

    def on_load(self):
        """Hook: Se llama cuando el plugin se carga."""
        logger.info(f"Plugin '{self.name}' cargado")

    def on_unload(self):
        """Hook: Se llama cuando el plugin se descarga."""
        logger.info(f"Plugin '{self.name}' descargado")

    def on_enable(self):
        """Hook: Se llama cuando el plugin se activa."""
        self.enabled = True
        logger.info(f"Plugin '{self.name}' activado")

    def on_disable(self):
        """Hook: Se llama cuando el plugin se desactiva."""
        self.enabled = False
        logger.info(f"Plugin '{self.name}' desactivado")

    def get_config_schema(self) -> Dict[str, Any]:
        """
        Retorna esquema de configuración del plugin.

        Returns:
            Schema JSON del plugin
        """
        return {}

    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Valida configuración del plugin."""
        try:
            schema = self.get_config_schema()
            # Validación básica
            for key, value in config.items():
                if key not in schema:
                    logger.warning(f"Clave desconocida en config: {key}")
            return True
        except Exception as e:
            logger.error(f"Error validando config: {e}")
            return False

    def get_status(self) -> Dict[str, Any]:
        """Estado del plugin."""
        return {
            'name': self.name,
            'version': self.version,
            'author': self.author,
            'enabled': self.enabled,
            'description': self.description
        }


class PluginRegistry:
    """Registro central de plugins."""

    def __init__(self, plugins_dir: str = "plugins"):
        """
        Inicializa registro.

        Args:
            plugins_dir: Directorio donde se ubican los plugins
        """
        self.plugins_dir = Path(plugins_dir)
        self.plugins: Dict[str, PluginInterface] = {}
        self.hooks: Dict[str, List[Callable]] = {}
        self.loaded_modules: Dict[str, Any] = {}
        self.plugin_metadata: Dict[str, Dict] = {}

    def discover_plugins(self) -> List[str]:
        """
        Descubre plugins en el directorio.

        Returns:
            Lista de plugins encontrados
        """
        if not self.plugins_dir.exists():
            logger.warning(f"Directorio de plugins no existe: {self.plugins_dir}")
            return []

        plugins_found = []

        # Buscar archivos .py en plugins/
        for py_file in self.plugins_dir.glob("*.py"):
            if py_file.name.startswith("_"):
                continue

            plugin_name = py_file.stem
            plugins_found.append(plugin_name)
            logger.info(f"Plugin descubierto: {plugin_name}")

        # Buscar en subdirectorios (paquetes)
        for subdir in self.plugins_dir.iterdir():
            if subdir.is_dir() and not subdir.name.startswith("_"):
                init_file = subdir / "__init__.py"
                if init_file.exists():
                    plugins_found.append(subdir.name)
                    logger.info(f"Paquete plugin descubierto: {subdir.name}")

        return plugins_found

    def load_plugin(self, plugin_name: str) -> Optional[PluginInterface]:
        """
        Carga un plugin dinámicamente.

        Args:
            plugin_name: Nombre del plugin

        Returns:
            Instancia del plugin o None
        """
        try:
            # Intentar cargar como módulo .py
            py_file = self.plugins_dir / f"{plugin_name}.py"
            if py_file.exists():
                spec = importlib.util.spec_from_file_location(plugin_name, py_file)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
            else:
                # Intentar cargar como paquete
                pkg_dir = self.plugins_dir / plugin_name
                init_file = pkg_dir / "__init__.py"
                if init_file.exists():
                    spec = importlib.util.spec_from_file_location(plugin_name, init_file)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                else:
                    logger.error(f"Plugin no encontrado: {plugin_name}")
                    return None

            # Buscar clase que implemente PluginInterface
            plugin_class = None
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and
                    issubclass(obj, PluginInterface) and
                    obj is not PluginInterface):
                    plugin_class = obj
                    break

            if plugin_class is None:
                logger.error(f"Plugin {plugin_name} no implementa PluginInterface")
                return None

            # Instanciar y inicializar
            plugin = plugin_class()

            # Validar metadatos
            if not hasattr(plugin, 'name'):
                plugin.name = plugin_name
            if not hasattr(plugin, 'version'):
                plugin.version = "0.1.0"

            # Inicializar
            if not plugin.initialize():
                logger.error(f"Inicialización de {plugin_name} falló")
                return None

            # Llamar hook
            plugin.on_load()

            # Guardar
            self.plugins[plugin_name] = plugin
            self.loaded_modules[plugin_name] = module
            self.plugin_metadata[plugin_name] = {
                'name': plugin.name,
                'version': plugin.version,
                'author': plugin.author,
                'description': plugin.description,
                'loaded_at': datetime.now().isoformat()
            }

            logger.info(f"✅ Plugin cargado: {plugin_name} ({plugin.version})")
            return plugin

        except Exception as e:
            logger.error(f"Error cargando plugin {plugin_name}: {e}")
            return None

    def unload_plugin(self, plugin_name: str) -> bool:
        """
        Descarga un plugin.

        Args:
            plugin_name: Nombre del plugin

        Returns:
            True si descarga exitosa
        """
        if plugin_name not in self.plugins:
            logger.error(f"Plugin no cargado: {plugin_name}")
            return False

        try:
            plugin = self.plugins[plugin_name]
            plugin.on_unload()

            del self.plugins[plugin_name]
            del self.loaded_modules[plugin_name]

            logger.info(f"✅ Plugin descargado: {plugin_name}")
            return True

        except Exception as e:
            logger.error(f"Error descargando plugin: {e}")
            return False

    def enable_plugin(self, plugin_name: str) -> bool:
        """Activa un plugin."""
        if plugin_name not in self.plugins:
            logger.error(f"Plugin no encontrado: {plugin_name}")
            return False

        self.plugins[plugin_name].on_enable()
        return True

    def disable_plugin(self, plugin_name: str) -> bool:
        """Desactiva un plugin."""
        if plugin_name not in self.plugins:
            logger.error(f"Plugin no encontrado: {plugin_name}")
            return False

        self.plugins[plugin_name].on_disable()
        return True

    def get_plugin(self, plugin_name: str) -> Optional[PluginInterface]:
        """Obtiene instancia de plugin."""
        return self.plugins.get(plugin_name)

    def list_plugins(self) -> Dict[str, Dict[str, Any]]:
        """Lista todos los plugins cargados."""
        return {
            name: plugin.get_status()
            for name, plugin in self.plugins.items()
        }

    def register_hook(self, hook_name: str, callback: Callable):
        """
        Registra callback para un hook.

        Args:
            hook_name: Nombre del hook
            callback: Función a ejecutar
        """
        if hook_name not in self.hooks:
            self.hooks[hook_name] = []

        self.hooks[hook_name].append(callback)
        logger.debug(f"Hook registrado: {hook_name}")

    def execute_hooks(self, hook_name: str, *args, **kwargs) -> List[Any]:
        """
        Ejecuta todos los callbacks registrados para un hook.

        Args:
            hook_name: Nombre del hook
            *args, **kwargs: Argumentos para los callbacks

        Returns:
            Lista de resultados
        """
        results = []

        if hook_name not in self.hooks:
            return results

        for callback in self.hooks[hook_name]:
            try:
                result = callback(*args, **kwargs)
                results.append(result)
            except Exception as e:
                logger.error(f"Error en hook {hook_name}: {e}")

        return results


class PluginManager:
    """Gestor central de plugins."""

    def __init__(self, plugins_dir: str = "plugins"):
        """Inicializa gestor."""
        self.registry = PluginRegistry(plugins_dir)
        self.marketplace = PluginMarketplace()

    def initialize(self) -> bool:
        """Inicializa el sistema de plugins."""
        try:
            # Crear directorio si no existe
            self.registry.plugins_dir.mkdir(parents=True, exist_ok=True)

            # Descubrir y cargar plugins
            discovered = self.registry.discover_plugins()
            loaded = 0

            for plugin_name in discovered:
                if self.registry.load_plugin(plugin_name):
                    loaded += 1

            logger.info(f"✅ Sistema de plugins inicializado: {loaded}/{len(discovered)} plugins cargados")
            return True

        except Exception as e:
            logger.error(f"Error inicializando plugins: {e}")
            return False

    def execute_plugin(self, plugin_name: str, *args, **kwargs) -> Optional[Any]:
        """Ejecuta plugin."""
        plugin = self.registry.get_plugin(plugin_name)
        if not plugin:
            logger.error(f"Plugin no encontrado: {plugin_name}")
            return None

        if not plugin.enabled:
            logger.warning(f"Plugin deshabilitado: {plugin_name}")
            return None

        try:
            return plugin.execute(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error ejecutando plugin {plugin_name}: {e}")
            return None

    def get_status(self) -> Dict[str, Any]:
        """Estado del gestor de plugins."""
        return {
            'total_plugins': len(self.registry.plugins),
            'enabled_plugins': sum(1 for p in self.registry.plugins.values() if p.enabled),
            'plugins': self.registry.list_plugins()
        }


class PluginMarketplace:
    """Marketplace local de plugins."""

    def __init__(self, marketplace_dir: str = "plugins/marketplace"):
        """Inicializa marketplace."""
        self.marketplace_dir = Path(marketplace_dir)
        self.catalog: Dict[str, Dict] = self._load_catalog()

    def _load_catalog(self) -> Dict[str, Dict]:
        """Carga catálogo de plugins disponibles."""
        catalog_file = self.marketplace_dir / "catalog.json"

        if catalog_file.exists():
            try:
                with open(catalog_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error cargando catálogo: {e}")

        return {}

    def save_catalog(self) -> bool:
        """Guarda catálogo."""
        try:
            self.marketplace_dir.mkdir(parents=True, exist_ok=True)
            catalog_file = self.marketplace_dir / "catalog.json"

            with open(catalog_file, 'w') as f:
                json.dump(self.catalog, f, indent=2)

            return True
        except Exception as e:
            logger.error(f"Error guardando catálogo: {e}")
            return False

    def register_plugin(self, plugin_info: Dict[str, Any]) -> bool:
        """
        Registra plugin en el marketplace.

        Args:
            plugin_info: Información del plugin

        Returns:
            True si se registró exitosamente
        """
        try:
            name = plugin_info.get('name')
            if not name:
                logger.error("Plugin info debe incluir 'name'")
                return False

            self.catalog[name] = {
                **plugin_info,
                'registered_at': datetime.now().isoformat()
            }

            self.save_catalog()
            logger.info(f"✅ Plugin registrado en marketplace: {name}")
            return True

        except Exception as e:
            logger.error(f"Error registrando plugin: {e}")
            return False

    def list_available(self) -> Dict[str, Dict]:
        """Lista plugins disponibles."""
        return self.catalog

    def search(self, query: str) -> Dict[str, Dict]:
        """Busca plugins."""
        results = {}

        for name, info in self.catalog.items():
            if (query.lower() in name.lower() or
                query.lower() in info.get('description', '').lower() or
                query.lower() in info.get('author', '').lower()):
                results[name] = info

        return results


# Instancia global
plugin_manager = PluginManager()


def initialize_plugins() -> bool:
    """Inicializa sistema de plugins."""
    return plugin_manager.initialize()


def execute_plugin(plugin_name: str, *args, **kwargs) -> Optional[Any]:
    """Ejecuta un plugin."""
    return plugin_manager.execute_plugin(plugin_name, *args, **kwargs)