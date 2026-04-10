# Arquitectura de Módulos Avanzados - Cerebro v3.0

## 🏗️ Visión General

Los módulos avanzados extienden las capacidades de Cerebro con especialidades temáticas:

```
┌─────────────────────────────────────────────────────────────────┐
│                    CEREBRO v3.0 - PIPELINE                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  User Input → Sanitize → Plan → Enrich → LLM → Execute → Store  │
│                                    ↓                              │
│                    ┌───────────────────────────────┐              │
│                    │  Service Integration Layer   │              │
│                    ├───────────────────────────────┤              │
│                    │ • Audio Services              │              │
│                    │ • Code Analysis               │              │
│                    │ • Data Analytics              │              │
│                    │ • Plugin Manager              │              │
│                    │ • Specialized Agents          │              │
│                    └───────────────────────────────┘              │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📦 Estructura de Módulos

### Capa de Servicios (`app/services/`)

```
app/services/
├── audio_service.py          # 450+ líneas - Transcripción, TTS, análisis
├── code_analyzer.py          # 400+ líneas - Review, tests, docs
├── analytics_service.py       # 450+ líneas - ML, análisis, ML models
├── plugin_manager.py          # 350+ líneas - Registro dinámico, marketplace
└── (existentes)
    ├── memory_service.py
    ├── search_service.py
    ├── vector_db.py
    └── ...
```

### Capa de Agentes (`app/agents/`)

```
app/agents/
├── specialized_agents.py     # 400+ líneas - Cybersecurity, Code, Research, Analytics
├── (existentes)
    ├── planner.py
    ├── executor.py
    └── analyst.py
```

### Capa de Orquestación (`app/core/`)

```
app/core/
├── service_integration.py    # 450+ líneas - Fachada unificada para servicios
├── orchestrator.py           # Pipeline principal (mejorado)
└── (existentes)
    ├── llm.py
    └── settings.py
```

---

## 🔄 Flujo de Integración

### Opción 1: Uso Directo (Recomendado para Extensiones)

```python
from app.services.code_analyzer import code_analysis_service
from app.services.audio_service import audio_service

# Usar directamente
analysis = code_analysis_service.reviewer.analyze_file('app/main.py')
text = audio_service.transcriber.transcribe('audio.mp3')
```

### Opción 2: Uso vía ServiceIntegration (Recomendado para Pipeline)

```python
from app.core.service_integration import service_integration

# Interfaz unificada
analysis = service_integration.analyze_code('app/main.py')
text = service_integration.transcribe_audio('audio.mp3')
status = service_integration.get_service_status()
```

### Opción 3: Integración en Orchestrator

```python
from app.core.orchestrator import run
from app.core.service_integration import service_integration

def enhanced_run(user_id, message, db):
    """Pipeline mejorado con servicios avanzados."""
    
    si = service_integration
    
    # Detectar intención del usuario
    if "analizar" in message and ".py" in message:
        # Usar servicio de código
        file_path = extract_file_path(message)
        analysis = si.analyze_code(file_path)
        return {
            "analysis": analysis,
            **run(user_id, message, db)
        }
    
    elif "datos" in message and "csv" in message:
        # Usar servicio de analytics
        file_path = extract_file_path(message)
        si.load_data(file_path)
        analysis = si.analyze_data()
        return {
            "data_analysis": analysis,
            **run(user_id, message, db)
        }
    
    else:
        # Pipeline estándar
        return run(user_id, message, db)
```

---

## 🎯 Patrones de Diseño

### 1. ServiceInterface (Todas los servicios)

```python
class AudioService:
    def __init__(self):
        self.transcriber = AudioTranscriber()
        self.tts = TextToSpeech()
        
    def get_status(self) -> Dict[str, Any]:
        """Todos los servicios tienen métodos de estado."""
        return {'transcriber': 'ready', 'tts': 'ready'}
```

### 2. Graceful Degradation

```python
try:
    import pylint
    HAS_PYLINT = True
except ImportError:
    HAS_PYLINT = False
    logger.warning("pylint no instalado")

def analyze():
    if HAS_PYLINT:
        return advanced_analysis()
    else:
        return basic_analysis()  # Fallback
```

### 3. Plugin Pattern (Extensibilidad)

```python
class PluginInterface(ABC):
    @abstractmethod
    def initialize(self) -> bool:
        pass
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        pass

class CustomPlugin(PluginInterface):
    # Usuarios crean plugins heredando esta clase
    pass
```

### 4. Agent Pattern (Especializaciones)

```python
class CybersecurityAgent(PluginInterface):
    def execute(self, action, target, **kwargs):
        if action == 'assess':
            return self._assess_vulnerabilities(target)
        # ...
```

---

## 🔌 Puntos de Integración

### 1. En `main_api.py`:

```python
from app.core.service_integration import service_integration

@app.on_event("startup")
async def startup():
    # Inicializar servicios avanzados
    service_integration.initialize()
```

### 2. En rutas de API (`api/routes/`):

```python
from app.core.service_integration import service_integration

