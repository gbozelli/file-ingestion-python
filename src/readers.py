"""
Módulo de Ingestão: Leitura de múltiplos formatos de arquivo.
Converte arquivos .csv, .txt, .xlsx, .docx para um formato normalizado (lista de linhas).
"""

import csv
import os
from typing import List
from pathlib import Path


class FileReader:
    """Leitor unificado para múltiplos formatos de arquivo."""
    
    @staticmethod
    def read_txt(filepath: str) -> List[str]:
        """Lê arquivo .txt e retorna lista de linhas."""
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
        return lines
    
    @staticmethod
    def read_csv(filepath: str, delimiter: str = None) -> List[str]:
        """
        Lê arquivo .csv e retorna lista de linhas concatenadas.
        Se delimiter é None, tenta detectar automaticamente.
        """
        lines = []
        
        # Tentar diferentes delimitadores
        delimiters = delimiter if delimiter else [',', ';', '\t', '|']
        if isinstance(delimiters, str):
            delimiters = [delimiters]
        
        for delim in delimiters:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f, delimiter=delim)
                    rows = list(reader)
                    
                    if rows:
                        # Concatena cada linha com ' | ' como separador
                        lines = [' | '.join(str(cell).strip() for cell in row if cell.strip()) 
                                for row in rows if any(cell.strip() for cell in row)]
                        
                        # Se conseguiu ler com sucesso, retorna
                        if lines:
                            return lines
            except Exception:
                continue
        
        return lines
    
    @staticmethod
    def read_xlsx(filepath: str) -> List[str]:
        """Lê arquivo .xlsx usando openpyxl."""
        try:
            from openpyxl import load_workbook
        except ImportError:
            raise ImportError("openpyxl não instalado. Instale com: pip install openpyxl")
        
        lines = []
        wb = load_workbook(filepath)
        ws = wb.active
        
        for row in ws.iter_rows(values_only=True):
            row_str = ' | '.join(str(cell).strip() for cell in row 
                                if cell is not None and str(cell).strip())
            if row_str:
                lines.append(row_str)
        
        return lines
    
    @staticmethod
    def read_docx(filepath: str) -> List[str]:
        """Lê arquivo .docx usando python-docx."""
        try:
            from docx import Document
        except ImportError:
            raise ImportError("python-docx não instalado. Instale com: pip install python-docx")
        
        lines = []
        doc = Document(filepath)
        
        # Extrair parágrafos
        for para in doc.paragraphs:
            if para.text.strip():
                lines.append(para.text.strip())
        
        # Extrair tabelas
        for table in doc.tables:
            for row in table.rows:
                row_str = ' | '.join(cell.text.strip() for cell in row.cells 
                                    if cell.text.strip())
                if row_str:
                    lines.append(row_str)
        
        return lines
    
    @staticmethod
    def read_file(filepath: str, delimiter: str = None) -> List[str]:
        """
        Função principal que detecta o formato e lê o arquivo.
        
        Args:
            filepath: Caminho do arquivo
            delimiter: Delimitador personalizado (opcional)
        
        Returns:
            Lista de linhas normalizadas
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Arquivo não encontrado: {filepath}")
        
        ext = Path(filepath).suffix.lower()
        
        print(f"📖 Lendo arquivo: {filepath}")
        print(f"   Formato detectado: {ext}")
        
        if ext == '.txt':
            lines = FileReader.read_txt(filepath)
        elif ext == '.csv':
            lines = FileReader.read_csv(filepath, delimiter)
        elif ext in ['.xlsx', '.xls']:
            lines = FileReader.read_xlsx(filepath)
        elif ext in ['.docx', '.doc']:
            lines = FileReader.read_docx(filepath)
        else:
            raise ValueError(f"Formato não suportado: {ext}")
        
        print(f"   ✅ {len(lines)} linhas lidas\n")
        return lines
