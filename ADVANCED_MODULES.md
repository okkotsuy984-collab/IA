# 🚀 Cerebro v3.0 - Módulos Avanzados

Documentación de los nuevos módulos especializados agregados a Cerebro v3.0.

## 📦 Servicios Implementados

### 1. 🎙️ Audio & Voz (`app/services/audio_service.py`)

**Estado**: ✅ Completamente implementado

Procesamiento completo de audio y voz con modelos locales:

#### Capacidades:
- **AudioTranscriber**: Transcripción de audio (Whisper)
  - Soporta 99 idiomas
  - Modelos: tiny, small, base, medium, large
  - Auto-detección de idioma

- **TextToSpeech**: Síntesis de voz natural (Coqui TTS)
  - Generación de audio WAV
  - Fallback a inglés si es necesario
  - Multi-idioma

- **VoiceCommandRecognizer**: Reconocimiento de comandos por voz
  - Patrones regex customizables
  - Registro dinámico de comandos
  - Reconocimiento trigger-based

- **AudioAnalyzer**: Análisis de características de audio
  - MFCC (Mel-Frequency Cepstral Coefficients)
  - Espectro de potencia
  - Zero-crossing rate
  - Detección de silencio

#### Ejemplo de uso:
```python
from app.services.audio_service import transcribe_audio, speak
from app.core.service_integration import service_integration

# Transcribir audio
result = transcribe_audio('meeting.mp3')
print(result['text'])

# Generar voz
audio_file = speak("Hola, bienvenido a Cerebro", language='es')

# Usar integradores
si = service_integration
result = si.transcribe_audio('video.mp4')
features = si.analyze_audio('audio.wav')
```

#### Dependencias:
- `openai-whisper` - Transcripción
- `coqui-tts` - Síntesis de voz
- `librosa` - Análisis de audio
- `scipy` - Procesamiento de señales
- `soundfile` - Manejo de archivos WAV

---

### 2. 📝 Análisis de Código (`app/services/code_analyzer.py`)

**Estado**: ✅ Completamente implementado

Análisis avanzado de código Python con IA:

#### Capacidades:
- **CodeReviewer**: Revisión automática de código
  - Detección de vulnerabilidades de seguridad
  - Análisis de complejidad ciclomática
  - Reglas personalizables
  - Detección de credenciales hardcodeadas

- **TestGenerator**: Generación automática de tests
  - Templates pytest
  - Generación de test fixtures
  - Coverage reporting

- **DocumentationGenerator**: Generación automática de docstrings
  - Formato Google/NumPy
  - Análisis de parámetros
  - Ejemplos auto-generados

- **CodeAnalysisService**: Orquestador integrado
  - Análisis de repositorio completo
  - Generación en lote de tests
  - Reportes detallados

#### Ejemplo de uso:
```python
from app.services.code_analyzer import analyze_code, generate_tests
from app.core.service_integration import service_integration

# Analizar archivo
analysis = analyze_code('app/main.py')
print(f"Issues: {len(analysis['issues'])}")

# Generar tests
tests = generate_tests('app/models/user.py')

# Usar integrador
si = service_integration
analysis = si.analyze_code('backend/api.py')
tests = si.generate_tests('backend/utils.py')
repo_analysis = si.analyze_repository('app/')
```

#### Detecciones:
- SQL Injection, XSS, CSRF
- Inyección de comandos
- Credenciales expuestas
- Lógica insegura
- Code smells
- Complejidad ciclomática

#### Dependencias:
- `pylint` - Linting avanzado
- `radon` - Análisis de complejidad
- `rope` - Refactoring

---

### 3. 📊 Análisis de Datos (`app/services/analytics_service.py`)

**Estado**: ✅ Completamente implementado

Procesamiento ML local con datos:

#### Capacidades:
- **DataLoader**: Carga múltiples formatos
  - CSV, JSON, Parquet, Excel
  - Auto-detección de formato
  - Manejo de errores

