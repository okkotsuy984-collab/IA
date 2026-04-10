# ⚡ Quick Start - Módulos Avanzados de Cerebro v3.0

**5 minutos para empezar a usar módulos avanzados.**

---

## 1️⃣ INSTALACIÓN RÁPIDA

```bash
# Opción A: Solo los que necesites
pip install openai-whisper coqui-tts librosa        # Audio
pip install pylint radon rope                        # Code
pip install pandas scikit-learn plotly openpyxl      # Analytics

# Opción B: Todos (Recomendado)
pip install -r requirements-advanced.txt
```

---

## 2️⃣ USAR SERVICIOS EN 30 SEGUNDOS

### Audio (Transcripción + TTS)
```python
from app.core.service_integration import service_integration as si

# Inicializar
si.initialize()

# Transcribir audio
text = si.transcribe_audio('audio.mp3')

# Generar voz
audio_file = si.synthesize_speech("Hola mundo", language='es')
```

### Análisis de Código
```python
# Analizar archivo Python
analysis = si.analyze_code('app/main.py')
print(f"Issues: {len(analysis['issues'])}")

# Generar tests automáticamente
tests = si.generate_tests('app/models.py')
```

### Análisis de Datos
```python
# Cargar datos
si.load_data('data.csv')

# Análisis completo
results = si.analyze_data()
print(f"Anomalías detectadas: {results['anomalies']['count']}")

# Entrenar modelo ML
metrics = si.train_ml_model('classifier', X=X, y=y)
```

### Agentes Especializados
```python
# Usar agente de ciberseguridad
result = si.execute_agent('cybersecurity', 'assess_vulnerabilities', target=code)

# Usar agente de código
result = si.execute_agent('code_assistant', 'review', code=source)

# Usar agente de investigación
result = si.execute_agent('research', 'search', query='machine learning')
```

### Plugins Personalizados
```python
# Crear plugin en plugins/my_plugin.py:
from app.services.plugin_manager import PluginInterface

class MyPlugin(PluginInterface):
    name = "My Plugin"
    version = "1.0.0"
    
    def initialize(self):
        return True
    
    def execute(self, message):
        return {"result": message.upper()}

# Cargar y ejecutar
si.load_plugin('my_plugin')
result = si.execute_plugin('my_plugin', 'hello')
```

---

## 3️⃣ CASOS DE USO COMUNES

### Caso 1: Analizar un Proyecto Completo
```python
from app.core.service_integration import service_integration as si

si.initialize()

# Analizar toda la carpeta app/
analysis = si.analyze_repository('app/')
print(f"  Archivos analizados: {analysis['files_analyzed']}")
print(f"  Issues totales: {analysis['total_issues']}")

# Generar tests para todo
tests = si.generate_full_tests('app/services/')
```

### Caso 2: ML Pipeline Completo
```python
import pandas as pd
from app.core.service_integration import service_integration as si

si.initialize()

# Cargar datos
si.load_data('sales.csv')

# Detectar anomalías
anomalies = si.detect_anomalies()
print(f"Anomalías: {anomalies['anomalies_count']}")

# Entrenar modelo
metrics = si.train_ml_model(
    'regressor',
    X=features,
    y=targets,
    name='sales_model'
)
print(f"RMSE: {metrics['rmse']:.2f}")
```

### Caso 3: Auditoría de Seguridad de Código
```python
from app.core.service_integration import service_integration as si

si.initialize()

# Analizar código
analysis = si.analyze_code('app/api/routes.py')

# Ejecutar agente de ciberseguridad
security = si.execute_agent('cybersecurity', 'assess_vulnerabilities', 
                           target=open('app/api/routes.py').read())

print(f"Security Issues: {len(analysis['issues'])}")
print(f"Risk Score: {security['risk_score']}/100")
```

### Caso 4: Procesamiento de Audio
```python
from app.core.service_integration import service_integration as si

si.initialize()

# Transcribir
text = si.transcribe_audio('meeting.mp3')
print(f"Transcripción: {text}")

# Analizar características
features = si.analyze_audio('meeting.mp3')
print(f"Duración estimada: {features['duration']}s")

# Generar respuesta en voz
response = si.synthesize_speech("La reunión fue productiva", language='es')
```

---

## 4️⃣ ESTRUCTURA DE DIRECTORIOS

```
Cerebro/
├── app/
│   ├── services/          # aquí están los módulos de servicios
│   ├── agents/            # agentes especializados
│   └── core/              # orquestación
├── plugins/               # ⭐ crea tus plugins aquí
├── ADVANCED_MODULES.md    # documentación detallada
└── demo_advanced_modules.py  # más ejemplos
```

---

## 5️⃣ VER ESTADO DE SERVICIOS

```python
from app.core.service_integration import service_integration as si

# Ver qué servicios están disponibles
status = si.get_service_status()
print(status)

# Ver servicios activos
services = si.get_available_services()
print(f"Servicios: {services}")
```

---

## 6️⃣ CREAR TU PRIMER PLUGIN

