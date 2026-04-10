"""
Procesamiento y Análisis de Datos - Cerebro v3.0

Procesamiento avanzado de datos locales con IA:
- Carga de múltiples formatos (CSV, JSON, Parquet, Excel)
- Análisis descriptivo y estadístico
- Visualización de datos
- Entrenamiento de modelos ML locales (scikit-learn)
- Detección de anomalías (Isolation Forest)
- Pipelines ETL personalizables
- Feature engineering automático

Requiere: pandas, numpy, scikit-learn, plotly, openpyxl
"""

import logging
import json
from typing import Dict, Any, Optional, List, Tuple, Union
from pathlib import Path
from datetime import datetime

try:
    import pandas as pd
    import numpy as np
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False
    logging.warning("pandas/numpy no instalado. Instala: pip install pandas numpy")

try:
    from sklearn.preprocessing import StandardScaler, MinMaxScaler
    from sklearn.decomposition import PCA
    from sklearn.ensemble import IsolationForest
    from sklearn.model_selection import train_test_split
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
    from sklearn.metrics import accuracy_score, mean_squared_error, classification_report
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False
    logging.warning("scikit-learn no instalado. Instala: pip install scikit-learn")

try:
    import plotly.graph_objects as go
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False
    logging.warning("plotly no instalado. Instala: pip install plotly")

logger = logging.getLogger(__name__)


class DataLoader:
    """Carga datos de múltiples formatos."""

    SUPPORTED_FORMATS = ['csv', 'json', 'parquet', 'xlsx', 'xls', 'tsv']

    @staticmethod
    def load(file_path: str, **kwargs) -> Optional[pd.DataFrame]:
        """
        Carga datos automáticamente detectando formato.

        Args:
            file_path: Ruta al archivo
            **kwargs: Parámetros adicionales para pandas

        Returns:
            DataFrame o None
        """
        if not HAS_PANDAS:
            logger.error("pandas no disponible")
            return None

        path = Path(file_path)
        if not path.exists():
            logger.error(f"Archivo no existe: {file_path}")
            return None

        try:
            file_ext = path.suffix.lower()[1:]

            if file_ext == 'csv':
                df = pd.read_csv(file_path, **kwargs)
            elif file_ext == 'json':
                df = pd.read_json(file_path, **kwargs)
            elif file_ext == 'parquet':
                df = pd.read_parquet(file_path, **kwargs)
            elif file_ext in ['xlsx', 'xls']:
                df = pd.read_excel(file_path, **kwargs)
            elif file_ext == 'tsv':
                df = pd.read_csv(file_path, sep='\t', **kwargs)
            else:
                logger.error(f"Formato no soportado: {file_ext}")
                return None

            logger.info(f"✅ Datos cargados: {df.shape[0]} filas x {df.shape[1]} columnas")
            return df

        except Exception as e:
            logger.error(f"Error cargando datos: {e}")
            return None

    @staticmethod
    def save(df: pd.DataFrame, file_path: str, format: str = 'csv', **kwargs) -> bool:
        """Guarda DataFrame en archivo."""
        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)

            if format == 'csv':
                df.to_csv(file_path, index=False, **kwargs)
            elif format == 'json':
                df.to_json(file_path, **kwargs)
            elif format == 'parquet':
                df.to_parquet(file_path, **kwargs)
            elif format in ['xlsx', 'xls']:
                df.to_excel(file_path, index=False, **kwargs)
            else:
                logger.error(f"Formato no soportado: {format}")
                return False

            logger.info(f"✅ Datos guardados: {file_path}")
            return True

        except Exception as e:
            logger.error(f"Error guardando datos: {e}")
            return False


