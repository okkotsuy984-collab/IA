"""
Módulo de Privacidad Avanzada - Cerebro v3.0

Implementa medidas de privacidad de nivel enterprise:
- Sanitización automática de logs
- Encriptación de datos sensibles
- Anonimización de información personal
- Políticas de retención de datos
- Modo ultra-privado
"""

import logging
import hashlib
import re
from typing import Any, Dict, Optional, Union
from pathlib import Path
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

logger = logging.getLogger(__name__)


class PrivacyManager:
    """Gestor central de privacidad y protección de datos."""

    def __init__(self, ultra_private: bool = False):
        """
        Inicializa el gestor de privacidad.

        Args:
            ultra_private: Si True, deshabilita todo logging no esencial
        """
        self.ultra_private = ultra_private
        self.encryption_key = self._generate_encryption_key()
        self.fernet = Fernet(self.encryption_key)

        # Patrones de datos sensibles
        self.sensitive_patterns = {
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            'phone': re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'),
            'ip_address': re.compile(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b'),
            'credit_card': re.compile(r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b'),
            'ssn': re.compile(r'\b\d{3}[-]?\d{2}[-]?\d{4}\b'),
            'api_key': re.compile(r'\b[A-Za-z0-9]{32,}\b'),  # Claves API genéricas
            'password': re.compile(r'password["\']?\s*[:=]\s*["\']([^"\']+)["\']', re.IGNORECASE),
            'token': re.compile(r'\b[A-Za-z0-9+/=]{20,}\b'),  # JWT tokens
        }

        logger.info("PrivacyManager inicializado" + (" (modo ultra-privado)" if ultra_private else ""))

    def _generate_encryption_key(self) -> bytes:
        """Genera clave de encriptación derivada de SECRET_KEY."""
        from config.settings import SECRET_KEY

        # Derivar clave usando PBKDF2
        salt = b'cerebro_privacy_salt_2024'
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(SECRET_KEY.encode()))
        return key

    def sanitize_text(self, text: str) -> str:
        """
        Sanitiza texto removiendo o enmascarando datos sensibles.

        Args:
            text: Texto a sanitizar

        Returns:
            Texto sanitizado
        """
        if not text:
            return text

        sanitized = text

        # Reemplazar emails
        sanitized = self.sensitive_patterns['email'].sub('[EMAIL_SANITIZED]', sanitized)

        # Reemplazar teléfonos
        sanitized = self.sensitive_patterns['phone'].sub('[PHONE_SANITIZED]', sanitized)

        # Reemplazar IPs (excepto localhost)
        def replace_ip(match):
            ip = match.group()
            if ip in ['127.0.0.1', 'localhost', '0.0.0.0']:
                return ip
            return '[IP_SANITIZED]'

        sanitized = self.sensitive_patterns['ip_address'].sub(replace_ip, sanitized)

        # Reemplazar tarjetas de crédito
        sanitized = self.sensitive_patterns['credit_card'].sub('[CREDIT_CARD_SANITIZED]', sanitized)

        # Reemplazar SSN
        sanitized = self.sensitive_patterns['ssn'].sub('[SSN_SANITIZED]', sanitized)

        # Reemplazar passwords
        sanitized = self.sensitive_patterns['password'].sub('password="[REDACTED]"', sanitized)

        # Reemplazar tokens largos (probablemente JWT)
        def replace_token(match):
            token = match.group()
            if len(token) > 50:  # Solo tokens largos
                return f"[TOKEN_{len(token)}CHARS_SANITIZED]"
            return token

        sanitized = self.sensitive_patterns['token'].sub(replace_token, sanitized)

        return sanitized

    def encrypt_data(self, data: Union[str, bytes]) -> str:
        """
        Encripta datos sensibles para almacenamiento.

        Args:
            data: Datos a encriptar

        Returns:
            Datos encriptados en base64
        """
        if isinstance(data, str):
            data = data.encode()

        encrypted = self.fernet.encrypt(data)
        return base64.urlsafe_b64encode(encrypted).decode()

    def decrypt_data(self, encrypted_data: str) -> str:
        """
        Desencripta datos previamente encriptados.

        Args:
            encrypted_data: Datos encriptados en base64

        Returns:
            Datos desencriptados
        """
        try:
            encrypted = base64.urlsafe_b64decode(encrypted_data)
            decrypted = self.fernet.decrypt(encrypted)
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Error desencriptando datos: {e}")
            return "[DECRYPTION_FAILED]"

    def hash_pii(self, pii_data: str) -> str:
        """
        Crea hash irreversible de datos personales identificables.

        Args:
            pii_data: Datos PII a hashear

        Returns:
            Hash SHA256
        """
        return hashlib.sha256(pii_data.encode()).hexdigest()

    def should_log(self, level: int, message: str) -> bool:
        """
        Determina si un mensaje debe ser logueado basado en configuración de privacidad.

        Args:
            level: Nivel de logging
            message: Mensaje a evaluar

        Returns:
            True si debe loguearse
        """
        if self.ultra_private:
            # En modo ultra-privado, solo logs críticos
            return level >= logging.ERROR

        # En modo normal, permitir INFO y superiores, pero sanitizar
        return level >= logging.INFO

    def create_privacy_filter(self) -> logging.Filter:
        """
        Crea filtro de logging que sanitiza mensajes automáticamente.

        Returns:
            Filtro de logging
        """
        class PrivacyFilter(logging.Filter):
            def __init__(self, privacy_manager):
                super().__init__()
                self.privacy_manager = privacy_manager

            def filter(self, record):
                # Sanitizar el mensaje
                if hasattr(record, 'msg'):
                    record.msg = self.privacy_manager.sanitize_text(str(record.msg))

                # Sanitizar args si existen
                if hasattr(record, 'args') and record.args:
                    record.args = tuple(
                        self.privacy_manager.sanitize_text(str(arg)) for arg in record.args
                    )

                # Verificar si debe loguearse
                return self.privacy_manager.should_log(record.levelno, str(record.msg))

        return PrivacyFilter(self)

    def setup_privacy_logging(self):
        """Configura logging con filtros de privacidad."""
        # Obtener root logger
        root_logger = logging.getLogger()

        # Agregar filtro de privacidad a todos los handlers
        privacy_filter = self.create_privacy_filter()

        for handler in root_logger.handlers:
            handler.addFilter(privacy_filter)

        # Configurar logger de seguridad con sanitización extra
        security_logger = logging.getLogger("security_audit")
        security_logger.addFilter(privacy_filter)

        logger.info("Filtros de privacidad aplicados a logging")

    def data_retention_policy(self, data_type: str) -> int:
        """
        Define políticas de retención de datos por tipo.

        Args:
            data_type: Tipo de dato ('chat_history', 'logs', 'user_data')

        Returns:
            Días de retención
        """
        policies = {
            'chat_history': 365,  # 1 año
            'logs': 90,          # 3 meses
            'user_data': 2555,   # 7 años (GDPR)
            'temp_files': 7,     # 1 semana
            'cache': 30,         # 1 mes
        }

        return policies.get(data_type, 30)  # Default 30 días

    def anonymize_user_data(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Anonimiza datos de usuario para analytics o logs.

        Args:
            user_data: Datos del usuario

        Returns:
            Datos anonimizados
        """
        anonymized = user_data.copy()

        # Hashear identificadores personales
        if 'email' in anonymized:
            anonymized['email_hash'] = self.hash_pii(anonymized['email'])
            del anonymized['email']

        if 'username' in anonymized:
            anonymized['user_hash'] = self.hash_pii(anonymized['username'])
            del anonymized['username']

        # Mantener solo metadatos no identificables
        safe_fields = {'created_at', 'last_login', 'user_hash', 'email_hash', 'preferences'}
        anonymized = {k: v for k, v in anonymized.items() if k in safe_fields}

        return anonymized

    def privacy_audit(self) -> Dict[str, Any]:
        """
        Realiza auditoría de privacidad del sistema.

        Returns:
            Reporte de auditoría
        """
        audit = {
            'ultra_private_mode': self.ultra_private,
            'encryption_enabled': True,
            'logging_sanitized': True,
            'data_retention_policies': {
                'chat_history': f"{self.data_retention_policy('chat_history')} días",
                'logs': f"{self.data_retention_policy('logs')} días",
                'user_data': f"{self.data_retention_policy('user_data')} días",
            },
            'sensitive_patterns_detected': len(self.sensitive_patterns),
            'recommendations': []
        }

        # Verificar configuración
        if not self.ultra_private:
            audit['recommendations'].append(
                "Considera activar modo ultra-privado para máxima privacidad"
            )

        # Verificar logs
        log_files = list(Path('.').glob('*.log'))
        if log_files:
            audit['recommendations'].append(
                f"Logs encontrados: {[f.name for f in log_files]}. "
                "Asegúrate de que estén sanitizados"
            )

        return audit


# Instancia global
privacy_manager = PrivacyManager(ultra_private=os.getenv('ULTRA_PRIVATE', 'false').lower() == 'true')

# Aplicar configuración de privacidad al importar
privacy_manager.setup_privacy_logging()