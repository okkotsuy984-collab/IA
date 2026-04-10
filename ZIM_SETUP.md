# 📚 Configuración de Archivos ZIM - Cerebro v3.0

## ¿Qué son los archivos ZIM?

Los archivos ZIM son contenedores comprimidos que almacenan contenido web (Wikipedia, Wiktionary, etc.) de forma offline. Son la base para tener acceso a conocimiento enciclopédico completo sin necesidad de conexión a internet.

## 🚀 Inicio Rápido

### Opción 1: Descargar archivos ZIM (RECOMENDADO)

#### Paso 1: Listar archivos disponibles
```bash
python setup_zim_files.py --list
```

Esto mostrará archivos ZIM disponibles con sus tamaños aproximados.

#### Paso 2: Descargar archivos

**Opción A - Descargar recomendados (RÁPIDO)**
```bash
# Descarga Wikipedia en español (versión mini) + diccionarios
python setup_zim_files.py --all
```

**Opción B - Descargar archivo específico**
```bash
# Wikipedia en español (sin imágenes, ~20GB)
python setup_zim_files.py --download wikipedia_es_mini

# Wikipedia completa en español (~80GB)
python setup_zim_files.py --download wikipedia_es

# Wikicionario (~2GB)
python setup_zim_files.py --download wiktionary_es

# Stack Overflow (~60GB)
python setup_zim_files.py --download stack_overflow
```

#### Paso 3: Verificar instalación
```bash
python setup_zim_files.py --installed
```

### Opción 2: Crear archivo de prueba (PARA TESTING)

```bash
# Crear un ZIM stub para pruebas sin descargar nada
python setup_zim_files.py --test
```

## 📖 Archivos ZIM Disponibles

### Wikipedia (Recomendados)
- **wikipedia_es_mini** (~20GB) - Wikipedia español sin imágenes ⭐ MEJOR RELACIÓN TAMAÑO/CONTENIDO
- **wikipedia_es** (~80GB) - Wikipedia español completa
- **wikipedia_en** (~100GB) - Wikipedia inglés completa

### Referencia
- **wiktionary_es** (~2GB) - Diccionario en español
- **wiktionary_en** (~5GB) - Diccionario en inglés
- **wikiquote_es** (~500MB) - Citas y proverbios

### Educación
- **wikibooks_es** (~1.5GB) - Libros y tutoriales
- **project_gutenberg** (~8GB) - 70,000+ libros de dominio público

### Desarrollo
- **stack_overflow** (~60GB) - Preguntas y respuestas técnicas
- **brainy_quote** (~300MB) - Citas inspiracionales

## 📊 Recomendación de Instalación

### Configuración Mínima (25GB total)
```bash
# Solo lo esencial para empezar
python setup_zim_files.py --download wikipedia_es_mini
python setup_zim_files.py --download wiktionary_es
```

### Configuración Intermedia (50GB total)
```bash
# Mejor cobertura de conocimiento
python setup_zim_files.py --all
# + agregar manualmente
python setup_zim_files.py --download project_gutenberg
```

### Configuración Completa (150GB+)
```bash
# Base de conocimiento exhaustiva
python setup_zim_files.py --all
python setup_zim_files.py --download wikipedia_es
python setup_zim_files.py --download stack_overflow
python setup_zim_files.py --download project_gutenberg
```

## 🔧 Descarga Manual (Alternativa)

Si prefieres descargar directamente:

1. **Ir a** https://download.kiwix.org/release/
2. **Seleccionar** el contenido que quieras (Wikipedia, Wiktionary, etc.)
3. **Descargar** el archivo .zim
4. **Copiar** a la carpeta `./data/zim_files/`

Ejemplo:
```bash
# Descargar manualmente Wikipedia español
wget -O ./data/zim_files/wikipedia_es_all_mini.zim \
  https://download.kiwix.org/release/wikipedia/wikipedia_es_all_mini.zim
```

## 🛠️ Integración con Cerebro v3.0

Una vez descargados los archivos ZIM, Cerebro los detectará automáticamente:

```python
from app.services.wiki_local import search_wikipedia_offline

# Buscar en Wikipedia offline
results = search_wikipedia_offline("inteligencia artificial")

# Cada resultado contiene:
# - title: Título del artículo
# - content: Contenido del artículo
# - source: Nombre del archivo ZIM
```

### En el Pipeline de Agentes

El pipeline integrado enriquecerá automáticamente cada respuesta con conocimiento offline:

```
Usuario → Privacidad → Plan → Contexto → Búsqueda Web + Wikipedia ZIM → LLM → Respuesta
```

## 🔍 Verificación

### Listar archivos instalados
```bash
ls -lh ./data/zim_files/
```

### Probar búsqueda en ZIM
```python
python -c "
from app.services.wiki_local import search_wikipedia_offline
results = search_wikipedia_offline('python programming')
print(f'Encontrados {len(results) if results else 0} artículos')
for r in (results[:2] if results else []):
    print(f'  - {r[\"title\"]}')
"
```

## 📋 Estructura de Directorios

```
cerebro-v3.0/
├── data/
│   └── zim_files/              # 👈 Los archivos ZIM van aquí
│       ├── wikipedia_es_all_mini.zim
│       ├── wiktionary_es_all.zim
│       ├── wikiquote_es_all.zim
│       └── manifest.json       # Metadata de descargas
├── app/services/
│   └── wiki_local.py           # Lee archivos ZIM
└── setup_zim_files.py          # Script de descarga
```

## ⚠️ Consideraciones Importantes

### Espacio en Disco
- Wikipedia mini: ~20GB
- Wikipedia completa: ~80GB
- Total completo: 150GB+
- **Asegúrate de tener espacio suficiente**

### Ancho de Banda
- Las descargas pueden tomar horas
- Se recomienda conexión estable/rápida
- Los archivos se descargan de servidores públicos de Kiwix (no requieren VPN)

### Licencias
- Todos los archivos ZIM son **contenido de dominio público o bajo licencia libre**
- Puedes usar, compartir y remixar con libertad

## 🆘 Solución de Problemas

### Error: "zimply no instalado"
```bash
pip install zimply
```

### Error: "Archivo ZIM corrupto"
```bash
# Reintentar descarga
python setup_zim_files.py --download wikipedia_es_mini
```

### Búsqueda no devuelve resultados
```bash
# Verificar que los archivos ZIM están en el directorio correcto
python setup_zim_files.py --installed

# Probar con archivo de prueba
python setup_zim_files.py --test
```

### Cerebro no encuentra los ZIM
```bash
# Asegúrese de que los archivos están en ./data/zim_files/
# y que la ruta en config es correcta
grep -r "ZIM_DIR\|zim_dir" app/services/wiki_local.py
```

## 📚 Recursos Adicionales

- **Repositorio Kiwix**: https://download.kiwix.org/
- **Documentación ZIM**: https://wiki.openzim.org/
- **Lista completa de contenido**: https://library.kiwix.org/

## 🎯 Próximos Pasos

1. ✅ Descargar archivos ZIM con `setup_zim_files.py`
2. ✅ Verificar con `--installed`
3. ✅ Probar el sistema: `python demo_soberania.py`
4. ✅ Ejecutar Cerebro: `docker-compose up`
5. ✅ ¡Disfrutar de IA 100% offline!

---

**Cerebro v3.0** con acceso offline a conocimiento mundial. 🌍📚