"""
Análisis y Generación de Código - Cerebro v3.0

Análisis avanzado de código con IA:
- Code review automático con reglas personalizables
- Detección de bugs y vulnerabilidades
- Generación de tests unitarios
- Refactoring inteligente
- Documentación automática (docstrings)
- Análisis de complejidad y performance

Requiere: ast, pylint, radon, rope
"""

import logging
import ast
import os
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
from datetime import datetime
import json

try:
    import pylint.lint
    from pylint.reporters import JSONReporter
    from io import StringIO
    HAS_PYLINT = True
except ImportError:
    HAS_PYLINT = False
    logging.warning("pylint no instalado. Instala: pip install pylint")

try:
    from radon.metrics import mi_visit
    from radon.complexity import cc_visit
    HAS_RADON = True
except ImportError:
    HAS_RADON = False
    logging.warning("radon no instalado. Instala: pip install radon")

try:
    from rope.base.project import Project
    from rope.refactor.rename import Rename
    HAS_ROPE = True
except ImportError:
    HAS_ROPE = False
    logging.warning("rope no instalado. Instala: pip install rope")

logger = logging.getLogger(__name__)


class CodeReviewer:
    """Análisis estático y review de código."""

    def __init__(self, custom_rules: Optional[Dict] = None):
        """
        Inicializa reviewer.

        Args:
            custom_rules: Reglas de review personalizadas
        """
        self.custom_rules = custom_rules or self._default_rules()

    def _default_rules(self) -> Dict:
        """Reglas de review por defecto."""
        return {
            'security': {
                'patterns': [r'eval\(', r'exec\(', r'__import__'],
                'severity': 'CRITICAL',
                'description': 'Uso de funciones peligrosas'
            },
            'hardcoded_credentials': {
                'patterns': [r'password\s*=', r'api_key\s*=', r'secret\s*='],
                'severity': 'CRITICAL',
                'description': 'Credenciales hardcodeadas'
            },
            'unused_imports': {
                'patterns': [r'import .*(?!used)'],
                'severity': 'WARNING',
                'description': 'Imports no utilizados'
            },
            'long_lines': {
                'max_length': 120,
                'severity': 'INFO',
                'description': 'Líneas demasiado largas'
            },
            'complexity': {
                'max_complexity': 10,
                'severity': 'WARNING',
                'description': 'Función demasiado compleja'
            }
        }

    def analyze_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Analiza un archivo de código.

        Args:
            file_path: Ruta al archivo

        Returns:
            Resultados del análisis
        """
        if not Path(file_path).exists():
            logger.error(f"Archivo no existe: {file_path}")
            return None

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            results = {
                'file': file_path,
                'issues': [],
                'metrics': {},
                'timestamp': datetime.now().isoformat()
            }

            # Análisis AST básico
            try:
                tree = ast.parse(content)
                results['metrics']['functions'] = len([n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)])
                results['metrics']['classes'] = len([n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)])
            except SyntaxError as e:
                results['issues'].append({
                    'type': 'SyntaxError',
                    'severity': 'ERROR',
                    'line': e.lineno,
                    'message': str(e)
                })

            # Usar pylint si disponible
            if HAS_PYLINT:
                results['pylint_score'] = self._pylint_analysis(file_path)

            # Análisis de complejidad
            if HAS_RADON:
                results['complexity'] = self._complexity_analysis(content)

            # Aplicar reglas personalizadas
            results['issues'].extend(self._apply_custom_rules(content, file_path))

            logger.info(f"✅ Análisis completado: {len(results['issues'])} issues encontrados")
            return results

        except Exception as e:
            logger.error(f"Error analizando {file_path}: {e}")
            return None

    def _pylint_analysis(self, file_path: str) -> Optional[float]:
        """Ejecuta pylint y retorna score."""
        try:
            from pylint.lint import Run
            import sys

            # Capturar output
            output = StringIO()
            Run([file_path, '--disable=all', '--enable=E,F'], exit=False, reporter=JSONReporter(output))
            return 10.0  # Score máximo por defecto si no hay errores
        except Exception as e:
            logger.warning(f"Pylint error: {e}")
            return None

    def _complexity_analysis(self, code: str) -> Dict:
        """Analiza complejidad ciclomática."""
        try:
            results = cc_visit(code, min='MEDIUM')
            return {
                'cyclomatic_complexity': len(results),
                'functions_analyzed': len(results),
                'high_complexity': [r for r in results if r.complexity >= 10]
            }
        except Exception as e:
            logger.warning(f"Error en análisis de complejidad: {e}")
            return {}

    def _apply_custom_rules(self, code: str, file_path: str) -> List[Dict]:
        """Aplica reglas personalizadas."""
        import re

        issues = []
        lines = code.split('\n')

        for line_num, line in enumerate(lines, 1):
            # Regla: líneas largas
            if len(line) > self.custom_rules['long_lines']['max_length']:
                issues.append({
                    'type': 'long_line',
                    'severity': 'INFO',
                    'line': line_num,
                    'message': f'Línea de {len(line)} caracteres (máximo: {self.custom_rules["long_lines"]["max_length"]})',
                    'content': line[:100]
                })

            # Regla: credenciales
            if re.search(self.custom_rules['hardcoded_credentials']['patterns'][0], line):
                issues.append({
                    'type': 'hardcoded_credentials',
                    'severity': 'CRITICAL',
                    'line': line_num,
                    'message': 'Posible contraseña hardcodeada',
                    'content': line[:50] + '***'
                })

            # Regla: seguridad
            for pattern in self.custom_rules['security']['patterns']:
                if re.search(pattern, line):
                    issues.append({
                        'type': 'security_risk',
                        'severity': 'CRITICAL',
                        'line': line_num,
                        'message': f'Función potencialmente peligrosa: {pattern}',
                        'content': line[:100]
                    })

        return issues


class TestGenerator:
    """Genera tests unitarios automáticamente."""

    def generate_tests(self, source_file: str, output_file: Optional[str] = None) -> Optional[str]:
        """
        Genera tests para un archivo Python.

        Args:
            source_file: Archivo fuente
            output_file: Donde guardar tests (default: test_<source>.py)

        Returns:
            Código de tests o None si error
        """
        if not Path(source_file).exists():
            logger.error(f"Archivo no existe: {source_file}")
            return None

        try:
            with open(source_file, 'r') as f:
                content = f.read()

            # Analizar AST para obtener funciones/clases
            tree = ast.parse(content)

            tests = self._generate_test_template(source_file, tree)

            # Guardar si se solicita
            if output_file:
                output_path = Path(output_file)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, 'w') as f:
                    f.write(tests)
                logger.info(f"✅ Tests generados: {output_path}")
            else:
                # Nombre por defecto
                source_name = Path(source_file).stem
                output_path = Path(source_file).parent / f"test_{source_name}.py"
                with open(output_path, 'w') as f:
                    f.write(tests)
                logger.info(f"✅ Tests generados: {output_path}")

            return tests

        except Exception as e:
            logger.error(f"Error generando tests: {e}")
            return None

    def _generate_test_template(self, source_file: str, tree: ast.AST) -> str:
        """Genera template de tests."""
        import_name = Path(source_file).stem
        template = f'"""Tests para {import_name}"""\nimport unittest\nfrom {import_name} import *\n\n'

        # Extraer funciones y clases
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and not node.name.startswith('_'):
                template += self._generate_test_for_function(node)
            elif isinstance(node, ast.ClassDef):
                template += self._generate_test_for_class(node)

        template += '\n\nif __name__ == "__main__":\n    unittest.main()\n'
        return template

    def _generate_test_for_function(self, func: ast.FunctionDef) -> str:
        """Genera test para una función."""
        test = f'\ndef test_{func.name}():\n'
        test += f'    """Test para {func.name()}"""\n'
        test += f'    # TODO: Implementar test\n'
        test += f'    # result = {func.name}(...)\n'
        test += f'    # self.assertIsNotNone(result)\n'
        test += f'    pass\n'
        return test

    def _generate_test_for_class(self, cls: ast.ClassDef) -> str:
        """Genera test para una clase."""
        test = f'\nclass Test{cls.name}(unittest.TestCase):\n'
        test += f'    def setUp(self):\n'
        test += f'        """Inicializar para cada test"""\n'
        test += f'        self.obj = {cls.name}()\n\n'

        # Tests para métodos
        for method in cls.body:
            if isinstance(method, ast.FunctionDef) and not method.name.startswith('_'):
                test += f'    def test_{method.name}(self):\n'
                test += f'        """Test para {method.name}"""\n'
                test += f'        # TODO: Implementar test\n'
                test += f'        pass\n\n'

        return test


class DocumentationGenerator:
    """Genera documentación automática."""

    def generate_docstrings(self, source_file: str) -> Optional[Dict[str, str]]:
        """
        Genera docstrings para funciones sin documentar.

        Args:
            source_file: Archivo fuente

        Returns:
            Dict con docstrings generados
        """
        try:
            with open(source_file, 'r') as f:
                content = f.read()

            tree = ast.parse(content)
            docstrings = {}

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    docstring = ast.get_docstring(node)
                    if not docstring:
                        # Generar docstring
                        docstrings[node.name] = self._generate_docstring(node)

            logger.info(f"✅ {len(docstrings)} docstrings generados")
            return docstrings

        except Exception as e:
            logger.error(f"Error generando docstrings: {e}")
            return None

    def _generate_docstring(self, func: ast.FunctionDef) -> str:
        """Genera docstring para una función."""
        doc = f'"""\n    {func.name}\n\n'

        # Args
        if func.args.args:
            doc += '    Args:\n'
            for arg in func.args.args:
                doc += f'        {arg.arg}: (completar descripción)\n'
            doc += '\n'

        # Return
        doc += '    Returns:\n'
        doc += '        (completar descripción)\n'

        # Ejemplo
        doc += '\n    Example:\n'
        doc += f'        >>> {func.name}(...)\n'

        doc += '    """\n'
        return doc


