#!/usr/bin/env python3
"""
Demo de Privacidad Avanzada - Cerebro v3.0

Muestra cómo funciona el sistema de privacidad:
- Sanitización de logs
- Encriptación de datos sensibles
- Anonimización de PII
- Modo ultra-privado
"""

import logging
import os
from app.utils.privacy_manager import privacy_manager

# Configurar logging básico
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

def demo_sanitization():
    """Demuestra sanitización de datos sensibles."""
    print("🧹 DEMO: Sanitización de Datos Sensibles")
    print("=" * 50)

    # Texto con datos sensibles
    sensitive_text = """
    Usuario: john.doe@example.com
    Teléfono: 555-123-4567
    IP: 192.168.1.100
    Token: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
    Password: "mySecretPass123"
    """

    print("Texto original:")
    print(sensitive_text)
    print("\nTexto sanitizado:")
    print(privacy_manager.sanitize_text(sensitive_text))
    print()

def demo_encryption():
    """Demuestra encriptación/desencriptación."""
    print("🔐 DEMO: Encriptación de Datos")
    print("=" * 50)

    sensitive_data = "Esta es información muy sensible que debe protegerse"

    print(f"Datos originales: {sensitive_data}")

    # Encriptar
    encrypted = privacy_manager.encrypt_data(sensitive_data)
    print(f"Datos encriptados: {encrypted}")

    # Desencriptar
    decrypted = privacy_manager.decrypt_data(encrypted)
    print(f"Datos desencriptados: {decrypted}")
    print()

def demo_anonymization():
    """Demuestra anonimización de datos de usuario."""
    print("🎭 DEMO: Anonimización de Datos PII")
    print("=" * 50)

    user_data = {
        "username": "john_doe",
        "email": "john.doe@example.com",
        "created_at": "2024-01-15",
        "last_login": "2024-12-09",
        "preferences": {"theme": "dark", "language": "es"}
    }

    print("Datos originales del usuario:")
    for k, v in user_data.items():
        print(f"  {k}: {v}")

    anonymized = privacy_manager.anonymize_user_data(user_data)
    print("\nDatos anonimizados:")
    for k, v in anonymized.items():
        print(f"  {k}: {v}")
    print()

def demo_privacy_audit():
    """Demuestra auditoría de privacidad."""
    print("🔍 DEMO: Auditoría de Privacidad")
    print("=" * 50)

    audit = privacy_manager.privacy_audit()

    print("Estado de privacidad del sistema:")
    for key, value in audit.items():
        if key != 'recommendations':
            print(f"  {key}: {value}")

    if audit['recommendations']:
        print("\nRecomendaciones:")
        for rec in audit['recommendations']:
            print(f"  • {rec}")
    print()

def demo_ultra_private():
    """Demuestra modo ultra-privado."""
    print("🚫 DEMO: Modo Ultra-Privado")
    print("=" * 50)

    # Crear instancia ultra-privada
    from app.utils.privacy_manager import PrivacyManager
    ultra_privacy = PrivacyManager(ultra_private=True)

    print("Modo ultra-privado activado - solo logs de ERROR y superiores")
    print(f"Debe loguearse INFO? {ultra_privacy.should_log(logging.INFO, 'Mensaje de info')}")
    print(f"Debe loguearse ERROR? {ultra_privacy.should_log(logging.ERROR, 'Mensaje de error')}")
    print()

def main():
    """Ejecuta todas las demos."""
    print("🛡️ CEREBRO v3.0 - DEMO DE PRIVACIDAD AVANZADA")
    print("=" * 60)
    print()

    # Verificar modo actual
    ultra_mode = os.getenv('ULTRA_PRIVATE', 'false').lower() == 'true'
    print(f"Modo ultra-privado: {'ACTIVADO' if ultra_mode else 'DESACTIVADO'}")
    print()

    demo_sanitization()
    demo_encryption()
    demo_anonymization()
    demo_privacy_audit()
    demo_ultra_private()

    print("✅ Demo completada. Tu sistema está protegido con privacidad de nivel enterprise!")

if __name__ == "__main__":
    main()