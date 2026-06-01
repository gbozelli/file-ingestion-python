"""
Package: file-ingestion-python
Módulos para limpeza e processamento de dados estruturados em múltiplos formatos.
"""

__version__ = '1.0.0'
__author__ = 'Data Engineering Team'

from .readers import FileReader
from .orientation_detector import OrientationDetector
from .extractor import EntityExtractor
from .cleaner import DataCleaner
from .pipeline import DataCleaningPipeline

__all__ = [
    'FileReader',
    'OrientationDetector',
    'EntityExtractor',
    'DataCleaner',
    'DataCleaningPipeline'
]
