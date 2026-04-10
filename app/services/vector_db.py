"""
Sistema de Memoria Vectorial - Cerebro v3.0

Implementa memoria vectorial inteligente usando ChromaDB para
embeddings de documentos, código y conversaciones.

Características:
- Embeddings locales con sentence-transformers
- Búsqueda semántica de documentos
- Memoria conversacional persistente
- Integración con archivos (PDF, DOCX, código)
"""

import logging
import os
import json
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import hashlib
import uuid

try:
    import chromadb
    from chromadb.config import Settings
    HAS_CHROMADB = True
except ImportError:
    HAS_CHROMADB = False
    logging.warning("chromadb no instalado. Instala: pip install chromadb")

try:
    from sentence_transformers import SentenceTransformer
    HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    HAS_SENTENCE_TRANSFORMERS = False
    logging.warning("sentence-transformers no instalado. Instala: pip install sentence-transformers")

# Procesamiento de documentos
try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

logger = logging.getLogger(__name__)


class LocalEmbedder:
    """Generador de embeddings local usando sentence-transformers."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Inicializa el embedder.

        Args:
            model_name: Modelo de sentence-transformers
        """
        self.model_name = model_name
        self.model = None
        self.is_loaded = False

        if HAS_SENTENCE_TRANSFORMERS:
            try:
                self.model = SentenceTransformer(model_name)
                self.is_loaded = True
                logger.info(f"Embedder cargado: {model_name}")
            except Exception as e:
                logger.error(f"Error cargando embedder: {e}")

    def encode(self, texts: List[str]) -> Optional[List[List[float]]]:
        """
        Genera embeddings para lista de textos.

        Args:
            texts: Lista de textos

        Returns:
            Lista de embeddings o None si error
        """
        if not self.is_loaded or not self.model:
            logger.error("Embedder no cargado")
            return None

        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Error generando embeddings: {e}")
            return None

    def encode_single(self, text: str) -> Optional[List[float]]:
        """
        Genera embedding para un texto.

        Args:
            text: Texto a embeddar

        Returns:
            Embedding o None si error
        """
        result = self.encode([text])
        return result[0] if result else None


