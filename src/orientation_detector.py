"""
Módulo de Detecção de Orientação: Detecta se os dados estão em linhas ou colunas.
Inclui transposição automática se necessário.
"""

import re
from typing import List, Tuple


class OrientationDetector:
    """Detecta e corrige a orientação dos dados (linhas vs colunas)."""
    
    # Padrões âncora para detecção
    EMAIL_REGEX = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    STATES = {
        'SP', 'RJ', 'MG', 'BA', 'PE', 'RS', 'CE', 'PR', 'PA', 'GO', 'MA',
        'SC', 'PB', 'ES', 'PI', 'RN', 'AL', 'MT', 'MS', 'DF', 'AC', 'AM',
        'AP', 'RO', 'RR', 'TO'
    }
    
    @staticmethod
    def detect_emails(lines: List[str]) -> List[Tuple[int, str]]:
        """Detecta emails em linhas e retorna (index, email)."""
        results = []
        for idx, line in enumerate(lines):
            emails = re.findall(OrientationDetector.EMAIL_REGEX, line)
            for email in emails:
                results.append((idx, email))
        return results
    
    @staticmethod
    def detect_states(lines: List[str]) -> List[Tuple[int, str]]:
        """Detecta estados (UFs) em linhas e retorna (index, state)."""
        results = []
        for idx, line in enumerate(lines):
            # Procura por 2 letras maiúsculas isoladas ou após vírgula/espaço
            matches = re.findall(r'(?:,\s*|^|\s)([A-Z]{2})(?:\s|,|$|\|)', line)
            for match in matches:
                if match in OrientationDetector.STATES:
                    results.append((idx, match))
        return results
    
    @staticmethod
    def is_column_oriented(lines: List[str], threshold: float = 0.6) -> bool:
        """
        Detecta se os dados estão orientados em COLUNAS.
        
        Se muitos emails ou estados aparecerem no mesmo índice de linha,
        é provável que estejam em colunas (transpostos).
        
        Args:
            lines: Lista de linhas
            threshold: Proporção mínima para considerar como colunas (0-1)
        
        Returns:
            True se orientado em colunas, False se em linhas
        """
        emails = OrientationDetector.detect_emails(lines)
        states = OrientationDetector.detect_states(lines)
        
        if not emails or not states:
            return False
        
        # Contar quantos emails e estados aparecem no mesmo índice (coluna)
        email_indices = [e[0] for e in emails]
        state_indices = [s[0] for s in states]
        
        # Se mais de threshold dos emails estão no mesmo índice, é coluna
        if email_indices:
            most_common_email_idx = max(set(email_indices), key=email_indices.count)
            email_count = email_indices.count(most_common_email_idx)
            email_ratio = email_count / len(email_indices)
            
            if email_ratio >= threshold:
                return True
        
        # Se mais de threshold dos estados estão no mesmo índice, é coluna
        if state_indices:
            most_common_state_idx = max(set(state_indices), key=state_indices.count)
            state_count = state_indices.count(most_common_state_idx)
            state_ratio = state_count / len(state_indices)
            
            if state_ratio >= threshold:
                return True
        
        return False
    
    @staticmethod
    def transpose_lines_to_columns(lines: List[str]) -> List[str]:
        """
        Transpõe dados de múltiplas linhas para colunas.
        Útil quando os dados estão transpostos.
        
        Exemplo:
            Entrada: ['João | SP', 'SP | pedro@email.com', 'rua x | MG']
            Saída: ['João | SP | SP', 'rua x | MG | pedro@email.com']
        """
        # Dividir cada linha por delimitador comum
        rows = []
        for line in lines:
            cells = [cell.strip() for cell in line.split('|')]
            rows.append(cells)
        
        # Padronizar número de colunas
        max_cols = max(len(row) for row in rows) if rows else 0
        for row in rows:
            while len(row) < max_cols:
                row.append('')
        
        # Transpor: pegar cada coluna e transformar em linha
        transposed = []
        for col_idx in range(max_cols):
            col = [row[col_idx] for row in rows if col_idx < len(row)]
            transposed.append(' | '.join(c for c in col if c))
        
        return transposed
    
    @staticmethod
    def detect_and_correct_orientation(lines: List[str]) -> Tuple[List[str], str]:
        """
        Detecta a orientação e retorna os dados corrigidos.
        
        Returns:
            (linhas_corrigidas, orientação_detectada)
            onde orientação_detectada é 'linhas', 'colunas' ou 'desconhecida'
        """
        if not lines:
            return lines, 'desconhecida'
        
        is_column = OrientationDetector.is_column_oriented(lines)
        
        if is_column:
            corrected = OrientationDetector.transpose_lines_to_columns(lines)
            return corrected, 'colunas (transposto)'
        
        return lines, 'linhas'
