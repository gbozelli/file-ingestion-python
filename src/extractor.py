"""
Módulo de Extração de Entidades: Extrai nome, email, endereço e estado de textos bagunçados.
Usa Regex e heurísticas para identificar cada campo.
"""

import re
from typing import Dict, Tuple


class EntityExtractor:
    """Extrai entidades de linhas de texto desorganizadas."""
    
    EMAIL_REGEX = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    
    STATES = {
        'SP', 'RJ', 'MG', 'BA', 'PE', 'RS', 'CE', 'PR', 'PA', 'GO', 'MA',
        'SC', 'PB', 'ES', 'PI', 'RN', 'AL', 'MT', 'MS', 'DF', 'AC', 'AM',
        'AP', 'RO', 'RR', 'TO'
    }
    
    STATE_NAMES = {
        'PAULO': 'SP', 'SÃO PAULO': 'SP',
        'JANEIRO': 'RJ', 'RIO DE JANEIRO': 'RJ',
        'MINAS GERAIS': 'MG',
        'BAHIA': 'BA',
        'PERNAMBUCO': 'PE',
        'RIO GRANDE DO SUL': 'RS',
        'CEARÁ': 'CE',
        'PARANÁ': 'PR',
        'PARÁ': 'PA',
        'GOIÁS': 'GO',
        'MARANHÃO': 'MA',
        'SANTA CATARINA': 'SC',
        'PARAÍBA': 'PB',
        'ESPÍRITO SANTO': 'ES',
        'PIAUÍ': 'PI',
        'RIO GRANDE DO NORTE': 'RN',
        'ALAGOAS': 'AL',
        'MATO GROSSO': 'MT',
        'MATO GROSSO DO SUL': 'MS',
        'DISTRITO FEDERAL': 'DF',
        'ACRE': 'AC',
        'AMAZONAS': 'AM',
        'AMAPÁ': 'AP',
        'RONDÔNIA': 'RO',
        'RORAIMA': 'RR',
        'TOCANTINS': 'TO'
    }
    
    ADDRESS_KEYWORDS = [
        'rua', 'av', 'avenida', 'travessa', 'trav', 'pç', 'praça',
        'estr', 'estrada', 'rodovia', 'rod', 'beco', 'viela',
        'nº', 'no', 'número', 'apto', 'apt', 'bloco', 'lote',
        'bairro', 'quadra', 'qd', 'conjunto', 'cond', 'condomínio'
    ]
    
    @staticmethod
    def extract_email(text: str) -> str:
        """Extrai email usando Regex."""
        match = re.search(EntityExtractor.EMAIL_REGEX, text, re.IGNORECASE)
        return match.group(0).lower() if match else ''
    
    @staticmethod
    def extract_state(text: str) -> str:
        """Extrai estado (UF) usando múltiplas estratégias."""
        text_upper = text.upper()
        
        # Estratégia 1: Procura 2 letras maiúsculas isoladas
        matches = re.findall(r'(?:,\s*|^|\s|-)([A-Z]{2})(?:\s|,|$|\||\.)', text)
        for match in matches:
            if match in EntityExtractor.STATES:
                return match
        
        # Estratégia 2: Procura nomes de estados extensos
        for state_name, state_code in EntityExtractor.STATE_NAMES.items():
            if state_name in text_upper:
                return state_code
        
        return ''
    
    @staticmethod
    def extract_address(text: str, email: str = '', state: str = '') -> str:
        """
        Extrai endereço removendo email e estado.
        Procura por palavras-chave de endereço ou pega o bloco de texto mais longo.
        """
        # Remover email e estado do texto
        text_clean = text
        if email:
            text_clean = text_clean.replace(email, '')
        if state:
            text_clean = re.sub(rf'\b{state}\b', '', text_clean, flags=re.IGNORECASE)
        
        # Remover UFs por extenso
        for state_name in EntityExtractor.STATE_NAMES.keys():
            text_clean = re.sub(rf'\b{state_name}\b', '', text_clean, flags=re.IGNORECASE)
        
        # Procurar por palavras-chave de endereço
        text_clean = text_clean.strip()
        
        # Se houver palavras-chave de endereço, extrair bloco contendo elas
        text_lower = text_clean.lower()
        for keyword in EntityExtractor.ADDRESS_KEYWORDS:
            if keyword in text_lower:
                # Extrair a frase completa contendo o endereço
                match = re.search(rf'[a-zA-Z0-9àáâãäåèéêëìíîïòóôõöùúûü\s,.\-#/°º]+{keyword}[a-zA-Z0-9àáâãäåèéêëìíîïòóôõöùúûü\s,.\-#/°º]*',
                                 text_clean, re.IGNORECASE)
                if match:
                    return match.group(0).strip()
        
        # Se não encontrar palavras-chave, retornar o texto restante (pode ser endereço)
        return text_clean if text_clean else ''
    
    @staticmethod
    def extract_name(text: str, email: str = '', address: str = '', state: str = '') -> str:
        """
        Extrai nome removendo email, endereço e estado.
        Procura pelo primeiro bloco de texto alfabético.
        """
        text_clean = text
        
        # Remover entidades conhecidas
        if email:
            text_clean = text_clean.replace(email, '')
        if address:
            text_clean = text_clean.replace(address, '')
        if state:
            text_clean = re.sub(rf'\b{state}\b', '', text_clean, flags=re.IGNORECASE)
        
        # Remover UFs por extenso
        for state_name in EntityExtractor.STATE_NAMES.keys():
            text_clean = re.sub(rf'\b{state_name}\b', '', text_clean, flags=re.IGNORECASE)
        
        # Procurar primeira sequência de palavras (início com letra)
        match = re.search(r'[A-Za-zÀ-ÿ]+(?:\s+[A-Za-zÀ-ÿ]+)*', text_clean)
        
        if match:
            name = match.group(0).strip()
            # Filtrar nomes muito curtos ou com problemas
            if len(name) > 2:
                return name
        
        return ''
    
    @staticmethod
    def extract_entities(line: str, verbose: bool = False) -> Dict[str, str]:
        """
        Extrai todas as entidades de uma linha.
        
        Args:
            line: Linha de texto contendo dados bagunçados
            verbose: Se True, imprime logs de processamento
        
        Returns:
            Dicionário com campos: name, address, email, state
        """
        entities = {
            'name': '',
            'address': '',
            'email': '',
            'state': ''
        }
        
        # Extrair na ordem: email, estado, endereço, nome
        # (começar pelos mais fáceis de identificar)
        entities['email'] = EntityExtractor.extract_email(line)
        entities['state'] = EntityExtractor.extract_state(line)
        entities['address'] = EntityExtractor.extract_address(line, 
                                                             entities['email'], 
                                                             entities['state'])
        entities['name'] = EntityExtractor.extract_name(line, 
                                                       entities['email'],
                                                       entities['address'],
                                                       entities['state'])
        
        if verbose:
            print(f"  Linha: {line[:80]}...")
            for key, val in entities.items():
                print(f"    {key}: {val}")
        
        return entities
