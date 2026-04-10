#!/bin/bash
# Script para descargar archivos ZIM mínimos para testing rápido
# Compatible con bash/zsh en Linux/Mac y PowerShell en Windows

set -e

ZIM_DIR="data/zim_files"
SMALL_WIKI_URL="https://download.kiwix.org/release/wikipedia/wikipedia_en_100_maxi.zim"
WIKTIONARY_URL="https://download.kiwix.org/release/wiktionary/wiktionary_en_all.zim"

# Crear directorio
mkdir -p "$ZIM_DIR"

echo "🧠 CEREBRO V3.0 - Descargador de Archivos ZIM"
echo "=================================================="
echo ""

# Opción 1: Descargar Wikipedia en español mini (20GB)
echo "📚 Opción 1: Wikipedia en español (sin imágenes) - ~20GB"
echo "   URL: https://download.kiwix.org/release/wikipedia/wikipedia_es_all_mini.zim"
echo ""

# Opción 2: Descargar Wiktionary (pequeño)
echo "📖 Opción 2: Wiktionary (diccionario) - ~500MB"
echo "   URL: https://download.kiwix.org/release/wiktionary/wiktionary_es_all.zim"
echo ""

# Opción 3: Descargar Stack Overflow (para desarrolladores)
echo "💻 Opción 3: Stack Overflow - ~60GB"
echo "   URL: https://download.kiwix.org/release/stack-overflow/stack-overflow_en_all.zim"
echo ""

echo "💡 CONSEJO: Usa setup_zim_files.py para una experiencia mejor"
echo "            python setup_zim_files.py --list"
echo ""

read -p "Descargar con wget/curl? (s/n): " choice

if [[ "$choice" != "s" ]]; then
    echo "Cancelado. Para descargar manualmente:"
    echo "  wget -O $ZIM_DIR/wikipedia_es_all_mini.zim https://download.kiwix.org/release/wikipedia/wikipedia_es_all_mini.zim"
    exit 0
fi

echo "Nota: Esta descarga puede tomar horas según tu conexión."
echo "Considera usar setup_zim_files.py que es más robusto."
