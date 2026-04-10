#!/usr/bin/env python3
"""
Gestor de Archivos ZIM - Cerebro v3.0

Descarga y gestiona archivos ZIM (Wikipedia, Wikimedia, etc.)
desde repositorios públicos para acceso offline.

Uso:
    python setup_zim_files.py --list           # Listar archivos disponibles
    python setup_zim_files.py --download wiki  # Descargar Wikipedia en español
    python setup_zim_files.py --all            # Descargar todos los recomendados
"""

import os
import sys
import requests
import argparse
from pathlib import Path
from typing import List, Dict, Optional
import json
import urllib.parse

# Repositorios públicos de archivos ZIM
ZIM_SOURCES = {
    "wikipedia_es": {
        "name": "Wikipedia en Español",
        "url": "https://download.kiwix.org/release/wikipedia/wikipedia_es_all_maxi.zim",
        "size": "~80GB",
        "description": "Wikipedia completa en español (actualización más reciente)"
    },
    "wikipedia_en": {
        "name": "Wikipedia en Inglés",
        "url": "https://download.kiwix.org/release/wikipedia/wikipedia_en_all_maxi.zim",
        "size": "~100GB",
        "description": "Wikipedia completa en inglés"
    },
    "wikipedia_es_mini": {
        "name": "Wikipedia en Español (Mini)",
        "url": "https://download.kiwix.org/release/wikipedia/wikipedia_es_all_mini.zim",
        "size": "~20GB",
        "description": "Wikipedia en español (sin imágenes)"
    },
    "wiktionary_es": {
        "name": "Wikcionario en Español",
        "url": "https://download.kiwix.org/release/wiktionary/wiktionary_es_all.zim",
        "size": "~2GB",
        "description": "Diccionario y definiciones en español"
    },
    "wikibooks_es": {
        "name": "Wikibooks en Español",
        "url": "https://download.kiwix.org/release/wikibooks/wikibooks_es_all.zim",
        "size": "~1.5GB",
        "description": "Libros y tutoriales libres en español"
    },
    "wikiquote_es": {
        "name": "Wikiquote en Español",
        "url": "https://download.kiwix.org/release/wikiquote/wikiquote_es_all.zim",
        "size": "~500MB",
        "description": "Base de citas y proverbios"
    },
    "stack_overflow": {
        "name": "Stack Overflow QA",
        "url": "https://download.kiwix.org/release/stack-overflow/stack-overflow_en_all.zim",
        "size": "~60GB",
        "description": "Preguntas y respuestas de Stack Overflow"
    },
    "project_gutenberg": {
        "name": "Project Gutenberg",
        "url": "https://download.kiwix.org/release/gutenberg/gutenberg_es_all.zim",
        "size": "~8GB",
        "description": "70,000+ libros de dominio público en varios idiomas"
    },
    "brainy_quote": {
        "name": "Brainy Quote",
        "url": "https://download.kiwix.org/release/brainyquote/brainyquote_en_all.zim",
        "size": "~300MB",
        "description": "Citas inspiracionales"
    }
}