class DataAnalyzer:
    """Análisis descriptivo y estadístico."""

    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.df = df
        self.stats = {}

    def set_data(self, df: pd.DataFrame):
        """Establece DataFrame a analizar."""
        self.df = df

    def descriptive_stats(self) -> Optional[Dict[str, Any]]:
        """Calcula estadísticas descriptivas."""
        if self.df is None:
            logger.error("No hay datos cargados")
            return None

        try:
            stats = {
                'shape': self.df.shape,
                'columns': self.df.columns.tolist(),
                'dtypes': self.df.dtypes.to_dict(),
                'missing_values': self.df.isnull().sum().to_dict(),
                'duplicates': self.df.duplicated().sum(),
                'numeric_stats': {}
            }

            # Estadísticas para columnas numéricas
            numeric_cols = self.df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                stats['numeric_stats'][col] = {
                    'mean': float(self.df[col].mean()),
                    'median': float(self.df[col].median()),
                    'std': float(self.df[col].std()),
                    'min': float(self.df[col].min()),
                    'max': float(self.df[col].max()),
                    'q25': float(self.df[col].quantile(0.25)),
                    'q75': float(self.df[col].quantile(0.75)),
                    'skewness': float(self.df[col].skew()),
                    'kurtosis': float(self.df[col].kurtosis())
                }

            # Estadísticas para columnas categóricas
            categorical_cols = self.df.select_dtypes(include=['object']).columns
            for col in categorical_cols:
                stats['categorical_stats'] = {
                    col: self.df[col].value_counts().to_dict()
                }

            logger.info(f"✅ Análisis descriptivo completado")
            return stats

        except Exception as e:
            logger.error(f"Error en análisis descriptivo: {e}")
            return None

    def correlation_analysis(self) -> Optional[Dict]:
        """Analiza correlaciones entre variables."""
        if self.df is None:
            return None

        try:
            numeric_df = self.df.select_dtypes(include=[np.number])
            corr_matrix = numeric_df.corr()

            # Encontrar correlaciones altas
            high_corr = {}
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    corr_val = corr_matrix.iloc[i, j]
                    if abs(corr_val) > 0.7:
                        col1 = corr_matrix.columns[i]
                        col2 = corr_matrix.columns[j]
                        high_corr[f"{col1}-{col2}"] = float(corr_val)

            logger.info(f"✅ {len(high_corr)} correlaciones altas encontradas")
            return {
                'correlation_matrix': corr_matrix.to_dict(),
                'high_correlations': high_corr
            }

        except Exception as e:
            logger.error(f"Error en análisis de correlación: {e}")
            return None


class FeatureEngineer:
    """Ingeniería de features automática."""

    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.df = df

    def scale_features(self, method: str = 'standard', cols: Optional[List] = None) -> Optional[pd.DataFrame]:
        """
        Normaliza features.

        Args:
            method: 'standard' o 'minmax'
            cols: Columnas a normalizar (default: todas numéricas)

        Returns:
            DataFrame escalado
        """
        if self.df is None or not HAS_SKLEARN:
            return None

        try:
            df_scaled = self.df.copy()

            # Seleccionar columnas numéricas
            if cols is None:
                cols = self.df.select_dtypes(include=[np.number]).columns.tolist()

            scaler = StandardScaler() if method == 'standard' else MinMaxScaler()
            df_scaled[cols] = scaler.fit_transform(self.df[cols])

            logger.info(f"✅ Features escaladas: {len(cols)} columnas")
            return df_scaled

        except Exception as e:
            logger.error(f"Error escalando features: {e}")
            return None

    def reduce_dimensionality(self, n_components: int = 2) -> Optional[Tuple]:
        """
        Reduce dimensionalidad con PCA.

        Returns:
            (matriz reducida, componentes principales, varianza explicada)
        """
        if not HAS_SKLEARN:
            return None

        try:
            numeric_df = self.df.select_dtypes(include=[np.number])
            pca = PCA(n_components=n_components)
            reduced = pca.fit_transform(numeric_df)

            logger.info(f"✅ Dimensionalidad reducida a {n_components} componentes")
            logger.info(f"   Varianza explicada: {pca.explained_variance_ratio_.sum():.2%}")

            return (reduced, pca.components_, pca.explained_variance_ratio_)

        except Exception as e:
            logger.error(f"Error en reducción de dimensionalidad: {e}")
            return None


class AnomalyDetector:
    """Detección de anomalías con Isolation Forest."""

    def __init__(self, contamination: float = 0.1):
        """
        Inicializa detector.

        Args:
            contamination: Proporción esperada de anomalías
        """
        self.contamination = contamination
        self.detector = None

    def detect_anomalies(self, df: pd.DataFrame, cols: Optional[List] = None) -> Optional[Dict[str, Any]]:
        """
        Detecta anomalías.

        Args:
            df: DataFrame
            cols: Columnas a analizar

        Returns:
            Dict con anomalías detectadas
        """
        if not HAS_SKLEARN:
            logger.error("scikit-learn no disponible")
            return None

        try:
            numeric_df = df.select_dtypes(include=[np.number])
            if cols:
                numeric_df = numeric_df[cols]

            self.detector = IsolationForest(contamination=self.contamination, random_state=42)
            predictions = self.detector.fit_predict(numeric_df)

            anomalies = numeric_df[predictions == -1]
            normal = numeric_df[predictions == 1]

            logger.info(f"✅ {len(anomalies)} anomalías detectadas de {len(df)} registros")

            return {
                'total_records': len(df),
                'anomalies_count': len(anomalies),
                'anomaly_percentage': f"{len(anomalies)/len(df)*100:.2f}%",
                'anomaly_indices': anomalies.index.tolist(),
                'anomaly_details': anomalies.to_dict(orient='records')[:10]  # Primeras 10
            }

        except Exception as e:
            logger.error(f"Error detectando anomalías: {e}")
            return None


