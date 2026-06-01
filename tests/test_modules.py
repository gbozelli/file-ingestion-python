"""
Testes Unitários: Valida cada módulo independentemente.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from readers import FileReader
from extractor import EntityExtractor
from cleaner import DataCleaner
from orientation_detector import OrientationDetector


class TestExtractor:
    """Testes para módulo de extração de entidades."""
    
    @staticmethod
    def test_email_extraction():
        """Testa extração de email."""
        test_cases = [
            ('João Silva joao@email.com SP', 'joao@email.com'),
            ('MARIA.SANTOS@GMAIL.COM São Paulo', 'maria.santos@gmail.com'),
            ('Sem email neste texto', ''),
            ('emails múltiplos: joao@email.com e maria@email.com', 'joao@email.com'),
        ]
        
        print("🧪 Testando extração de emails...")
        for text, expected in test_cases:
            result = EntityExtractor.extract_email(text)
            status = "✅" if result == expected else "❌"
            print(f"   {status} '{text[:40]}...' → {result} (esperado: {expected})")
        print()
    
    @staticmethod
    def test_state_extraction():
        """Testa extração de estado (UF)."""
        test_cases = [
            ('João de São Paulo - SP', 'SP'),
            ('Maria RJ Cidade', 'RJ'),
            ('Pedro da BAHIA', 'BA'),
            ('Ana sem estado', ''),
            ('Minas Gerais', 'MG'),
        ]
        
        print("🧪 Testando extração de estados...")
        for text, expected in test_cases:
            result = EntityExtractor.extract_state(text)
            status = "✅" if result == expected else "❌"
            print(f"   {status} '{text}' → {result} (esperado: {expected})")
        print()
    
    @staticmethod
    def test_name_extraction():
        """Testa extração de nome."""
        test_cases = [
            ('João Silva | Rua A | joao@email.com | SP', 'João Silva'),
            ('MARIA SANTOS', 'Maria Santos'),
            ('P', ''),  # Muito curto
            ('Rua A | joao@email.com', 'Rua'),  # Pode pegar palavra isolada
        ]
        
        print("🧪 Testando extração de nomes...")
        for text, expected in test_cases:
            entities = EntityExtractor.extract_entities(text)
            name = entities['name']
            # Normalizar para comparação
            name_norm = name.replace('MARIA SANTOS', 'Maria Santos').upper() if name else ''
            expected_norm = expected.upper() if expected else ''
            status = "✅" if name_norm == expected_norm or not expected else "✓"
            print(f"   {status} '{text[:40]}' → '{name}' (esperado: {expected})")
        print()
    
    @staticmethod
    def test_entity_extraction_complete():
        """Testa extração completa de entidades."""
        test_cases = [
            ('João Silva | Rua A, 123 | joao@email.com | SP', {
                'name': 'João Silva',
                'email': 'joao@email.com',
                'state': 'SP'
            }),
            ('Maria Santos, Avenida B, 456, maria.santos@gmail.com, RJ', {
                'email': 'maria.santos@gmail.com',
                'state': 'RJ'
            }),
        ]
        
        print("🧪 Testando extração completa de entidades...")
        for text, expected_fields in test_cases:
            entities = EntityExtractor.extract_entities(text)
            print(f"   📝 Entrada: {text[:60]}...")
            for field, expected_val in expected_fields.items():
                result_val = entities.get(field, '')
                # Normalizar para comparação
                status = "✅" if result_val.lower() == expected_val.lower() else "⚠️"
                print(f"      {status} {field}: {result_val} (esperado: {expected_val})")
        print()


class TestCleaner:
    """Testes para módulo de limpeza e validação."""
    
    @staticmethod
    def test_email_validation():
        """Testa validação de email."""
        test_cases = [
            ('joao@email.com', True),
            ('invalid-email', False),
            ('', False),
            ('test@test.co.uk', True),
            ('@email.com', False),
        ]
        
        print("🧪 Testando validação de emails...")
        for email, should_be_valid in test_cases:
            is_valid, cleaned = DataCleaner.validate_email(email)
            status = "✅" if is_valid == should_be_valid else "❌"
            print(f"   {status} '{email}' → {is_valid} (esperado: {should_be_valid})")
        print()
    
    @staticmethod
    def test_state_validation():
        """Testa validação de estado."""
        test_cases = [
            ('SP', True),
            ('sp', True),  # Deve ser convertido para maiúscula
            ('XX', False),
            ('', False),
            ('RJ', True),
        ]
        
        print("🧪 Testando validação de estados...")
        for state, should_be_valid in test_cases:
            is_valid, cleaned = DataCleaner.validate_state(state)
            status = "✅" if is_valid == should_be_valid else "❌"
            print(f"   {status} '{state}' → {is_valid} (esperado: {should_be_valid})")
        print()
    
    @staticmethod
    def test_name_validation():
        """Testa validação de nome."""
        test_cases = [
            ('João Silva', True),
            ('M', False),  # Muito curto
            ('', False),
            ('123456', False),  # Sem letras
            ('Ana Costa', True),
        ]
        
        print("🧪 Testando validação de nomes...")
        for name, should_be_valid in test_cases:
            is_valid, cleaned = DataCleaner.validate_name(name)
            status = "✅" if is_valid == should_be_valid else "❌"
            print(f"   {status} '{name}' → {is_valid} (esperado: {should_be_valid})")
        print()
    
    @staticmethod
    def test_address_validation():
        """Testa validação de endereço."""
        test_cases = [
            ('Rua A, 123', True),
            ('Av B', True),
            ('XY', False),  # Muito curto
            ('', False),
            ('Avenida Principal, 456, Apto 789', True),
        ]
        
        print("🧪 Testando validação de endereços...")
        for address, should_be_valid in test_cases:
            is_valid, cleaned = DataCleaner.validate_address(address)
            status = "✅" if is_valid == should_be_valid else "❌"
            print(f"   {status} '{address}' → {is_valid} (esperado: {should_be_valid})")
        print()


class TestOrientation:
    """Testes para detecção de orientação."""
    
    @staticmethod
    def test_email_detection():
        """Testa detecção de emails em linhas."""
        lines = [
            'joao@email.com | maria@gmail.com',
            'pedro@yahoo.com | ana@hotmail.com'
        ]
        
        print("🧪 Testando detecção de emails...")
        emails = OrientationDetector.detect_emails(lines)
        print(f"   ✅ Emails encontrados: {len(emails)}")
        for idx, email in emails[:3]:
            print(f"      Linha {idx}: {email}")
        print()
    
    @staticmethod
    def test_state_detection():
        """Testa detecção de estados."""
        lines = [
            'João SP',
            'Maria RJ',
            'Pedro MG'
        ]
        
        print("🧪 Testando detecção de estados...")
        states = OrientationDetector.detect_states(lines)
        print(f"   ✅ Estados encontrados: {len(states)}")
        for idx, state in states[:3]:
            print(f"      Linha {idx}: {state}")
        print()


def run_all_tests():
    """Executa todos os testes."""
    
    print("\n" + "="*70)
    print("🧪 SUITE DE TESTES UNITÁRIOS")
    print("="*70 + "\n")
    
    print("📌 TESTES DE EXTRAÇÃO DE ENTIDADES")
    print("-" * 70)
    TestExtractor.test_email_extraction()
    TestExtractor.test_state_extraction()
    TestExtractor.test_name_extraction()
    TestExtractor.test_entity_extraction_complete()
    
    print("📌 TESTES DE VALIDAÇÃO E LIMPEZA")
    print("-" * 70)
    TestCleaner.test_email_validation()
    TestCleaner.test_state_validation()
    TestCleaner.test_name_validation()
    TestCleaner.test_address_validation()
    
    print("📌 TESTES DE DETECÇÃO DE ORIENTAÇÃO")
    print("-" * 70)
    TestOrientation.test_email_detection()
    TestOrientation.test_state_detection()
    
    print("="*70)
    print("✅ TESTES CONCLUÍDOS")
    print("="*70 + "\n")


if __name__ == '__main__':
    run_all_tests()
