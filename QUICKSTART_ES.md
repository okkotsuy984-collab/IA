# 🚀 GUÍA DE INICIO RÁPIDO - Cerebro v3.0

## Sistema IA 100% Soberano y Privado (< 15 minutos)

### ⚡ Inicio Express (5 minutos)

#### Paso 1: Clonar y entrar al directorio
```bash
cd c:\Users\ez636\OneDrive\Desktop\finalizacin\ de\ IA\IA
```

#### Paso 2: Activar entorno virtual
```powershell
# Windows PowerShell
(venv_new)\Scripts\Activate.ps1
```

#### Paso 3: Ejecutar configuración automática
```bash
python setup_cerebro.py
```

Este script te preguntará sobre:
- ✅ Nivel de privacidad (Ultra/Alto/Normal)
- ✅ Base de datos (SQLite/PostgreSQL)
- ✅ Descargar archivos ZIM
- ✅ Iniciar Docker

#### Paso 4: Verificar servicios
```bash
# Esperar 30 segundos a que arranquen los servicios
docker-compose ps

# Verificar que todo funciona
curl http://localhost:8000/health
```

---

## 🔧 Configuración Completa (paso a paso)

### OPCIÓN A: Configuración Automática (RECOMENDADO)

```bash
# Todo en un comando
python setup_cerebro.py
```

### OPCIÓN B: Configuración Manual

#### 1️⃣ Copiar y configurar .env

```bash
# Copiar plantilla
copy .env.example .env

# Editar .env (personalizar claves, BD, etc.)
notepad .env
```

#### 2️⃣ Crear directorios necesarios

```bash
mkdir -p data\zim_files
mkdir -p data\chroma_db
mkdir -p models
mkdir -p config\searxng
mkdir -p logs
```

#### 3️⃣ Instalar dependencias Python

```bash
pip install -r requirements.txt -v
```

#### 4️⃣ Configurar archivos ZIM (OPCIONAL pero recomendado)

Esto da acceso offline a Wikipedia, Wiktionary, Stack Overflow, etc.

```bash
# Ver archivos disponibles
python setup_zim_files.py --list

# Descargar paquete recomendado (~25GB)
python setup_zim_files.py --all

# O descargar archivo específico
python setup_zim_files.py --download wikipedia_es_mini

# Verificar instalación
python setup_zim_files.py --installed
```

#### 5️⃣ Iniciar infraestructura Docker

```bash
# Iniciar todos los servicios
docker-compose up -d

# Esperar ~30 segundos a que arranquen
docker-compose ps

# Ver logs
docker-compose logs -f api
```

---

## ✅ Verificación de Servicios

### API Principal (Cerebro)
```bash
curl http://localhost:8000/health
```

Respuesta esperada:
```json
{
  "status": "healthy",
  "version": "3.0.0",
  "services": {"ollama": "ready", "chromadb": "ready"}
}
```

### SearXNG (Búsqueda soberana)
```bash
curl http://localhost:8080
```

### ChromaDB (Base de datos vectorial)
```bash
curl http://localhost:8001/api/v1/heartbeat
```

### Ollama (LLM Local)
```bash
curl http://localhost:11434/api/tags
```

---

## 🧪 Prueba Rápida

### Opción 1: Demo Completa
```bash
python demo_soberania.py
```

Prueba:
- ✅ Privacidad avanzada
- ✅ Búsqueda con SearXNG
- ✅ Wikipedia offline
- ✅ Memoria vectorial
- ✅ Generación de imágenes
- ✅ Pipeline integrado

### Opción 2: Chat Rápido
```bash
# Abrir documentación interactiva de API
http://localhost:8000/docs
```

### Opción 3: Test de Privacidad
```bash
python demo_privacy.py
```

---

## 🔍 Comandos Útiles

### Docker
```bash
# Ver estado de servicios
docker-compose ps

# Ver logs
docker-compose logs api           # Solo API
docker-compose logs -f            # Todos (con seguimiento)
docker-compose logs searxng -f    # SearXNG

# Reiniciar un servicio
docker-compose restart api

# Parar todo
docker-compose down

# Parar y eliminar volúmenes (cuidado!)
docker-compose down -v
```

### Python/Cerebro
```bash
# Verificar que todo se importa
python -c "from app.services.image_gen import image_service; print('✅ OK')"

# Listar archivos ZIM instalados
python setup_zim_files.py --installed

# Crear archivo de prueba
python setup_zim_files.py --test

# Tests unitarios
pytest tests/ -v
```

