# 🧠 Cerebro v3.0 - IA Completamente Soberana

Sistema de inteligencia artificial 100% soberano y privado que opera completamente offline sin depender de servicios externos. Construido con Ollama, SQLite encriptada, y servicios locales auto-alojados.

## 🌟 Características Soberanas

### 🔒 Privacidad Total
- **Sanitización automática**: Eliminación de datos sensibles en tiempo real
- **Encriptación AES-256**: Base de datos y comunicaciones encriptadas
- **Modo ultra-privado**: Logging mínimo y anonimización completa
- **Auditoría de privacidad**: Monitoreo continuo de cumplimiento

### 🔍 Búsqueda Soberana
- **SearXNG local**: Meta-buscador web auto-alojado sin rastreo
- **Web scraping ético**: Extracción de contenido con trafilatura
- **Sin dependencias externas**: Búsqueda completamente local

### 📚 Conocimiento Offline
- **Wikipedia ZIM**: Acceso offline a conocimiento enciclopédico
- **Archivos locales**: Procesamiento de PDFs, DOCX, código fuente
- **Base de datos vectorial**: Búsqueda semántica con ChromaDB

### 🎨 Generación Local
- **Stable Diffusion**: Imágenes generadas localmente sin APIs externas
- **Modelos SD/SDXL**: Soporte para diferentes arquitecturas
- **Optimización GPU**: Aceleración por hardware disponible

### 🧠 Memoria Inteligente
- **ChromaDB vectorial**: Embeddings locales con sentence-transformers
- **Búsqueda semántica**: Recuperación contextual inteligente
- **Memoria conversacional**: Historial persistente y relevante

## 🏗️ Arquitectura Soberana

```
┌─────────────────────────────────────────────────────────────┐
│                    Cerebro v3.0                             │
│              Sistema 100% Soberano                          │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │  SearXNG    │ │  Wikipedia  │ │  ChromaDB   │           │
│  │  (Búsqueda) │ │   ZIM       │ │ (Vectores)  │           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
│                                                             │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │  Stable     │ │   Ollama    │ │   SQLite    │           │
│  │ Diffusion   │ │  (LLM)      │ │ (Encriptado)│           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
│                                                             │
│           Pipeline: Planner → Executor → Analyst           │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Inicio Rápido

### 1. Clonar y configurar
```bash
git clone <repository>
cd cerebro-v3
cp .env.example .env
```

### 2. Configurar variables de entorno
```bash
# Privacidad
export PRIVACY_MODE=ultra
export ENCRYPTION_KEY=tu-clave-aes-256-32-caracteres

# Servicios soberanos
export SEARXNG_HOST=http://localhost:8080
export CHROMADB_HOST=http://localhost:8001

# Base de datos
export DATABASE_URL=sqlite:///./cerebro.db
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Ejecutar con Docker (Recomendado)
```bash
docker-compose up -d
```

### 5. Verificar servicios
```bash
# API principal
curl http://localhost:8000/health

# SearXNG
curl http://localhost:8080

# ChromaDB
curl http://localhost:8001/api/v1/heartbeat

# Generación de imágenes
curl http://localhost:8002/health
```

## 🔧 Configuración Avanzada

### Privacidad Ultra
```bash
export ULTRA_PRIVATE=true
export LOG_LEVEL=ERROR
export AUDIT_MODE=continuous
```

### Modelos de IA
```bash
# Ollama
export MODEL_NAME=llama3.2

# Stable Diffusion
export SD_MODEL=stabilityai/stable-diffusion-2-1
export SD_DEVICE=auto  # auto, cpu, cuda, mps
```

### Base de Datos Vectorial
```bash
export CHROMA_PERSIST_DIR=./data/chroma_db
export EMBEDDING_MODEL=all-MiniLM-L6-v2
```

## 📖 Uso del Sistema

### API REST
```python
import requests

# Chat soberano
response = requests.post("http://localhost:8000/chat", json={
    "user_id": 1,
    "message": "¿Qué es la soberanía digital?"
})

print(response.json()["response"])
```

### Generación de Imágenes
```python
# Via API
response = requests.post("http://localhost:8002/generate", json={
    "prompt": "un cerebro con circuitos neuronales",
    "width": 512,
    "height": 512
})
```

### Búsqueda Soberana
```python
from app.services.search_service import SovereignSearch

search = SovereignSearch()
results = await search.search("inteligencia artificial soberana")
```