class DocumentProcessor:
    """Procesador de documentos para extracción de texto."""

    def __init__(self):
        self.supported_formats = {
            '.pdf': self._process_pdf,
            '.docx': self._process_docx,
            '.txt': self._process_txt,
            '.md': self._process_txt,
            '.py': self._process_txt,
            '.js': self._process_txt,
            '.html': self._process_txt,
            '.css': self._process_txt,
            '.json': self._process_txt,
            '.xml': self._process_txt,
        }

    def process_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Procesa archivo y extrae texto.

        Args:
            file_path: Ruta al archivo

        Returns:
            Dict con metadata y contenido, o None si error
        """
        path = Path(file_path)
        if not path.exists():
            logger.error(f"Archivo no existe: {file_path}")
            return None

        ext = path.suffix.lower()
        if ext not in self.supported_formats:
            logger.error(f"Formato no soportado: {ext}")
            return None

        try:
            processor = self.supported_formats[ext]
            content = processor(file_path)

            # Metadata
            metadata = {
                'file_path': str(path),
                'file_name': path.name,
                'file_size': path.stat().st_size,
                'file_type': ext,
                'last_modified': path.stat().st_mtime,
                'content_hash': self._get_file_hash(file_path)
            }

            return {
                'metadata': metadata,
                'content': content
            }

        except Exception as e:
            logger.error(f"Error procesando {file_path}: {e}")
            return None

    def _process_pdf(self, file_path: str) -> str:
        """Procesa archivo PDF."""
        if not HAS_PYMUPDF:
            raise ImportError("PyMuPDF no instalado para PDFs")

        text = ""
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text() + "\n"
        return text.strip()

    def _process_docx(self, file_path: str) -> str:
        """Procesa archivo DOCX."""
        if not HAS_DOCX:
            raise ImportError("python-docx no instalado para DOCX")

        doc = Document(file_path)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        return text.strip()

    def _process_txt(self, file_path: str) -> str:
        """Procesa archivos de texto."""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read().strip()

    def _get_file_hash(self, file_path: str) -> str:
        """Calcula hash SHA256 del archivo."""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()


class VectorMemoryService:
    """Servicio de memoria vectorial con ChromaDB."""

    def __init__(self,
                 persist_directory: str = "./data/chroma_db",
                 collection_name: str = "cerebro_memory"):
        """
        Inicializa el servicio de memoria vectorial.

        Args:
            persist_directory: Directorio para persistir datos
            collection_name: Nombre de la colección
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name

        self.client = None
        self.collection = None
        self.embedder = LocalEmbedder()
        self.doc_processor = DocumentProcessor()

        self._initialize_chroma()

    def _initialize_chroma(self):
        """Inicializa ChromaDB."""
        if not HAS_CHROMADB:
            logger.error("ChromaDB no disponible")
            return

        try:
            self.client = chromadb.PersistentClient(
                path=str(self.persist_directory),
                settings=Settings(anonymized_telemetry=False)
            )

            # Crear o obtener colección
            try:
                self.collection = self.client.get_collection(
                    name=self.collection_name,
                    embedding_function=None  # Usamos nuestro embedder
                )
            except ValueError:
                self.collection = self.client.create_collection(
                    name=self.collection_name,
                    embedding_function=None
                )

            logger.info(f"ChromaDB inicializado: {self.collection_name}")

        except Exception as e:
            logger.error(f"Error inicializando ChromaDB: {e}")

    def add_document(self,
                    content: str,
                    metadata: Dict[str, Any] = None,
                    doc_id: str = None) -> bool:
        """
        Agrega documento a la memoria vectorial.

        Args:
            content: Contenido del documento
            metadata: Metadata adicional
            doc_id: ID único del documento

        Returns:
            True si agregado exitosamente
        """
        if not self.collection or not self.embedder.is_loaded:
            logger.error("Sistema no inicializado")
            return False

        try:
            # Generar ID si no proporcionado
            if not doc_id:
                doc_id = str(uuid.uuid4())

            # Dividir en chunks si es muy largo
            chunks = self._chunk_text(content)
            embeddings = self.embedder.encode(chunks)

            if not embeddings:
                logger.error("Error generando embeddings")
                return False

            # Preparar datos
            ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
            metadatas = []
            documents = []

            for i, chunk in enumerate(chunks):
                chunk_metadata = metadata.copy() if metadata else {}
                chunk_metadata.update({
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'doc_id': doc_id,
                    'content_length': len(chunk)
                })
                metadatas.append(chunk_metadata)
                documents.append(chunk)

            # Agregar a colección
            self.collection.add(
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

            logger.info(f"Documento agregado: {doc_id} ({len(chunks)} chunks)")
            return True

        except Exception as e:
            logger.error(f"Error agregando documento: {e}")
            return False

    def add_file(self, file_path: str, custom_metadata: Dict[str, Any] = None) -> bool:
        """
        Procesa y agrega archivo a la memoria vectorial.

        Args:
            file_path: Ruta al archivo
            custom_metadata: Metadata adicional

        Returns:
            True si agregado exitosamente
        """
        processed = self.doc_processor.process_file(file_path)
        if not processed:
            return False

        # Combinar metadata
        metadata = processed['metadata']
        if custom_metadata:
            metadata.update(custom_metadata)

        return self.add_document(
            content=processed['content'],
            metadata=metadata,
            doc_id=processed['metadata']['content_hash']
        )

    def search(self,
              query: str,
              n_results: int = 5,
              where: Dict[str, Any] = None) -> Optional[List[Dict[str, Any]]]:
        """
        Busca en la memoria vectorial.

        Args:
            query: Consulta de búsqueda
            n_results: Número de resultados
            where: Filtros de metadata

        Returns:
            Lista de resultados o None si error
        """
        if not self.collection or not self.embedder.is_loaded:
            logger.error("Sistema no inicializado")
            return None

        try:
            # Generar embedding de la query
            query_embedding = self.embedder.encode_single(query)
            if not query_embedding:
                return None

            # Buscar
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where
            )

            # Formatear resultados
            formatted_results = []
            for i in range(len(results['documents'])):
                result = {
                    'document': results['documents'][i],
                    'metadata': results['metadatas'][i],
                    'distance': results['distances'][i] if 'distances' in results else None,
                    'id': results['ids'][i]
                }
                formatted_results.append(result)

            logger.info(f"Búsqueda completada: {len(formatted_results)} resultados")
            return formatted_results

        except Exception as e:
            logger.error(f"Error en búsqueda: {e}")
            return None

    def add_conversation(self,
                        user_message: str,
                        ai_response: str,
                        session_id: str = "default") -> bool:
        """
        Agrega conversación a la memoria.

        Args:
            user_message: Mensaje del usuario
            ai_response: Respuesta de la IA
            session_id: ID de la sesión

        Returns:
            True si agregado exitosamente
        """
        conversation_text = f"Usuario: {user_message}\nIA: {ai_response}"

        metadata = {
            'type': 'conversation',
            'session_id': session_id,
            'timestamp': str(uuid.uuid1()),  # UUID con timestamp
            'user_message': user_message,
            'ai_response': ai_response
        }

        return self.add_document(conversation_text, metadata)

    def search_conversations(self,
                           query: str,
                           session_id: str = None,
                           n_results: int = 5) -> Optional[List[Dict[str, Any]]]:
        """
        Busca en conversaciones.

        Args:
            query: Consulta
            session_id: Filtrar por sesión
            n_results: Número de resultados

        Returns:
            Resultados de búsqueda
        """
        where = {'type': 'conversation'}
        if session_id:
            where['session_id'] = session_id

        return self.search(query, n_results, where)

    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Divide texto en chunks con overlap.

        Args:
            text: Texto a dividir
            chunk_size: Tamaño máximo del chunk
            overlap: Overlap entre chunks

        Returns:
            Lista de chunks
        """
        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size

            # Si no es el último chunk, buscar límite de palabra
            if end < len(text):
                # Buscar último espacio dentro del chunk
                last_space = text.rfind(' ', start, end)
                if last_space > start:
                    end = last_space

            chunk = text[start:end].strip()
            if chunk:  # Evitar chunks vacíos
                chunks.append(chunk)

            # Avanzar con overlap
            start = end - overlap

        return chunks

    def get_stats(self) -> Dict[str, Any]:
        """Estadísticas de la memoria vectorial."""
        if not self.collection:
            return {'status': 'not_initialized'}

        try:
            count = self.collection.count()
            return {
                'status': 'active',
                'total_documents': count,
                'collection_name': self.collection_name,
                'persist_directory': str(self.persist_directory),
                'embedder_loaded': self.embedder.is_loaded,
                'embedder_model': self.embedder.model_name if self.embedder.is_loaded else None
            }
        except Exception as e:
            return {'status': 'error', 'error': str(e)}

    def clear_collection(self) -> bool:
        """Limpia toda la colección."""
        if not self.collection:
            return False

        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                embedding_function=None
            )
            logger.info("Colección limpiada")
            return True
        except Exception as e:
            logger.error(f"Error limpiando colección: {e}")
            return False


# Instancia global
vector_memory = VectorMemoryService()


def search_vector_memory(query: str, **kwargs) -> Optional[List[Dict[str, Any]]]:
    """
    Función de conveniencia para búsqueda en memoria vectorial.

    Args:
        query: Consulta de búsqueda
        **kwargs: Parámetros adicionales

    Returns:
        Resultados de búsqueda
    """
    return vector_memory.search(query, **kwargs)


def add_to_vector_memory(content: str, **kwargs) -> bool:
    """
    Función de conveniencia para agregar a memoria vectorial.

    Args:
        content: Contenido a agregar
        **kwargs: Parámetros adicionales

    Returns:
        True si agregado exitosamente
    """
    return vector_memory.add_document(content, **kwargs)