class ZIMManager:
    def __init__(self, zim_dir: str = "./data/zim_files"):
        self.zim_dir = Path(zim_dir)
        self.zim_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_file = self.zim_dir / "manifest.json"

    def list_available(self):
        """Lista archivos ZIM disponibles para descargar."""
        print("\n📚 === ARCHIVOS ZIM DISPONIBLES PARA DESCARGAR ===\n")

        for key, info in ZIM_SOURCES.items():
            print(f"🔹 {info['name']}")
            print(f"   ID: {key}")
            print(f"   Descripción: {info['description']}")
            print(f"   Tamaño aproximado: {info['size']}")
            print(f"   URL: {info['url'][:60]}...")
            print()

    def list_installed(self):
        """Lista archivos ZIM instalados."""
        zim_files = list(self.zim_dir.glob("*.zim"))

        if not zim_files:
            print("❌ No hay archivos ZIM instalados aún")
            return

        print(f"\n✅ === {len(zim_files)} ARCHIVOS ZIM INSTALADOS ===\n")

        total_size = 0
        for zim_file in zim_files:
            try:
                size_gb = zim_file.stat().st_size / (1024**3)
                total_size += zim_file.stat().st_size
                print(f"📄 {zim_file.name}")
                print(f"   Tamaño: {size_gb:.2f} GB")
                print()
            except Exception as e:
                print(f"⚠️ Error leyendo {zim_file.name}: {e}")

        print(f"💾 Tamaño total: {total_size / (1024**3):.2f} GB\n")

    def download(self, zim_key: str, verbose: bool = True):
        """
        Descarga un archivo ZIM.

        Args:
            zim_key: Identificador del ZIM (ej: 'wikipedia_es')
            verbose: Mostrar progreso detallado
        """
        if zim_key not in ZIM_SOURCES:
            print(f"❌ ZIM '{zim_key}' no encontrado")
            print("\nUsa --list para ver opciones disponibles")
            return False

        info = ZIM_SOURCES[zim_key]
        url = info['url']
        filename = url.split('/')[-1]
        filepath = self.zim_dir / filename

        # Verificar si ya existe
        if filepath.exists():
            print(f"✅ {filename} ya existe")
            return True

        print(f"\n📥 Descargando {info['name']}...")
        print(f"⏱️  Tamaño aproximado: {info['size']}")
        print(f"📍 Destino: {filepath}\n")

        try:
            # Descargar con barra de progreso
            response = requests.get(url, stream=True)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=1024*1024):  # 1MB chunks
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)

                        if total_size and verbose:
                            percent = (downloaded / total_size) * 100
                            print(f"⏳ Progreso: {percent:.1f}% ({downloaded/(1024**3):.2f}GB / {total_size/(1024**3):.2f}GB)", end='\r')

            print(f"\n✅ Descargado: {filename} ({filepath.stat().st_size / (1024**3):.2f} GB)")
            self._update_manifest(filename, zim_key, info)
            return True

        except Exception as e:
            print(f"❌ Error descargando {filename}: {e}")
            if filepath.exists():
                filepath.unlink()
            return False

    def download_all(self):
        """Descarga todos los archivos ZIM recomendados."""
        recommended = [
            "wikipedia_es_mini",  # Comienza con la versión mini
            "wiktionary_es",
            "wikiquote_es"
        ]

        print("📚 Descargando archivos ZIM recomendados para soberanía...")
        print("Nota: Esto puede tomar varias horas\n")

        success_count = 0
        for zim_key in recommended:
            if self.download(zim_key):
                success_count += 1
            print()

        print(f"✅ Descargas completadas: {success_count}/{len(recommended)}")

    def _update_manifest(self, filename: str, zim_key: str, info: Dict):
        """Actualiza el archivo manifest.json."""
        try:
            if self.manifest_file.exists():
                with open(self.manifest_file, 'r') as f:
                    manifest = json.load(f)
            else:
                manifest = {}

            manifest[zim_key] = {
                "filename": filename,
                "name": info['name'],
                "description": info['description'],
                "downloaded": True
            }

            with open(self.manifest_file, 'w') as f:
                json.dump(manifest, f, indent=2)

        except Exception as e:
            print(f"⚠️ Error actualizando manifest: {e}")

    def create_test_zim(self):
        """Crea un archivo ZIM de prueba (metadatos vacío) para testing."""
        test_file = self.zim_dir / "test_wikipedia.zim"

        if test_file.exists():
            print(f"✅ Archivo de prueba ya existe: {test_file}")
            return

        print("🧪 Creando archivo ZIM de prueba para testing...")

        # Crear archivo binario mínimo
        with open(test_file, 'wb') as f:
            # Escribir header ZIM mínimo (48 bytes)
            f.write(b'ZIM\x04')  # Magic number
            f.write(b'\x00' * 44)  # Padding para header mínimo

        print(f"✅ Archivo de prueba creado: {test_file}")
        print("   Nota: Este es un stub. Para funcionalidad real, descarga archivos reales con --download")


def main():
    parser = argparse.ArgumentParser(
        description="Gestor de archivos ZIM para Cerebro v3.0",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python setup_zim_files.py --list              # Ver archivos disponibles
  python setup_zim_files.py --installed         # Ver instalados
  python setup_zim_files.py --download wikipedia_es_mini
  python setup_zim_files.py --all               # Descargar recomendados
  python setup_zim_files.py --test              # Crear archivo de prueba
        """
    )

    parser.add_argument('--list', action='store_true', help='Listar ZIM disponibles')
    parser.add_argument('--installed', action='store_true', help='Listar ZIM instalados')
    parser.add_argument('--download', metavar='ZIM_ID', help='Descargar un archivo ZIM específico')
    parser.add_argument('--all', action='store_true', help='Descargar todos los recomendados')
    parser.add_argument('--test', action='store_true', help='Crear archivo ZIM de prueba')
    parser.add_argument('--dir', default='./data/zim_files', help='Directorio de ZIM files')

    args = parser.parse_args()

    manager = ZIMManager(args.dir)

    if args.list:
        manager.list_available()
    elif args.installed:
        manager.list_installed()
    elif args.download:
        manager.download(args.download)
    elif args.all:
        manager.download_all()
    elif args.test:
        manager.create_test_zim()
    else:
        print("ℹ️ Usa --help para ver opciones disponibles")
        manager.list_installed()


if __name__ == "__main__":
    main()