- **DataAnalyzer**: Análisis estadístico
  - Estadísticas descriptivas
  - Análisis de correlación
  - Detección de outliers

- **FeatureEngineer**: Preparación de datos
  - Normalización (Standard/MinMax)
  - Reducción de dimensionalidad (PCA)
  - Feature scaling

- **AnomalyDetector**: Detección de anomalías
  - Isolation Forest
  - Configurable contamination ratio
  - Reportes detallados

- **MLModels**: Entrenamiento local
  - RandomForest (clasificación/regresión)
  - Métricas de performance
  - Feature importance

#### Ejemplo de uso:
```python
from app.services.analytics_service import load_data, analyze_data
from app.core.service_integration import service_integration
import pandas as pd

# Cargar datos
df = load_data('dataset.csv')

# Análisis completo
results = analyze_data()
print(f"Anomalías: {results['anomalies']}")

# Usar integrador
si = service_integration
si.load_data('sales.parquet')
analysis = si.analyze_data()
anomalies = si.detect_anomalies()

# Entrenar modelo
metrics = si.train_ml_model(
    'classifier',
    X=features,
    y=labels,
    name='sales_classifier'
)
```

#### Formatos soportados:
- CSV, JSON, Parquet, XLSX, XLS, TSV

#### Dependencias:
- `pandas` - Manipulación de datos
- `numpy` - Operaciones numéricas
- `scikit-learn` - ML y preprocesamiento
- `plotly` - Visualización

---

### 4. 🔌 Sistema de Plugins (`app/services/plugin_manager.py`)

**Estado**: ✅ Completamente implementado

Arquitectura modular para extensiones dinámicas:

#### Capacidades:
- **PluginInterface**: Base para todos los plugins
  - Metadatos estandarizados
  - Hooks de ciclo de vida
  - Validación de configuración

- **PluginRegistry**: Registro central
  - Descubrimiento automático
  - Carga/descarga dinámica
  - Sin necesidad de reinicio
  - Sistema de hooks/eventos

- **PluginManager**: Gestor integrado
  - Orquestación de plugins
  - Ejecución de plugins
  - Estado y monitoreo

- **PluginMarketplace**: Marketplace local
  - Catálogo de plugins
  - Registro persistente
  - Búsqueda de plugins

#### Estructura de Plugin:
```python
from app.services.plugin_manager import PluginInterface

class MyPlugin(PluginInterface):
    name = "My Custom Plugin"
    version = "1.0.0"
    author = "Your Name"
    description = "My plugin description"
    
    def initialize(self) -> bool:
        # Inicialización
        return True
    
    def execute(self, *args, **kwargs):
        # Lógica principal
        return {"result": "success"}
    
    def on_load(self):
        logger.info(f"{self.name} cargado")
    
    def on_unload(self):
        logger.info(f"{self.name} descargado")
```

#### Ejemplo de uso:
```python
from app.services.plugin_manager import plugin_manager
from app.core.service_integration import service_integration

# Inicializar sistema
plugin_manager.initialize()

# Ejecutar plugin
result = plugin_manager.execute_plugin('my_plugin', arg1, arg2)

# Usar integrador
si = service_integration
si.initialize()
plugins = si.list_plugins()
result = si.execute_plugin('security_audit', target='app/')
```

#### Directorio de plugins:
```
plugins/
├── my_plugin.py
├── security_checker/
│   ├── __init__.py
│   └── scanner.py
└── marketplace/
    └── catalog.json
```

---

### 5. 🤖 Agentes Especializados (`app/agents/specialized_agents.py`)

**Estado**: ✅ Completamente implementado

Agentes temáticos que amplían capacidades:

#### Agentes disponibles:

##### 🔒 CybersecurityAgent
- Análisis de vulnerabilidades
- Evaluación de riesgos
- Recomendaciones de seguridad
- Reportes de pentesting

```python
agent = get_agent('cybersecurity')
result = agent.execute('assess_vulnerabilities', code_snippet)
```

