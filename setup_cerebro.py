#!/usr/bin/env python3
"""
Script de Configuración Rápida - Cerebro v3.0

Guía interactivo para configurar:
- Variables de entorno
- Archivos ZIM
- SearXNG
- ChromaDB
- Ollama

Uso:
    python setup_cerebro.py
"""

import os
import sys
import random
import string
from pathlib import Path
import subprocess
import json

def generate_key(length: int = 32) -> str:
    """Genera una clave aleatoria segura."""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def print_banner():
    """Muestra banner de bienvenida."""
    print("\n" + "="*60)
    print("🧠 CEREBRO V3.0 - CONFIGURACIÓN RÁPIDA")
    print("   Sistema IA 100% Soberano y Privado")
    print("="*60 + "\n")

def setup_env():
    """Configura archivo .env interactivamente."""
    print("📝 CONFIGURACIÓN DE VARIABLES DE ENTORNO\n")

    env_file = Path(".env")

    if env_file.exists():
        print("⚠️  El archivo .env ya existe")
        overwrite = input("¿Deseas sobrescribirlo? (s/n): ").lower()
        if overwrite != 's':
            return

    # Generar claves
    secret_key = generate_key(32)
    encryption_key = generate_key(32)
    searxng_key = generate_key(16)

    # Modo de privacidad
    print("\n🔒 PRIVACIDAD")
    print("1. Ultra (máxima privacidad, logging mínimo)")
    print("2. Alto (privacidad fuerte, logs normales)")
    print("3. Normal (privacidad estándar)")
    privacy_choice = input("Selecciona modo de privacidad (1-3, default 1): ").strip() or "1"

    privacy_modes = {"1": "ultra", "2": "high", "3": "normal"}
    privacy_mode = privacy_modes.get(privacy_choice, "ultra")

    # Configuración de BD
    print("\n💾 BASE DE DATOS")
    print("1. SQLite (default, sin instalación extra)")
    print("2. PostgreSQL (producción, requiere servidor)")
    db_choice = input("Selecciona base de datos (1-2, default 1): ").strip() or "1"

    if db_choice == "2":
        db_host = input("Host PostgreSQL (default localhost): ").strip() or "localhost"
        db_port = input("Puerto (default 5432): ").strip() or "5432"
        db_user = input("Usuario (default cerebro): ").strip() or "cerebro"
        db_pass = input("Contraseña: ").strip() or generate_key(16)
        db_name = input("Nombre BD (default cerebro_db): ").strip() or "cerebro_db"
        database_url = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    else:
        database_url = "sqlite:///./cerebro.db"

    # Crear archivo .env
    env_content = f"""# CEREBRO V3.0 - Configuración de Entorno
# Generado automáticamente - Personaliza según necesarias

# ============================================
# PRIVACIDAD Y SEGURIDAD
# ============================================
PRIVACY_MODE={privacy_mode}
ULTRA_PRIVATE=true
ENCRYPTION_KEY={encryption_key}
AUDIT_MODE=continuous

# ============================================
# BASE DE DATOS
# ============================================
DATABASE_URL={database_url}
POSTGRES_USER=cerebro
POSTGRES_PASSWORD={generate_key(16)}
POSTGRES_DB=cerebro_db

# ============================================
# API Y AUTH
# ============================================
SECRET_KEY={secret_key}
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# ============================================
# MODELOS DE IA
# ============================================
OLLAMA_HOST=http://ollama:11434
MODEL_NAME=llama3.2
OLLAMA_TIMEOUT=300

SD_MODEL=stabilityai/stable-diffusion-2-1
SD_DEVICE=auto
SD_ENABLE=true

# ============================================
# SERVICIOS SOBERANOS
# ============================================
SEARXNG_HOST=http://searxng:8080
SEARXNG_SECRET_KEY={searxng_key}
SEARXNG_ENABLED=true

CHROMADB_HOST=http://chromadb:8001
CHROMADB_PERSIST_DIR=./data/chroma_db
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHROMADB_ENABLED=true

ZIM_FILES_DIR=./data/zim_files
ZIM_ENABLED=true

# ============================================
# LOGGING
# ============================================
LOG_LEVEL=INFO
LOG_RETENTION_DAYS=90
CHAT_RETENTION_DAYS=365

# ============================================
# API
# ============================================
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false

# ============================================
# DOCKER
# ============================================
COMPOSE_PROJECT_NAME=cerebro
"""

    with open(env_file, 'w') as f:
        f.write(env_content)

    print("\n✅ Archivo .env creado correctamente")
    print(f"📍 Ubicación: {env_file.absolute()}")

