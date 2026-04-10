# 🔐 Guía de Soberanía - Cerebro v3.0

**Cerebro v3.0 es un sistema de IA 100% soberano, privado y autónomo.**

Todas las capacidades no dependen de servicios externos (o tienen fallbacks locales completos).

---

## 📋 Módulos Soberanos

### 1. 🔍 Búsqueda Local - SearXNG

**Propósito:** Búsqueda web sin Google, sin Facebook, sin tracking.

**Tecnología:**
- **SearXNG** - Meta-buscador privado (busca en múltiples motores)
- **trafilatura** - Web scraping y extracción de contenido

**Archivo:** `app/services/search_service.py`

**Características:**
- ✅ 100% local - no envía datos a Google/Bing
- ✅ Sin cookies de tracking
- ✅ Caché de resultados
- ✅ Extracción de contenido con trafilatura
- ✅ Graceful degradation (funciona sin SearXNG local)

**Uso básico:**
```python
from app.services.search_service import sovereign_search

results = sovereign_search.search("inteligencia artificial", max_results=5)
for result in results:
    print(result['title'], result['url'])
```

**Instalación:**
```bash
# SearXNG (requiere Docker)
docker run -d -p 8080:8080 mauricioharley/searxng

# Trafilatura
pip install trafilatura
```

---

### 2. 📚 Wikipedia Offline - ZIM

**Propósito:** Acceso a enciclopedia completa sin internet.

**Tecnología:**
- **zimply** - Lector de archivos ZIM
- **Wikipedia dumps** - Archivos descargables de Wikipedia

**Archivo:** `app/services/wiki_local.py`

**Características:**
- ✅ Completamente offline
- ✅ Búsqueda instant-local
- ✅ Fallback a SearXNG si ZIM no disponible
- ✅ Caché de búsquedas

**Uso básico:**
```python
from app.services.wiki_local import wiki_offline, search_wikipedia

# Inicializar con rutas a archivos ZIM
from app.services.wiki_local import WikiOffline
wiki = WikiOffline(zim_paths=["/path/to/wikipedia.zim"])

results = wiki.search("historia de Python")
```

**Instalación:**
```bash
pip install zimply
```

**Descargar Wikipedia Offline:**
- Ir a https://download.kiwix.org/
- Descargar `wikipedia_es_all.zim` (~50GB) o versión reducida
- Guardar en `data/zim_files/`

---

### 3. 🖼️ Generación de Imágenes Local - Stable Diffusion

**Propósito:** Generar imágenes sin dependencia de APIs externas.

**Tecnología:**
- **diffusers** - Librería de HuggingFace
- **Stable Diffusion v2.1** - Modelo local
- **torch** - Framework de deep learning

**Archivo:** `app/services/image_gen.py`

**Características:**
- ✅ 100% local - modelos descargados en máquina
- ✅ Múltiples modelos (SD 2.1, SDXL)
- ✅ Soporte txt2img
- ✅ Optimizaciones de memoria (attention slicing, xFormers)
- ✅ Auto-detección de GPU/CPU/MPS

**Uso básico:**
```python
from app.services.image_gen import image_service

result = image_service.generate(
    prompt="gato pintoresco en un museo",
    width=512,
    height=512,
    num_inference_steps=20
)

# Acceder a imagen PIL
image = result['image']
image.save("output.png")
```

**Instalación:**
```bash
pip install diffusers transformers torch accelerate
```

**Requisitos de Hardware:**
- GPU recomendada (8GB VRAM mínimo)
- CPU: 16GB RAM
- ~10GB de espacio para modelos

**Primera ejecución:**
```python
from app.services.image_gen import image_service
image_service.generators['sd_2_1'].load_model()  # Descarga ~5GB
```

---

### 4. 🧠 Memoria Vectorial - ChromaDB

**Propósito:** Base de datos de memoria semántica para aprendizaje persistente.

**Tecnología:**
- **ChromaDB** - Vector database específicamente para IA
- **sentence-transformers** - Embeddings locales
- **NumPy** - Búsqueda vectorial

**Archivo:** `app/services/vector_db.py`

**Características:**
- ✅ Búsqueda semántica (no por palabras clave)
- ✅ Memoria conversacional persistente
- ✅ Soporte para múltiples tipos de documentos (PDF, DOCX, código)
- ✅ Almacenamiento local cifrado
- ✅ CRUD completo (crear, leer, actualizar, eliminar)

**Uso básico:**
```python
from app.services.vector_db import vector_memory, search_vector_memory

# Agregar contenido a memoria
vector_memory.add_document(
    content="Python es un lenguaje de programación interpretado",
    metadata={'type': 'definition', 'language': 'es'}
)

# Buscar en memoria
results = search_vector_memory("programación Python", n_results=5)
for r in results:
    print(r['document'])
```

**Agregar archivos:**
```python
# PDF, DOCX, TXT, código, etc.
vector_memory.add_file("/path/to/documento.pdf")
vector_memory.add_file("/path/to/codigo.py")
```