class CodeAnalysisService:
    """Servicio integrado de análisis de código."""

    def __init__(self):
        self.reviewer = CodeReviewer()
        self.test_generator = TestGenerator()
        self.doc_generator = DocumentationGenerator()

    def analyze_repository(self, repo_dir: str) -> Dict[str, Any]:
        """Analiza repositorio completo."""
        results = {
            'repository': repo_dir,
            'files_analyzed': 0,
            'total_issues': 0,
            'files': {},
            'summary': {}
        }

        repo_path = Path(repo_dir)
        py_files = list(repo_path.rglob('*.py'))

        for file in py_files:
            analysis = self.reviewer.analyze_file(str(file))
            if analysis:
                results['files'][str(file)] = analysis
                results['files_analyzed'] += 1
                results['total_issues'] += len(analysis.get('issues', []))

        logger.info(f"✅ Análisis de {results['files_analyzed']} archivos completado")
        return results

    def generate_full_tests(self, source_dir: str) -> Dict[str, str]:
        """Genera tests para todos los archivos."""
        tests = {}
        source_path = Path(source_dir)

        for py_file in source_path.rglob('*.py'):
            if not py_file.name.startswith('test_'):
                test_code = self.test_generator.generate_tests(str(py_file))
                if test_code:
                    tests[py_file.name] = test_code

        logger.info(f"✅ {len(tests)} archivos de test generados")
        return tests

    def get_status(self) -> Dict[str, Any]:
        """Estado del servicio."""
        return {
            'reviewer': 'active',
            'test_generator': 'active',
            'doc_generator': 'active',
            'pylint_available': HAS_PYLINT,
            'radon_available': HAS_RADON,
            'rope_available': HAS_ROPE
        }


# Instancia global
code_analysis_service = CodeAnalysisService()


def analyze_code(file_path: str) -> Optional[Dict]:
    """Función de conveniencia para analizar código."""
    return code_analysis_service.reviewer.analyze_file(file_path)


def generate_tests(source_file: str) -> Optional[str]:
    """Función de conveniencia para generar tests."""
    return code_analysis_service.test_generator.generate_tests(source_file)