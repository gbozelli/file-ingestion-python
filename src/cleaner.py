"""
Módulo de Limpeza e Validação: Higieniza dados extraídos e marca campos problemáticos.
"""

import re
from typing import Dict, List, Tuple


class DataCleaner:
    """Valida e higieniza dados extraídos."""
    
    EMAIL_REGEX = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    STATES = {
        'SP', 'RJ', 'MG', 'BA', 'PE', 'RS', 'CE', 'PR', 'PA', 'GO', 'MA',
        'SC', 'PB', 'ES', 'PI', 'RN', 'AL', 'MT', 'MS', 'DF', 'AC', 'AM',
        'AP', 'RO', 'RR', 'TO'
    }
    
    MIN_NAME_LENGTH = 3
    MIN_ADDRESS_LENGTH = 5
    MIN_EMAIL_LENGTH = 5
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Remove espaços extras, caracteres especiais desnecessários."""
        if not text:
            return ''
        
        # Remover espaços múltiplos
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remover caracteres de controle
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        
        return text
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """
        Valida email.
        
        Returns:
            (é_válido, email_limpo_ou_mensagem)
        """
        if not email:
            return False, 'não usável'
        
        email_clean = DataCleaner.clean_text(email)
        
        if len(email_clean) < DataCleaner.MIN_EMAIL_LENGTH:
            return False, 'não usável'
        
        if not re.match(DataCleaner.EMAIL_REGEX, email_clean):
            return False, 'não usável'
        
        return True, email_clean
    
    @staticmethod
    def validate_state(state: str) -> Tuple[bool, str]:
        """
        Valida estado (UF).
        
        Returns:
            (é_válido, estado_limpo_ou_mensagem)
        """
        if not state:
            return False, 'não usável'
        
        state_clean = state.strip().upper()
        
        if state_clean not in DataCleaner.STATES:
            return False, 'não usável'
        
        return True, state_clean
    
    @staticmethod
    def validate_name(name: str) -> Tuple[bool, str]:
        """
        Valida nome.
        
        Returns:
            (é_válido, nome_limpo_ou_mensagem)
        """
        if not name:
            return False, 'não usável'
        
        name_clean = DataCleaner.clean_text(name)
        
        if len(name_clean) < DataCleaner.MIN_NAME_LENGTH:
            return False, 'não usável'
        
        # Verificar se tem pelo menos uma letra
        if not re.search(r'[a-zA-Zàáâãäåèéêëìíîïòóôõöùúûü]', name_clean):
            return False, 'não usável'
        
        return True, name_clean
    
    @staticmethod
    def validate_address(address: str) -> Tuple[bool, str]:
        """
        Valida endereço.
        
        Returns:
            (é_válido, endereço_limpo_ou_mensagem)
        """
        if not address:
            return False, 'não usável'
        
        address_clean = DataCleaner.clean_text(address)
        
        if len(address_clean) < DataCleaner.MIN_ADDRESS_LENGTH:
            return False, 'não usável'
        
        # Verificar se tem caracteres alfabéticos
        if not re.search(r'[a-zA-Zàáâãäåèéêëìíîïòóôõöùúûü0-9]', address_clean):
            return False, 'não usável'
        
        return True, address_clean
    
    @staticmethod
    def clean_entities(entities: Dict[str, str]) -> Dict[str, Tuple[bool, str]]:
        """
        Limpa e valida todos os campos.
        
        Args:
            entities: Dicionário com campos extraídos
        
        Returns:
            Dicionário com (é_válido, valor_ou_mensagem) para cada campo
        """
        cleaned = {
            'name': DataCleaner.validate_name(entities.get('name', '')),
            'address': DataCleaner.validate_address(entities.get('address', '')),
            'email': DataCleaner.validate_email(entities.get('email', '')),
            'state': DataCleaner.validate_state(entities.get('state', ''))
        }
        
        return cleaned
    
    @staticmethod
    def get_output_values(cleaned_entities: Dict[str, Tuple[bool, str]]) -> Dict[str, str]:
        """
        Extrai apenas os valores finais de cleaned_entities.
        Mantém "não usável" para campos inválidos.
        
        Returns:
            Dicionário com valores finais (ou 'não usável')
        """
        output = {}
        for field, (is_valid, value) in cleaned_entities.items():
            output[field] = value
        
        return output
    
    @staticmethod
    def create_output_line(cleaned_values: Dict[str, str]) -> str:
        """
        Cria linha de output no formato: nome | endereço | email | estado
        """
        name = cleaned_values.get('name', 'não usável')
        address = cleaned_values.get('address', 'não usável')
        email = cleaned_values.get('email', 'não usável')
        state = cleaned_values.get('state', 'não usável')
        
        return f"{name} | {address} | {email} | {state}"
    
    @staticmethod
    def check_is_valid_record(cleaned_entities: Dict[str, Tuple[bool, str]]) -> bool:
        """
        Verifica se o registro tem pelo menos 3 campos válidos.
        Isso garante que não haja linhas completamente inúteis.
        """
        valid_count = sum(1 for is_valid, _ in cleaned_entities.values() if is_valid)
        return valid_count >= 3
    
    @staticmethod
    def get_validation_report(cleaned_entities: Dict[str, Tuple[bool, str]]) -> Dict[str, str]:
        """
        Gera um relatório de validação para logging/debugging.
        """
        report = {
            'name_status': 'válido' if cleaned_entities['name'][0] else 'inválido',
            'address_status': 'válido' if cleaned_entities['address'][0] else 'inválido',
            'email_status': 'válido' if cleaned_entities['email'][0] else 'inválido',
            'state_status': 'válido' if cleaned_entities['state'][0] else 'inválido',
            'record_usable': 'sim' if DataCleaner.check_is_valid_record(cleaned_entities) else 'não',
        }
        return report