### Configuración
```bash
# Ver variables de entorno
cat .env

# Ver configuración SearXNG
cat config\searxng\settings.yml
```

---

## 🎯 Casos de Uso Típicos

### Caso 1: Solo API local sin internet
```bash
# .env
PRIVACY_MODE=ultra
SEARXNG_ENABLED=false
CHROMADB_ENABLED=true
```

### Caso 2: Máxima privacidad + búsqueda
```bash
# .env
PRIVACY_MODE=ultra
SEARXNG_ENABLED=true
ZIM_ENABLED=true
DEBUG=false
```

### Caso 3: Desarrollo con logs
```bash
# .env
PRIVACY_MODE=normal
DEBUG=true
LOG_LEVEL=DEBUG
```

---

## ❌ Solución de Problemas Rápida

### Docker no inicia
```bash
# Verificar instalación
docker --version
docker-compose --version

# Reinstalar si es necesario
# https://www.docker.com/products/docker-desktop
```

### Puerto ya en uso
```bash
# Ver qué usa el puerto
netstat -ano | findstr :8000
taskkill /PID <PID> /F  # Matar proceso
```

### Archivos ZIM no se detectan
```bash
# Verificar ruta
dir data\zim_files\

# Verificar que zimply está instalado
pip install zimply

# Crear archivo de prueba
python setup_zim_files.py --test
```

### Ollama no responde
```bash
# Ver logs de Ollama
docker-compose logs ollama

# Descargar modelo manualmente
docker exec cerebro_ollama ollama pull llama3.2
```

### ChromaDB no se conecta
```bash
# Verificar logs
docker-compose logs chromadb

# Reiniciar servicio
docker-compose restart chromadb

# Verificar puerto
curl http://localhost:8001/api/v1/heartbeat
```

---

## 📊 Estructura Final

Después de setup, tendrás:

```
cerebro-v3.0/
├── .env                          # Configuración (NO subir a Git)
├── app/                          # Código de IA
│   ├── services/
│   │   ├── wiki_local.py        # Wikipedia offline
│   │   ├── image_gen.py         # Generación de imágenes
│   │   ├── vector_db.py         # Base de datos vectorial
│   │   └── search_service.py    # Búsqueda soberana
│   └── ...
├── config/
│   └── searxng/
│       └── settings.yml         # Configuración de búsqueda
├── data/
│   ├── zim_files/               # Archivos ZIM (Wikipedia, etc.)
│   ├── chroma_db/               # Base de datos vectorial
│   └── cerebro.db              # SQLite
├── docker-compose.yml           # Infraestructura
├── requirements.txt             # Dependencias Python
├── setup_cerebro.py             # Script de configuración
├── setup_zim_files.py          # Gestor de descargas ZIM
├── demo_soberania.py            # Demo del sistema
└── README.md                    # Documentación
```

---

## 🎉 ¡Listo!

Tu Cerebro v3.0 está funcionando. Ahora puedes:

1. **Usar la API**: http://localhost:8000/docs
2. **Buscar en SearXNG**: http://localhost:8080
3. **Ver la documentación**: README.md
4. **Explorar archivos**: ./data/zim_files/

---

## 📚 Documentación Adicional

- **README.md** - Documentación completa
- **ZIM_SETUP.md** - Guía de archivos ZIM offline
- **TROUBLESHOOTING.md** - Solución de problemas detallada
- **DEPLOYMENT.md** - Desplegar en producción

---

## 🔐 Consejos de Seguridad

⚠️ **IMPORTANTE para Producción**:
1. Cambiar `SECRET_KEY` y `ENCRYPTION_KEY` en .env
2. Cambiar `SEARXNG_SECRET_KEY`
3. Cambiar `POSTGRES_PASSWORD` si usas PostgreSQL
4. No subir .env a Git (usar .env.example)
5. Usar HTTPS en producción
6. Revisar logs regularmente

---

## 🆘 ¿Necesitas Ayuda?

- Consulta TROUBLESHOOTING.md
- Revisa los logs: `docker-compose logs`
- Ejecuta demo: `python demo_soberania.py`

---

**¡Bienvenido a Cerebro v3.0! Tu IA soberana y privada.** 🧠🔒