def setup_directories():
    """Crea estructura de directorios necesaria."""
    print("\n📁 CREANDO ESTRUCTURA DE DIRECTORIOS\n")

    directories = [
        "./data",
        "./data/zim_files",
        "./data/chroma_db",
        "./models",
        "./uploads",
        "./config/searxng",
        "./logs"
    ]

    for dir_path in directories:
        path = Path(dir_path)
        path.mkdir(parents=True, exist_ok=True)
        print(f"✅ {dir_path}")

    print("\n✅ Directorios creados")

def ask_download_zim():
    """Pregunta si descargar archivos ZIM."""
    print("\n📚 ARCHIVOS ZIM PARA CONOCIMIENTO OFFLINE\n")
    print("Los archivos ZIM proporcionan acceso offline a Wikipedia, Wiktionary, etc.")
    print("Tamaño mínimo recomendado: ~20GB")
    print("Tamaño completo: ~150GB+\n")

    choice = input("¿Descargar archivos ZIM ahora? (s/n, default s): ").lower().strip() or "s"

    if choice == 's':
        try:
            print("\n📥 Ejecutando gestor de descargas ZIM...\n")
            subprocess.run([sys.executable, "setup_zim_files.py", "--all"], check=False)
        except Exception as e:
            print(f"⚠️  Error en descarga ZIM: {e}")
            print("Puedes ejecutar manualmente: python setup_zim_files.py --list")
    else:
        print("⏭️  Puedes descargar después ejecutando: python setup_zim_files.py")

def setup_docker():
    """Configuración Docker."""
    print("\n🐳 CONFIGURACIÓN DOCKER\n")

    has_docker = subprocess.run(["docker", "--version"], capture_output=True).returncode == 0
    has_compose = subprocess.run(["docker-compose", "--version"], capture_output=True).returncode == 0

    if not has_docker:
        print("⚠️  Docker no está instalado")
        print("📥 Descarga desde: https://www.docker.com/products/docker-desktop")
        return

    if not has_compose:
        print("⚠️  Docker Compose no está instalado")
        print("📥 Descarga desde: https://docs.docker.com/compose/install/")
        return

    print("✅ Docker y Docker Compose detectados\n")

    choice = input("¿Iniziar servicios Docker ahora? (s/n, default n): ").lower().strip()

    if choice == 's':
        print("\n🚀 Iniciando servicios...\n")
        try:
            subprocess.run(["docker-compose", "up", "-d"], check=False)
            print("\n✅ Servicios iniciados en background")
            print("📊 Ver logs: docker-compose logs -f")
        except Exception as e:
            print(f"❌ Error iniciando Docker: {e}")

def print_summary():
    """Muestra resumen de configuración."""
    print("\n" + "="*60)
    print("✅ CONFIGURACIÓN COMPLETADA")
    print("="*60 + "\n")

    print("📋 PRÓXIMOS PASOS:\n")

    print("1️⃣  Activar entorno virtual (si aún no lo hiciste)")
    print("   (venv_new)\\Scripts\\Activate.ps1\n")

    print("2️⃣  Instalar dependencias")
    print("   pip install -r requirements.txt\n")

    print("3️⃣  Iniciar servicios Docker")
    print("   docker-compose up -d\n")

    print("4️⃣  Verificar servicios")
    print("   curl http://localhost:8000/health\n")

    print("5️⃣  Ejecutar demo")
    print("   python demo_soberania.py\n")

    print("6️⃣  Usar Cerebro")
    print("   http://localhost:8000/docs (API docs)")
    print("   http://localhost:8080 (SearXNG)\n")

    print("📚 DOCUMENTACIÓN:")
    print("   - README.md")
    print("   - ZIM_SETUP.md")
    print("   - TROUBLESHOOTING.md\n")

    print("="*60 + "\n")

def main():
    print_banner()

    try:
        # 1. Configurar .env
        setup_env()

        # 2. Crear directorios
        setup_directories()

        # 3. Preguntar sobre ZIM
        ask_download_zim()

        # 4. Configurar Docker
        setup_docker()

        # 5. Resumen final
        print_summary()

        print("🎉 ¡Cerebro v3.0 está listo para usar!\n")
        print("Para más información, consulta la documentación en README.md\n")

    except KeyboardInterrupt:
        print("\n\n⚠️  Configuración cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error durante la configuración: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()