class MLModels:
    """Entrenamiento de modelos ML locales."""

    def __init__(self):
        self.models = {}

    def train_classifier(self, X, y, test_size: float = 0.2, name: str = 'classifier') -> Optional[Dict]:
        """
        Entrena un clasificador.

        Returns:
            Métricas de entrenamiento
        """
        if not HAS_SKLEARN:
            return None

        try:
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)

            model = RandomForestClassifier(n_estimators=100, random_state=42)
            model.fit(X_train, y_train)

            # Predicciones
            y_pred = model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)

            self.models[name] = {
                'model': model,
                'type': 'classifier',
                'accuracy': accuracy,
                'trained_at': datetime.now().isoformat()
            }

            logger.info(f"✅ Modelo '{name}' entrenado con accuracy: {accuracy:.2%}")

            return {
                'name': name,
                'type': 'RandomForestClassifier',
                'accuracy': accuracy,
                'classification_report': classification_report(y_test, y_pred, output_dict=True),
                'feature_importance': dict(zip(range(X.shape[1]), model.feature_importances_.tolist()))
            }

        except Exception as e:
            logger.error(f"Error entrenando clasificador: {e}")
            return None

    def train_regressor(self, X, y, test_size: float = 0.2, name: str = 'regressor') -> Optional[Dict]:
        """Entrena un regresor."""
        if not HAS_SKLEARN:
            return None

        try:
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)

            model = RandomForestRegressor(n_estimators=100, random_state=42)
            model.fit(X_train, y_train)

            y_pred = model.predict(X_test)
            mse = mean_squared_error(y_test, y_pred)
            rmse = np.sqrt(mse)

            self.models[name] = {
                'model': model,
                'type': 'regressor',
                'rmse': rmse,
                'trained_at': datetime.now().isoformat()
            }

            logger.info(f"✅ Modelo '{name}' entrenado con RMSE: {rmse:.4f}")

            return {
                'name': name,
                'type': 'RandomForestRegressor',
                'rmse': rmse,
                'mse': mse,
                'feature_importance': dict(zip(range(X.shape[1]), model.feature_importances_.tolist()))
            }

        except Exception as e:
            logger.error(f"Error entrenando regresor: {e}")
            return None

    def predict(self, model_name: str, X) -> Optional[np.ndarray]:
        """Realiza predicción con modelo guardado."""
        if model_name not in self.models:
            logger.error(f"Modelo no encontrado: {model_name}")
            return None

        try:
            model = self.models[model_name]['model']
            predictions = model.predict(X)
            return predictions
        except Exception as e:
            logger.error(f"Error en predicción: {e}")
            return None


class AnalyticsService:
    """Servicio integrado de análisis de datos."""

    def __init__(self):
        self.loader = DataLoader()
        self.analyzer = DataAnalyzer()
        self.engineer = FeatureEngineer()
        self.anomaly_detector = AnomalyDetector()
        self.ml_models = MLModels()
        self.current_df = None

    def load_data(self, file_path: str) -> Optional[pd.DataFrame]:
        """Carga datos."""
        self.current_df = self.loader.load(file_path)
        if self.current_df is not None:
            self.analyzer.set_data(self.current_df)
            self.engineer.df = self.current_df
        return self.current_df

    def analyze(self) -> Optional[Dict[str, Any]]:
        """Ejecuta análisis completo."""
        if self.current_df is None:
            logger.error("No hay datos cargados")
            return None

        results = {
            'timestamp': datetime.now().isoformat(),
            'descriptive': self.analyzer.descriptive_stats(),
            'correlation': self.analyzer.correlation_analysis(),
            'anomalies': self.anomaly_detector.detect_anomalies(self.current_df)
        }

        logger.info(f"✅ Análisis completo ejecutado")
        return results

    def get_status(self) -> Dict[str, Any]:
        """Estado del servicio."""
        return {
            'data_loaded': self.current_df is not None,
            'data_shape': self.current_df.shape if self.current_df is not None else None,
            'pandas_available': HAS_PANDAS,
            'sklearn_available': HAS_SKLEARN,
            'plotly_available': HAS_PLOTLY,
            'loaded_models': len(self.ml_models.models)
        }


# Instancia global
analytics_service = AnalyticsService()


def load_data(file_path: str) -> Optional[pd.DataFrame]:
    """Función de conveniencia para cargar datos."""
    return analytics_service.load_data(file_path)


def analyze_data() -> Optional[Dict]:
    """Función de conveniencia para analizar datos."""
    return analytics_service.analyze()