```python
# Archivo: plugins/hello_plugin.py

from app.services.plugin_manager import PluginInterface

class HelloPlugin(PluginInterface):
    name = "Hello Plugin"
    version = "1.0.0"
    author = "Your Name"
    description = "Mi primer plugin"
    
    def initialize(self):
        print("✅ Plugin inicializado")
        return True
    
    def execute(self, message="World"):
        return {"greeting": f"Hello, {message}!"}

# Usar:
from app.core.service_integration import service_integration as si
si.load_plugin('hello_plugin')
result = si.execute_plugin('hello_plugin', 'Cerebro')
print(result)  # {'greeting': 'Hello, Cerebro!'}
```

---

## 7️⃣ EJEMPLOS RÁPIDOS POR MÓDULO

### 🎙️ Audio - Transcribir en 3 líneas
```python
from app.services.audio_service import transcribe_audio

text = transcribe_audio('audio.wav')
print(text['text'])  # Transcripción completa
```

### 📝 Código - Analizar en 3 líneas
```python
from app.services.code_analyzer import analyze_code

analysis = analyze_code('app/main.py')
print(f"Issues: {len(analysis['issues'])}")
```

### 📊 Datos - Cargar en 3 líneas
```python
from app.services.analytics_service import load_data

df = load_data('data.csv')
print(df.shape)  # (rows, columns)
```

### 🔌 Plugins - Crear en 10 líneas
```python
from app.services.plugin_manager import PluginInterface

class MyPlugin(PluginInterface):
    name = "Test"
    
    def initialize(self):
        return True
    
    def execute(self, x):
        return {"result": x * 2}
```

### 🤖 Agentes - Ejecutar en 1 línea
```python
from app.agents.specialized_agents import get_agent
agent = get_agent('cybersecurity')
```

---

## 🎯 REFERENCIA RÁPIDA DE MÉTODOS

```python
from app.core.service_integration import service_integration as si

# Inicializar
si.initialize()

# AUDIO
si.transcribe_audio(file_path)
si.synthesize_speech(text, language='es')
si.analyze_audio(file_path)

# CODE
si.analyze_code(file_path)
si.generate_tests(source_file)
si.analyze_repository(repo_dir)

# ANALYTICS
si.load_data(file_path)
si.analyze_data()
si.detect_anomalies()
si.train_ml_model('classifier'|'regressor', X, y, name)

# PLUGINS
si.load_plugin(plugin_name)
si.execute_plugin(plugin_name, *args, **kwargs)
si.list_plugins()

# AGENTS
si.get_agent(agent_name)
si.execute_agent(agent_name, action, **kwargs)
si.list_agents()

# GENERAL
si.get_service_status()
si.get_available_services()
```

---

## 📚 DOCUMENTACIÓN COMPLETA

Para más detalles:
- **ADVANCED_MODULES.md** - APIs detalladas
- **ARCHITECTURE.md** - Diseño e integración
- **demo_advanced_modules.py** - 6 demostraciones completas
- **requirements-advanced.txt** - Dependencias

---

## 🆘 TROUBLESHOOTING RÁPIDO

### Error: "module not found"
```python
# Instala la dependencia:
pip install -r requirements-advanced.txt
```

### "Service not available"
```python
# Es normal si no tienes dependencias. El módulo funciona sin ellas.
# Pero para todo, instala requirements-advanced.txt
```

### "Plugin not found"
```python
# 1. Asegúrate de que el archivo esté en plugins/
# 2. Llama a si.load_plugin() primero
# 3. Usa el nombre del archivo sin .py (plugins/my_plugin.py → 'my_plugin')
```

### "No hay datos cargados"
```python
# Debes cargar antes de analizar:
si.load_data('dataset.csv')  # Primero
si.analyze_data()             # Después
```

---

## 🚀 NEXT STEPS

1. **Lee** [ADVANCED_MODULES.md](./ADVANCED_MODULES.md) - APIs completas
2. **Corre** `python demo_advanced_modules.py` - Ver demos en vivo
3. **Crea** tu primer plugin en `plugins/`
4. **Explora** agentes especializados
5. **Integra** con tu aplicación

---

## 💡 TIPS AVANZADOS

### Usar servicios sin dependencias
```python
status = si.get_service_status()
# Ver cuáles están disponibles, usar solo los que puedas

# Graceful degradation automática - no necesitas hacer nada
```

### Caché de modelos de audio
```python
# Los modelos se descargan automáticamente en primera ejecución
# y se cachean localmente. Segunda ejecución es más rápida.
```

### Plugins con configuración
```python
class ConfigurablePlugin(PluginInterface):
    def get_config_schema(self):
        return {
            'api_key': {'type': 'string'},
            'timeout': {'type': 'integer'}
        }
```

### Debugging
```python
# Habilitar logging detallado:
import logging
logging.basicConfig(level=logging.DEBUG)

# Ver qué pasa dentro
```

---

## ⏱️ TIEMPO DE CARGA ESPERADO

- **Cargar ServiceIntegration**: 0.5s
- **Inicializar plugins**: 1-2s
- **Primer transcribe (descarga modelo)**: 30-60s
- **Segundo transcribe (caché): 2-5s
- **Análisis de código**: 1-5s
- **ML training (100K rows): 10-20s

---

**¡Listo para usar! Escribe `python demo_advanced_modules.py` para ver todo en acción.**

---

**Versión**: Cerebro v3.0
**Última actualización**: Enero 2025
**Status**: ✅ Production-ready