"""
Demostración de Módulos Avanzados - Cerebro v3.0

Este script muestra cómo usar todos los servicios avanzados
implementados en Cerebro v3.0:
- Audio & Voz
- Análisis de Código
- Análisis de Datos
- Sistema de Plugins
- Agentes Especializados
"""

import logging
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def demo_audio_services():
    """Demostración de servicios de audio."""
    print("\n" + "="*60)
    print("🎙️  DEMOSTRACIÓN: Audio & Voz")
    print("="*60)

    try:
        from app.core.service_integration import service_integration

        si = service_integration

        # 1. Transcribir audio
        print("\n1️⃣  Transcribiendo audio...")
        # result = si.transcribe_audio('sample_audio.mp3')
        # print(f"   Transcripción: {result['text']}")

        # 2. Sintetizar texto a voz
        print("\n2️⃣  Generando voz desde texto...")
        audio_file = si.synthesize_speech(
            "Hola, soy Cerebro. Gracias por usar los módulos avanzados.",
            language='es'
        )
        if audio_file:
            print(f"   ✅ Audio generado: {audio_file}")

        # 3. Analizar características de audio
        print("\n3️⃣  Analizando características de audio...")
        # features = si.analyze_audio('sample_audio.wav')
        # print(f"   MFCC: {features['mfcc']}")

        print("\n✅ Demo de Audio completada")

    except ImportError as e:
        print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_code_analysis():
    """Demostración de análisis de código."""
    print("\n" + "="*60)
    print("📝 DEMOSTRACIÓN: Análisis de Código")
    print("="*60)

    try:
        from app.core.service_integration import service_integration

        si = service_integration

        # Crear archivo de ejemplo
        test_file = "/tmp/test_example.py"
        test_code = '''
def bad_function(password="mypassword123"):
    """Función con credenciales hardcodeadas."""
    import os
    result = eval(input("Enter code: "))
    return result

class VeryLongClassWithManyMethodsAndFeatures:
    def very_long_method_with_many_lines(self):
        x = 1
        y = 2
        z = 3
        # ... más código ...
        return x + y + z
'''

        Path(test_file).write_text(test_code)
        print(f"✅ Archivo de prueba creado: {test_file}\n")

        # 1. Analizar código
        print("1️⃣  Analizando código...")
        analysis = si.analyze_code(test_file)
        if analysis:
            print(f"   Issues encontrados: {len(analysis.get('issues', []))}")
            for issue in analysis.get('issues', [])[:3]:
                print(f"   - {issue.get('severity')}: {issue.get('message')}")

        # 2. Generar tests
        print("\n2️⃣  Generando tests...")
        tests = si.generate_tests(test_file)
        if tests:
            print(f"   ✅ {len(tests.split('def test'))} tests generados")

        # 3. Analizar repositorio (si existe)
        print("\n3️⃣  Análisis de repositorio...")
        repo_analysis = si.analyze_repository('app/')
        if repo_analysis:
            print(f"   Archivos analizados: {repo_analysis.get('files_analyzed')}")
            print(f"   Issues totales: {repo_analysis.get('total_issues')}")

        print("\n✅ Demo de Code Analysis completada")

    except ImportError as e:
        print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_analytics():
    """Demostración de análisis de datos."""
    print("\n" + "="*60)
    print("📊 DEMOSTRACIÓN: Análisis de Datos")
    print("="*60)

    try:
        from app.core.service_integration import service_integration
        import pandas as pd

        si = service_integration

        # Crear Dataset de ejemplo
        print("1️⃣  Creando dataset de ejemplo...")
        df = pd.DataFrame({
            'edad': [25, 30, 35, 40, 45, 50, 200],  # 200 es outlier
            'salario': [30000, 45000, 60000, 75000, 90000, 105000, 50000],
            'experiencia': [1, 3, 5, 7, 10, 15, 20],
            'satisfaccion': [7, 8, 9, 8, 9, 8, 1]  # 1 es anomalía
        })

        # Guardar CSV
        csv_file = "/tmp/sample_data.csv"
        df.to_csv(csv_file, index=False)
        print(f"   ✅ Dataset guardado: {csv_file}\n")

        # 1. Cargar datos
        print("2️⃣  Cargando datos...")
        loaded_df = si.load_data(csv_file)
        if loaded_df is not None:
            print(f"   Forma: {loaded_df.shape}")
            print(f"   Columnas: {list(loaded_df.columns)}")

        # 2. Análisis completo
        print("\n3️⃣  Ejecutando análisis completo...")
        analysis = si.analyze_data()
        if analysis:
            stats = analysis.get('descriptive', {})
            print(f"   Columnas: {len(stats.get('columns', []))}")
            missing = stats.get('missing_values', {})
            print(f"   Valores faltantes: {sum(missing.values())}")

        # 3. Detectar anomalías
        print("\n4️⃣  Detectando anomalías...")
        anomalies = si.detect_anomalies()
        if anomalies:
            print(f"   Anomalías detectadas: {anomalies.get('anomalies_count')}")
            print(f"   Porcentaje: {anomalies.get('anomaly_percentage')}")

        # 4. Entrenar modelo
        print("\n5️⃣  Entrenando modelo de predicción...")
        # Preparar datos
        X = loaded_df[['edad', 'experiencia']].values
        y = loaded_df['salario'].values

        metrics = si.train_ml_model(
            'regressor',
            X=X,
            y=y,
            name='salary_predictor'
        )
        if metrics:
            print(f"   Modelo: {metrics.get('type')}")
            print(f"   RMSE: {metrics.get('rmse'):.2f}")

        print("\n✅ Demo de Analytics completada")

    except ImportError as e:
        print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_plugins():
    """Demostración de sistema de plugins."""
    print("\n" + "="*60)
    print("🔌 DEMOSTRACIÓN: Sistema de Plugins")
    print("="*60)

    try:
        from app.core.service_integration import service_integration

        si = service_integration

        # 1. Inicializar sistema
        print("1️⃣  Inicializando sistema de plugins...")
        si.initialize()
        print("   ✅ Plugins inicializados")

        # 2. Listar plugins
        print("\n2️⃣  Plugins disponibles:")
        plugins = si.list_plugins()
        if plugins:
            for name, status in plugins.items():
                enabled = "✅" if status.get('enabled') else "❌"
                print(f"   {enabled} {name} (v{status.get('version')})")
        else:
            print("   (No hay plugins cargados actualmente)")

        # 3. Cargar plugin de ejemplo
        print("\n3️⃣  Cargando plugins personalizados...")
        # Crear directorio de plugins si no existe
        Path('plugins').mkdir(exist_ok=True)
        print("   ✅ Directorio de plugins listo en: plugins/")

        # 4. Crear ejemplo de plugin
        plugin_example = '''
from app.services.plugin_manager import PluginInterface

class ExamplePlugin(PluginInterface):
    name = "Example Plugin"
    version = "0.1.0"
    author = "Demo"
    description = "Plugin de ejemplo"
    
    def initialize(self):
        return True
    
    def execute(self, message="Hello"):
        return {"message": message, "source": self.name}
'''

        plugin_file = Path('plugins/example_plugin.py')
        if not plugin_file.exists():
            plugin_file.write_text(plugin_example)
            print(f"   ✅ Plugin de ejemplo creado: {plugin_file}")

        print("\n✅ Demo de Plugins completada")

    except ImportError as e:
        print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_specialized_agents():
    """Demostración de agentes especializados."""
    print("\n" + "="*60)
    print("🤖 DEMOSTRACIÓN: Agentes Especializados")
    print("="*60)

    try:
        from app.core.service_integration import service_integration

        si = service_integration

        # 1. Listar agentes
        print("1️⃣  Agentes disponibles:")
        agents = si.list_agents()
        if agents:
            for agent_name in agents:
                print(f"   • {agent_name}")
        else:
            print("   (No hay agentes disponibles)")

        # 2. Cybersecurity Agent
        print("\n2️⃣  Agente de Ciberseguridad:")
        code_sample = '''
def login(username, password="hardcoded123"):
    import os
    eval(username)  # ¡Peligroso!
    return True
'''
        result = si.execute_agent('cybersecurity', 'assess_vulnerabilities', target=code_sample)
        if result:
            print(f"   Vulnerabilidades encontradas: {result.get('vulnerabilities_found')}")
            print(f"   Risk score: {result.get('risk_score')}/100")

        # 3. Code Assistant Agent
        print("\n3️⃣  Asistente de Código:")
        result = si.execute_agent('code_assistant', 'review', code=code_sample)
        if result:
            print(f"   Issues detectados: {result.get('issues_found', 0)}")
            print(f"   Quality score: {result.get('quality_score', 0)}/100")

        # 4. Research Agent
        print("\n4️⃣  Agente de Investigación:")
        result = si.execute_agent('research', 'search', query='machine learning')
        if result:
            print(f"   Resultados encontrados: {result.get('results_found', 0)}")

        # 5. Data Analyst Agent
        print("\n5️⃣  Agente de Análisis de Datos:")
        result = si.execute_agent('data_analyst', 'explore', data=[1, 2, 3, 4, 5])
        if result:
            print(f"   Análisis: {result.get('analysis_type')}")

        print("\n✅ Demo de Agentes Especializados completada")

    except ImportError as e:
        print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_integration():
    """Demostración de integración completa."""
    print("\n" + "="*60)
    print("🔗 DEMOSTRACIÓN: Integración Completa")
    print("="*60)

    try:
        from app.core.service_integration import service_integration

        si = service_integration

        # Ver estado de todos los servicios
        print("Estado de servicios disponibles:\n")
        status = si.get_service_status()

        for service_name, service_status in status.get('services', {}).items():
            if isinstance(service_status, dict):
                status_icon = "✅" if not service_status.get('error') else "❌"
                print(f"{status_icon} {service_name}")
                for key, value in service_status.items():
                    if key != 'error' and value is not None:
                        print(f"   • {key}: {value}")

        print(f"\nServicios activos: {', '.join(si.get_available_services())}")

        print("\n✅ Demo de Integración completada")

    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Ejecuta todas las demostraciones."""
    print("\n" + "="*60)
    print("🚀 DEMOSTRACIÓN COMPLETA: Cerebro v3.0 - Módulos Avanzados")
    print("="*60)

    # Ejecutar demos
    demo_audio_services()
    demo_code_analysis()
    demo_analytics()
    demo_plugins()
    demo_specialized_agents()
    demo_integration()

    print("\n" + "="*60)
    print("✅ TODAS LAS DEMOSTRACIONES COMPLETADAS")
    print("="*60)
    print("\nPróximos pasos:")
    print("1. Instalar dependencias: pip install -r requirements-advanced.txt")
    print("2. Leer documentación: ADVANCED_MODULES.md")
    print("3. Crear plugins personalizados en: plugins/")
    print("4. Integrar con orchestrator.py para uso en production")


if __name__ == "__main__":
    main()