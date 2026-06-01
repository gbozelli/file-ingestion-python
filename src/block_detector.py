"""
Módulo de Blocagem: Agrupa linhas que pertencem ao mesmo registro.
Útil para arquivos onde um registro pode estar espalhado em múltiplas linhas.
"""

from typing import List, Tuple
import re


class BlockDetector:
    """Detecta e agrupa blocos de linhas relacionadas ao mesmo registro."""
    
    @staticmethod
    def has_email_marker(line: str) -> bool:
        """Verifica se a linha contém email."""
        email_regex = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+'
        return bool(re.search(email_regex, line))
    
    @staticmethod
    def is_empty_or_junk(line: str) -> bool:
        """Verifica se a linha é vazia ou lixo óbvio."""
        line = line.strip()
        if not line or len(line) < 2:
            return True
        
        # Detectar lixo comum
        junk_patterns = [
            r'^xxx+',
            r'^lixo',
            r'^error',
            r'^null',
            r'^undefined',
            r'^[^\w\s@.,-]*$',  # Só caracteres especiais
        ]
        
        for pattern in junk_patterns:
            if re.match(pattern, line, re.IGNORECASE):
                return True
        
        return False
    
    @staticmethod
    def detect_record_boundaries(lines: List[str], use_email_anchoring: bool = True) -> List[Tuple[int, int]]:
        """
        Detecta limites de registros em uma lista de linhas.
        
        Args:
            lines: Lista de linhas
            use_email_anchoring: Se True, usa presença de email como âncora
        
        Returns:
            Lista de tuplas (start_idx, end_idx) indicando limite de cada registro
        """
        boundaries = []
        block_start = 0
        
        for idx in range(len(lines)):
            line = lines[idx]
            
            # Se encontra email ou linha vazia muito grande, marca como nova linha
            if use_email_anchoring and BlockDetector.has_email_marker(line) and idx > block_start:
                # Encerra bloco anterior
                boundaries.append((block_start, idx))
                block_start = idx
            
            # Se é linha vazia e temos conteúdo antes
            elif not line.strip() and idx > block_start:
                if not BlockDetector.is_empty_or_junk(''.join(lines[block_start:idx])):
                    boundaries.append((block_start, idx))
                    block_start = idx + 1
        
        # Adicionar último bloco
        if block_start < len(lines):
            boundaries.append((block_start, len(lines)))
        
        return boundaries
    
    @staticmethod
    def merge_block_lines(lines: List[str], block_indices: Tuple[int, int]) -> str:
        """
        Mescla linhas de um bloco em uma única string.
        
        Args:
            lines: Lista original de linhas
            block_indices: Tupla (start_idx, end_idx)
        
        Returns:
            String com linhas do bloco mescladas
        """
        start, end = block_indices
        block_lines = lines[start:end]
        
        # Remover linhas completamente vazias
        block_lines = [l for l in block_lines if l.strip()]
        
        if not block_lines:
            return ''
        
        # Mesclar linhas, detectando delimitadores
        merged = ' | '.join(block_lines)
        
        # Limpar delimitadores múltiplos
        merged = re.sub(r'\s*\|\s*', ' | ', merged)
        merged = re.sub(r'(\|){2,}', '|', merged)
        
        return merged
    
    @staticmethod
    def group_lines_by_blocks(lines: List[str], use_email_anchoring: bool = True) -> List[str]:
        """
        Agrupa linhas em blocos (registros).
        
        Args:
            lines: Lista de linhas
            use_email_anchoring: Se True, usa email como âncora de limite
        
        Returns:
            Lista de blocos (cada bloco é uma string)
        """
        boundaries = BlockDetector.detect_record_boundaries(lines, use_email_anchoring)
        
        blocks = []
        for boundary in boundaries:
            merged = BlockDetector.merge_block_lines(lines, boundary)
            if merged and not BlockDetector.is_empty_or_junk(merged):
                blocks.append(merged)
        
        return blocks