## 🧪 Testing y Validación

### Demo Completa
```bash
python demo_soberania.py
```

Ejecuta pruebas de:
- ✅ Sanitización de privacidad
- ✅ Búsqueda con SearXNG
- ✅ Wikipedia offline
- ✅ Memoria vectorial
- ✅ Generación de imágenes
- ✅ Pipeline integrado

### Tests Unitarios
```bash
pytest tests/ -v
```

### Health Checks
```bash
# Todos los servicios
docker-compose ps

# Logs de servicios
docker-compose logs api
docker-compose logs ollama
docker-compose logs searxng
```

## 🔒 Seguridad y Privacidad

### Modo Ultra-Privado
- **Sanitización automática**: Regex patterns para datos sensibles
- **Encriptación**: AES-256 para datos en reposo
- **Auditoría**: Logs de acceso y modificaciones
- **Anonimización**: Eliminación de PII automática

### Configuración de Retención
```bash
export CHAT_RETENTION_DAYS=365
export LOG_RETENTION_DAYS=90
export VECTOR_RETENTION_DAYS=180
```

### Verificación de Privacidad
```bash
curl http://localhost:8000/privacy/audit
```

## 📚 Servicios Soberanos

### SearXNG (Búsqueda)
- **Puerto**: 8080
- **Config**: `./config/searxng`
- **Sin rastreo**: Respetuoso con privacidad

### ChromaDB (Vectores)
- **Puerto**: 8001
- **Datos**: `./data/chroma_db`
- **Embeddings**: sentence-transformers local

### Stable Diffusion (Imágenes)
- **Puerto**: 8002
- **Modelos**: `./models`
- **GPU**: Aceleración automática

### Ollama (LLM)
- **Puerto**: 11434
- **Modelo**: llama3.2
- **Offline**: Completamente local

## 🛠️ Desarrollo

### Estructura del Proyecto
```
cerebro-v3/
├── app/
│   ├── core/           # Pipeline principal
│   ├── services/       # Servicios soberanos
│   │   ├── search_service.py    # SearXNG
│   │   ├── wiki_local.py       # Wikipedia ZIM
│   │   ├── vector_db.py        # ChromaDB
│   │   ├── image_gen.py        # Stable Diffusion
│   │   └── memory_service.py   # SQLite encriptado
│   ├── utils/
│   │   └── privacy_manager.py  # Privacidad avanzada
│   └── agents/         # Planner, Executor, Analyst
├── config/             # Configuraciones
├── data/              # Datos persistentes
├── models/            # Modelos de IA
├── tests/             # Tests
├── docker-compose.yml # Infraestructura
└── requirements.txt   # Dependencias
```

### Agregar Nuevo Servicio
1. Crear módulo en `app/services/`
2. Actualizar `docker-compose.yml`
3. Agregar a `orchestrator.py`
4. Actualizar `requirements.txt`
5. Crear tests

## 🤝 Contribuir

1. Fork el proyecto
2. Crear rama feature (`git checkout -b feature/nueva-funcion`)
3. Commit cambios (`git commit -am 'Agrega nueva función'`)
4. Push (`git push origin feature/nueva-funcion`)
5. Crear Pull Request

## 📄 Licencia

Este proyecto es software libre bajo licencia MIT. Consulta el archivo LICENSE para más detalles.

## ⚠️ Descargo de Responsabilidad

Este sistema está diseñado para uso educativo y de investigación. Los usuarios son responsables del uso ético y legal del sistema. No se recomienda para procesamiento de datos sensibles sin revisión de seguridad adicional.

---

**Cerebro v3.0** - Tu IA soberana, privada y completamente offline. 🚀

## 🚀 Instalación

### 1. Crear virtualenv
```bash
python -m venv venv_new
source venv_new/bin/activate  # Windows: venv_new\Scripts\activate
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
python -m spacy download es_core_news_sm  # Opcional pero recomendado
```

### 3. Variables de entorno
```bash
# Crear .env o exportar:
export MODEL_NAME="llama3"
export HUGGINGFACE_API_KEY="tu_token_aqui"
export SECRET_KEY="tu_clave_secreta"
export DATABASE_URL="sqlite:///./neuro.db"
export UPLOAD_DIR="./uploads"
export MAX_FILE_SIZE="50000000"  # 50MB
```

### 4. Correr la API
```bash
uvicorn main_api:app --reload --host 0.0.0.0 --port 8000
```

## 📱 App móvil

