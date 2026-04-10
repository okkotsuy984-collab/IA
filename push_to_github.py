#!/usr/bin/env python3
"""
🚀 Script de Subida a GitHub - Cerebro v3.0

Este script te guía para subir el proyecto a GitHub con autenticación segura.
"""

import os
import sys
import subprocess
import getpass
from pathlib import Path

def run_command(cmd, cwd=None):
    """Ejecuta un comando y retorna el resultado."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"❌ Error ejecutando: {cmd}")
        print(f"Error: {e.stderr}")
        return None

def main():
    print("🚀 SUBIDA DE CEREBRO V3.0 A GITHUB")
    print("=" * 50)

    # Verificar directorio
    project_dir = Path(__file__).parent
    if not (project_dir / ".git").exists():
        print("❌ No se encuentra repositorio git")
        return 1

    os.chdir(project_dir)

    # Verificar estado
    print("\n📊 Verificando estado del repositorio...")
    status = run_command("git status --porcelain")
    if status:
        print(f"⚠️  Hay cambios sin commitear: {len(status.splitlines())} archivos")
        print("Por favor, haz commit de todos los cambios primero.")
        return 1

    # Verificar remote
    print("\n🔗 Verificando remote...")
    remote = run_command("git remote get-url origin")
    expected = "https://github.com/okkotsuy984-collab/IA.git"

    if remote != expected:
        print(f"🔄 Configurando remote: {expected}")
        run_command(f"git remote set-url origin {expected}")

    print("✅ Remote configurado correctamente")

    # Configurar credenciales
    print("\n🔑 CONFIGURACIÓN DE AUTENTICACIÓN")
    print("-" * 40)
    print("Para subir a GitHub necesitas un Personal Access Token:")
    print()
    print("1. Ve a: https://github.com/settings/tokens")
    print("2. Crea un nuevo token (classic)")
    print("3. Selecciona permisos: 'repo' (acceso completo a repositorios)")
    print("4. Copia el token generado")
    print()

    token = getpass.getpass("🔐 Pega tu Personal Access Token: ").strip()

    if not token:
        print("❌ Token vacío")
        return 1

    # Configurar credenciales temporalmente
    print("\n🔄 Configurando credenciales...")

    # Usar credential helper para esta sesión
    username = input("👤 Tu nombre de usuario de GitHub: ").strip()

    if not username:
        print("❌ Nombre de usuario vacío")
        return 1

    # Configurar credenciales para esta sesión
    env = os.environ.copy()
    env['GIT_ASKPASS'] = 'echo'
    env['GIT_USERNAME'] = username
    env['GIT_PASSWORD'] = token

    print("\n📤 Subiendo a GitHub...")

    try:
        # Hacer push con credenciales
        result = subprocess.run(
            ["git", "push", "-u", "origin", "main"],
            cwd=project_dir,
            env=env,
            capture_output=True,
            text=True,
            check=True
        )

        print("✅ ¡ÉXITO! Proyecto subido a GitHub")
        print(f"📍 URL: https://github.com/okkotsuy984-collab/IA")
        print()
        print("🎉 ¡Cerebro v3.0 con soberanía integral está ahora en GitHub!")

        return 0

    except subprocess.CalledProcessError as e:
        print(f"❌ Error en push: {e.stderr}")

        if "Repository not found" in e.stderr:
            print("💡 El repositorio no existe o no tienes acceso.")
            print("   Asegúrate de que el repositorio existe y eres colaborador.")
        elif "Authentication failed" in e.stderr:
            print("💡 El token es inválido o no tiene permisos suficientes.")
            print("   Verifica que el token tenga permisos 'repo'.")
        elif "Permission denied" in e.stderr:
            print("💡 No tienes permisos para subir a este repositorio.")

        return 1

if __name__ == "__main__":
    exit_code = main()
    input("\nPresiona Enter para salir...")
    sys.exit(exit_code)