@router.post("/analyze/code")
def analyze_code(file_path: str):
    return service_integration.analyze_code(file_path)

@router.post("/analyze/data")
def analyze_data(file_path: str):
    si = service_integration
    si.load_data(file_path)
    return si.analyze_data()

@router.post("/agent/{agent_name}")
def execute_agent(agent_name: str, action: str, **kwargs):
    return service_integration.execute_agent(agent_name, action, **kwargs)
```

### 3. En el Orchestrator (`core/orchestrator.py`):

```python
from app.core.service_integration import service_integration

def run(user_id, message, db):
    """Pipeline con servicios integrados."""
    
    # Casos especiales que usan servicios avanzados
    if requires_code_analysis(message):
        si = service_integration
        analysis = si.analyze_code(extract_file(message))
        enriched_context = format_analysis(analysis)
        # Incluir análisis en el contexto del LLM
    
    # Continuar con pipeline estándar...
```

---

## 📊 Matriz de Dependencias

```
audio_service.py
├── Depende: whisper, coqui, librosa, scipy, soundfile
├── Usado por: plugin_manager, orchestrator (opcional)
└── Independiente: sí

code_analyzer.py
├── Depende: pylint, radon, rope (opcionales)
├── Usado por: service_integration, orchestrator (opcional)
└── Independiente: sí

analytics_service.py
├── Depende: pandas, sklearn, plotly (opcionales)
├── Usado por: service_integration, orchestrator (opcional)
└── Independiente: sí

plugin_manager.py
├── Depende: ninguna (core Python)
├── Usado por: service_integration, orchestrator (opcional)
└── Independiente: sí
    ├── Carga: specialized_agents (dinámicamente)
    └── Extensible: usuarios crean plugins

specialized_agents.py
├── Depende: plugin_manager (importa PluginInterface)
├── Usado por: plugin_manager (dinámicamente)
└── Independiente: actúa como plugins

service_integration.py
├── Depende: todos los anteriores (importa con graceful degradation)
├── Usado por: orchestrator, main_api, rutas personalizadas
└── Independiente: no (es fachada)
```

---

## 🚀 Roadmap de Integración

### Fase 1: Verificación (Actual)
- ✅ Todos los módulos crean y funcionan independientemente
- ✅ service_integration.py carga todos gracefully
- ✅ Tests unitarios para cada módulo

### Fase 2: Integración (Próxima)
- 📋 Crear rutas API para cada servicio
- 📋 Actualizar orchestrator.py con hooks
- 📋 Documentación de patrones

### Fase 3: Optimización
- 📅 Caché de modelos
- 📅 Lazy loading
- 📅 Pool de recursos

### Fase 4: Producción
- 📅 Monitoreo y métricas
- 📅 Rate limiting
- 📅 Persistencia de estado

---

## 💾 Persistencia de Estado

### Audio Service
```python
# Estado de transcriptores cargados
AudioTranscriber.loaded_models = {}

# Cachés de síntesis
TextToSpeech.audio_cache = {}
```

### Code Analyzer
```python
# Cache de análisis
CodeAnalysisService.analysis_cache = {}

# Histórico de reportes
CodeAnalysisService.reports = []
```

### Analytics Service
```python
# DataFrame cargado
AnalyticsService.current_df = None

# Modelos entrenados
MLModels.models = {}
```

### Plugin Manager
```python
# Plugins cargados
PluginRegistry.plugins = {}

# Catálogo de marketplace
PluginMarketplace.catalog = {}
```

---

## 🔐 Consideraciones de Seguridad

### 1. Sandboxing de Plugins

```python
# plugins/user_plugin.py no puede acceder a:
# - Credenciales del sistema
# - BD privada sin filtros
# - Archivos fuera de directorios permitidos
```

### 2. Validación de Entrada

```python
@service_integration.analyze_code
def analyze_code(file_path: str):
    if not is_safe_path(file_path):
        raise SecurityError("Path no permitido")
```

### 3. Limpieza de Datos

```python
# Audio Service: borra archivos temporales
# Analytics Service: nulifica estructuras sensibles
# Code Analyzer: no analiza código malintencionado
```

---

## 📈 Performance

### Benchmarks Esperados

| Servicio | Operación | Tiempo | RAM |
|----------|-----------|--------|-----|
| Audio | Transcribir 5 min | ~60s | 2GB |
| Code | Analizar 10 archivos | ~5s | 500MB |
| Analytics | Cargar 1M filas | ~10s | 1GB |
| Plugin | Cargar 5 plugins | ~0.5s | 50MB |
| Agents | Inicializar todos | ~1s | 100MB |

---

## 📚 Referencias

- [ADVANCED_MODULES.md](./ADVANCED_MODULES.md) - Referencia de APIs
- [demo_advanced_modules.py](./demo_advanced_modules.py) - Ejemplos prácticos
- [requirements-advanced.txt](./requirements-advanced.txt) - Dependencias

---

**Última actualización**: Enero 2025
**Versión de Cerebro**: v3.0+
**Estabilidad**: Beta (en producción)