### Configurar URL
En `mobile/App.js`:
```javascript
const API_URL = "http://192.168.x.y:8000";  // Tu IP local
```

### Correr
```bash
cd mobile
npm install
npx expo start
# o
npx react-native run-android
npx react-native run-ios
```

## 📚 Endpoints API

### Autenticación
- `POST /auth/register` - Crear usuario
- `POST /auth/login` - Iniciar sesión (retorna JWT)

### Chat
- `POST /chat/` - Enviar mensaje (soporta file_id)
- `GET /chat/history` - Ver historial
- `DELETE /chat/history` - Borrar historial

### Archivos
- `POST /files/upload` - Subir archivo
- `GET /files/read/{file_id}` - Leer archivo
- `DELETE /files/{file_id}` - Eliminar archivo

Formatos soportados:
- PDF (`.pdf`)
- Word (`.docx`)
- Texto (`.txt`, `.md`, `.py`, `.json`, `.log`)

### Imágenes
- `POST /images/generate` - Generar imagen desde prompt
- `GET /images/list` - Listar imágenes del usuario

## 🧪 Tests

```bash
pytest -q
pytest -v  # verbose
pytest tests/test_planner.py  # test específico
```

## 🎯 Ejemplos de uso

### Chat simple
```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"message": "Crea una función Python que calcule primos"}'
```

### Subir y leer archivo
```bash
# Upload
curl -X POST http://localhost:8000/files/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@documento.pdf"

# Read
curl http://localhost:8000/files/read/file_id \
  -H "Authorization: Bearer <token>"
```

### Generar imagen
```bash
curl -X POST http://localhost:8000/images/generate \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Un robot futurista en una ciudad cyberpunk"}'
```

## 🏗️ Arquitectura

```
api/
├── routes/
│   ├── auth.py        # Login/Register
│   ├── chat.py        # Chat principal
│   ├── files.py       # Upload/Read de archivos
│   └── images.py      # Generación de imágenes

app/
├── agents/
│   ├── planner.py     # Detecta intenciones (NLU)
│   ├── executor.py    # Ejecuta acciones
│   └── analyst.py     # Analiza resultados
├── core/
│   ├── llm.py         # Llamadas a Ollama/LLM
│   └── orchestrator.py # Pipeline principal
├── services/
│   ├── auth_service.py       # JWT + hashing
│   ├── memory_service.py     # Persistencia de historial
│   ├── file_service.py       # Lectura de archivos
│   └── image_service.py      # Generación de imágenes
├── models/
│   ├── user.py
│   └── memory.py
└── db/
    └── database.py

tests/
├── test_planner.py
├── test_executor.py
├── test_llm.py
└── test_api_chat.py

mobile/
└── App.js  # React Native UI

config/
└── settings.py
```

## 🔧 Modelos soportados

### LLM
- `llama3` (default, local con Ollama)
- Cualquier modelo soportado por Ollama

### Imágenes
- `stabilityai/stable-diffusion-2-1` (default)
- `stabilityai/stable-diffusion-3-large`
- Otros modelos de Hugging Face

## ⚡ Performance

- Lectura de archivos: <1s para PDFs <10MB
- Generación de imágenes: 15-30s (depende del modelo)
- Respuestas LLM: Depende del modelo local

## 📝 Logs

Logs en consola en formato: `[TIMESTAMP] [LEVEL] message`

Para producción, agregar:
```python
import logging
handler = logging.FileHandler("app.log")
```

## 🔐 Seguridad

- Passwords hasheadas con bcrypt
- JWT con expiración configurable (default 24h)
- CORS habilitado (permitir todas las origins en dev)
- Validación de tamaños de archivo
- Sanitización de inputs

## ⚠️ Limitaciones actuales

- Max file size: 50MB (configurable)
- Respuestas de LLM: Sin streaming (puede agregarse)
- Generación de imágenes: Requiere API key de HuggingFace
- Base de datos: SQLite por default (cambiar a PostgreSQL para producción)

## 🚢 Deployment

### Docker
```dockerfile
FROM python:3.14
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main_api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://user:pass@db:5432/neuroai
      HUGGINGFACE_API_KEY: ${HUGGINGFACE_API_KEY}
  db:
    image: postgres:15
    environment:
      POSTGRES_PASSWORD: password
```

## 📞 Soporte y contribuciones

Para issues, feature requests o contribuciones, por favor abre un issue o PR.

## 📄 Licencia

MIT