**Instalación:**
```bash
pip install chromadb sentence-transformers
pip install pymupdf python-docx  # Para documentos
```

---

## 🔐 Integración de Soberanía

Archivo: `app/services/sovereignty_integration.py`

Este módulo unifica todos los servicios soberanos en una interfaz centralizada.

**Uso:**
```python
from app.services.sovereignty_integration import sovereignty

# Estado de soberanía
status = sovereignty.get_status()
print(f"Nivel: {status['sovereignty_level']}%")

# Búsqueda integrada
results = sovereignty.search_sovereign("ciencia")

# Enriquecimiento de contexto
context = sovereignty.enrich_context_sovereign(query="python")

# Generación de imágenes soberana
image = sovereignty.generate_image_sovereign("montaña en atardecer")

# Agregar a memoria permanente
sovereignty.add_to_permanent_memory(
    "El aprendizaje automático requiere datos etiquetados"
)
```

---

## 📡 API REST de Soberanía

Archivo: `api/routes/sovereignty.py`

### Endpoints

#### GET `/api/sovereignty/status`
Estado completo de todos los servicios.
```bash
curl http://localhost:8000/api/sovereignty/status
```

Response:
```json
{
  "timestamp": "2026-04-09T10:30:00",
  "sovereignty_level": 75,
  "services": {
    "search": {"available": true},
    "wiki": {"zim_files_loaded": 0},
    "images": {"model_loaded": false},
    "vectors": {"total_documents": 0}
  }
}
```

#### GET `/api/sovereignty/capabilities`
Capacidades soberanas disponibles.

#### POST `/api/sovereignty/search?query=`
Búsqueda integrada (SearXNG + Wikipedia).

```bash
curl -X POST "http://localhost:8000/api/sovereignty/search?query=Python"
```

#### POST `/api/sovereignty/image?prompt=`
Generar imagen localmente.

```bash
curl -X POST "http://localhost:8000/api/sovereignty/image?prompt=montaña"
```

#### GET `/api/sovereignty/health`
Health check rápido.

---

## 🧪 Validación de Soberanía

Script de prueba: `tests/test_sovereignty.py`

```bash
python tests/test_sovereignty.py
```

Valida que todos los módulos están operacionales y retorna nivel de soberanía.

---

## 📊 Nivel de Soberanía

Se calcula como:
- **25%** - Búsqueda local disponible
- **25%** - Wikipedia offline disponible
- **25%** - Generación de imágenes disponible
- **25%** - Memoria vectorial disponible

**Interpretación:**
- **75-100%** ✅ Sistema plenamente soberano
- **50-74%** ⚠️ Sistema degradado (algunas funciones locales)
- **0-49%** ❌ Sistema depende de servicios externos

---

## 🛡️ Garantías de Privacidad

✅ **Todos los datos permanecen en máquina local**
- Ningún dato sale a internet (a menos que lo elijas)
- Base de datos cifrada
- Historial encriptado
- Eventos de auditoría

✅ **Sin tracking**
- No hay envío de telemetría
- No se comunica con servidores de analítica
- Sin fingerprinting

✅ **Control total**
- Puedes desconectar internet completamente
- Sistema totalmente funcional sin conexión
- Eres owner de tus datos

---

## ⚙️ Configuración

### Variables de Entorno

```bash
# .env
SEARXNG_URL=http://localhost:8080  # Puerto de SearXNG
ZIM_DIRECTORY=./data/zim_files     # Archivos Wikipedia offline
MODELS_DIRECTORY=./models           # Caché de modelos SD
CHROMA_DB_PATH=./data/chroma_db    # Base de datos vectorial
```

### Docker Compose

Para ejecutar SearXNG con Docker:
```bash
docker-compose up -d searxng
```

---

## 🔧 Troubleshooting

### SearXNG no conecta
```bash
# Verificar que está corriendo
curl http://localhost:8080/status

# O iniciar manualmente
docker run -d -p 8080:8080 mauricioharley/searxng
```

### Memoria insuficiente para imágenes
- Usar dispositivo 'cpu' en lugar de 'cuda'
- Reducir pasos de inferencia (20 en lugar de 50)
- Usar modelo smaller (SD 1.5 en lugar de SDXL)

### ZIM no se detecta
- Verificar ruta correcta
- Usar nombres de archivo compatibles
- Reiniciar la aplicación

### ChromaDB vacío
- Normal en primeros usos
- Agregará documentos conforme se usen servicios
- Ver `vector_memory.get_stats()`

---

## 📖 Documentación Referencial

- [SearXNG](https://docs.searxng.org/)
- [Kiwix (ZIM)](https://www.kiwix.org/)
- [Stable Diffusion](https://huggingface.co/stabilityai)
- [ChromaDB](https://docs.trychroma.com/)
- [sentence-transformers](https://www.sbert.net/)

---

**Versión:** Cerebro v3.0 Soberanía  
**Última actualización:** Abril 2026  
**Estado:** Production Ready ✅