##### 💻 CodeAssistantAgent
- Revisión de código
- Sugerencias de refactoring
- Detección de code smells
- Ayuda en debugging

```python
agent = get_agent('code_assistant')
result = agent.execute('review', source_code)
```

##### 🔍 ResearchAgent
- Búsqueda inteligente
- Síntesis de información
- Fact-checking
- Generación de reportes

```python
agent = get_agent('research')
result = agent.execute('search', 'machine learning')
```

##### 📊 DataAnalystAgent
- Análisis exploratorio
- Modelado automático
- Detección de patrones
- Predicciones

```python
agent = get_agent('data_analyst')
result = agent.execute('explore', dataframe)
```

#### Ejemplo de uso:
```python
from app.agents.specialized_agents import get_agent, list_agents
from app.core.service_integration import service_integration

# Listar agentes
available = list_agents()

# Obtener agente
agent = get_agent('cybersecurity')
if agent:
    findings = agent.execute('assess_vulnerabilities', code)

# Usar integrador
si = service_integration
agents = si.list_agents()
result = si.execute_agent('code_assistant', 'review', code=source)
```

---

## 🔗 Integración con Pipeline Principal

Todos los servicios se integran automáticamente a través de `service_integration.py`:

```python
from app.core.service_integration import service_integration

# Inicializar
service_integration.initialize()

# Ver estado
status = service_integration.get_service_status()

# Servicios disponibles
available = service_integration.get_available_services()
```

### En el Orchestrator:
```python
from app.core.service_integration import service_integration

# Dentro del pipeline principal
si = service_integration

# Ejemplo: Análisis de código en respuesta
if "analizar código" in user_message:
    analysis = si.analyze_code(file_path)
    response += f"\n{analysis}"

# Ejemplo: Procesamiento de datos
if "analizar datos" in user_message:
    si.load_data(data_file)
    data_analysis = si.analyze_data()
    response += f"\n{data_analysis}"
```

---

## 📋 Matriz de Características

| Servicio | Lenguaje | Dependencias | Status | Version |
|----------|----------|-------------|--------|---------|
| Audio | Python | whisper, tts, librosa | ✅ | 0.1.0 |
| Code Analyzer | Python | pylint, radon | ✅ | 0.1.0 |
| Analytics | Python | pandas, sklearn | ✅ | 0.1.0 |
| Plugin Manager | Python | - | ✅ | 0.1.0 |
| Specialized Agents | Python | ollama | ✅ | 0.2.0 |

---

## 🛠️ Instalación de Dependencias

### Audio & Voz:
```bash
pip install openai-whisper coqui-tts librosa scipy soundfile
```

### Análisis de Código:
```bash
pip install pylint radon rope
```

### Análisis de Datos:
```bash
pip install pandas numpy scikit-learn plotly openpyxl
```

### Todos los servicios:
```bash
pip install -r requirements-advanced.txt
```

---

## 🚀 Próximos Pasos

### Fases de expansión:

**Fase 4** (Presente): ✅ COMPLETADO
- ✅ Audio/Voz local
- ✅ Análisis de código
- ✅ Análisis de datos
- ✅ Sistema de plugins
- ✅ Agentes especializados

**Fase 5** (Próxima):
- 🔄 Interfaces web avanzadas
- 🔄 Dashboard unificado
- 🔄 API REST para servicios
- 🔄 Websockets en tiempo real

**Fase 6** (Futuro):
- 📅 Aprendizaje continuo
- 📅 Personalización por usuario
- 📅 Multi-idioma completo
- 📅 Exportación de modelos

---

## 📞 Soporte

Para reportar issues o sugerencias sobre los módulos avanzados:
- 📧 Email: support@cerebro-ai.local
- 🐛 GitHub: github.com/cerebro-ai/issues
- 💬 Discord: discord.gg/cerebro-ai

---

## 📄 Licencia

Todos los módulos están bajo licencia MIT.
Requieren Cerebro v3.0+ para funcionar.

**Última actualización**: Enero 2025