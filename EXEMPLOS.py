"""
EXEMPLOS DE USO DO PIPELINE DE LIMPEZA DE DADOS

Este arquivo contém exemplos práticos de como usar cada módulo do pipeline.
"""

# ============================================================================
# EXEMPLO 1: Usar o Pipeline Completo (Forma mais Fácil)
# ============================================================================

from src.pipeline import DataCleaningPipeline

def exemplo_pipeline_completo():
    """
    Forma mais fácil: deixe o pipeline fazer todo o trabalho.
    Ele processa o arquivo e gera 3 outputs automaticamente.
    """
    
    # Criar instância do pipeline
    pipeline = DataCleaningPipeline(
        output_dir='data/output',
        validation_dir='data/validation'
    )
    
    # Processar um arquivo (qualquer formato suportado)
    output_file = pipeline.process_file(
        filepath='dados.csv',
        verbose=True  # Mostra progresso detalhado
    )
    
    print(f"\n✅ Arquivo processado: {output_file}")


# ============================================================================
# EXEMPLO 2: Usar Módulos Individuais (Para Controle Total)
# ============================================================================

from src.readers import FileReader
from src.orientation_detector import OrientationDetector
from src.extractor import EntityExtractor
from src.cleaner import DataCleaner

def exemplo_modulos_individuais():
    """
    Usar cada módulo individualmente para ter controle total do processo.
    """
    
    # PASSO 1: Ler arquivo em qualquer formato
    print("PASSO 1: Leitura")
    lines = FileReader.read_file('dados.xlsx')
    print(f"  Lidas {len(lines)} linhas\n")
    
    # PASSO 2: Detectar orientação (se necessário)
    print("PASSO 2: Detecção de Orientação")
    lines_corrected, orientation = OrientationDetector.detect_and_correct_orientation(lines)
    print(f"  Orientação: {orientation}\n")
    
    # PASSO 3: Extrair entidades de cada linha
    print("PASSO 3: Extração de Entidades")
    for idx, line in enumerate(lines_corrected[:3]):
        entities = EntityExtractor.extract_entities(line, verbose=True)
        print()
    
    # PASSO 4: Validar e limpar
    print("\nPASSO 4: Validação e Limpeza")
    exemplo_line = lines_corrected[0]
    entities = EntityExtractor.extract_entities(exemplo_line)
    cleaned = DataCleaner.clean_entities(entities)
    output_values = DataCleaner.get_output_values(cleaned)
    output_line = DataCleaner.create_output_line(output_values)
    
    print(f"  Input:  {exemplo_line}")
    print(f"  Output: {output_line}\n")


# ============================================================================
# EXEMPLO 3: Processar Apenas Leitura (Testar Diferentes Formatos)
# ============================================================================

def exemplo_leitura_multiplos_formatos():
    """
    Testar a leitura de diferentes formatos sem processar os dados.
    """
    
    arquivos = [
        'dados.txt',      # Texto simples
        'dados.csv',      # Planilha de valores separados por vírgula
        'dados.xlsx',     # Excel
        'dados.docx',     # Word
    ]
    
    print("Testando leitura de múltiplos formatos:\n")
    
    for arquivo in arquivos:
        try:
            lines = FileReader.read_file(arquivo)
            print(f"✅ {arquivo:15} → {len(lines)} linhas")
            
            # Mostrar primeiro registro
            if lines:
                print(f"   Amostra: {lines[0][:60]}...\n")
        
        except FileNotFoundError:
            print(f"❌ {arquivo:15} → Arquivo não encontrado\n")


# ============================================================================
# EXEMPLO 4: Processar com Opções Personalizadas
# ============================================================================

def exemplo_opcoes_personalizadas():
    """
    Personalizar o comportamento do pipeline modificando limites de validação.
    """
    
    from src.cleaner import DataCleaner
    
    # Mudar limites de validação temporariamente
    original_min_name = DataCleaner.MIN_NAME_LENGTH
    
    # Aceitar nomes mais curtos
    DataCleaner.MIN_NAME_LENGTH = 2
    
    # Processar
    pipeline = DataCleaningPipeline()
    output_file = pipeline.process_file('dados.csv')
    
    # Restaurar original
    DataCleaner.MIN_NAME_LENGTH = original_min_name
    
    print(f"✅ Processado com configuração personalizada")


# ============================================================================
# EXEMPLO 5: Analisar um Arquivo Sem Processar
# ============================================================================

def exemplo_diagnostico():
    """
    Diagnosticar problemas em um arquivo antes de processar.
    """
    
    lines = FileReader.read_file('dados.csv')
    
    print(f"📊 DIAGNÓSTICO DO ARQUIVO\n")
    print(f"Total de linhas: {len(lines)}")
    print(f"Média de caracteres por linha: {sum(len(l) for l in lines) // len(lines)}")
    
    # Verificar orientação
    is_column = OrientationDetector.is_column_oriented(lines)
    if is_column:
        print(f"⚠️  AVISO: Dados podem estar transpostos!")
    
    # Verificar emails
    emails = OrientationDetector.detect_emails(lines)
    print(f"Emails encontrados: {len(emails)}")
    
    # Verificar estados
    states = OrientationDetector.detect_states(lines)
    print(f"Estados encontrados: {len(states)}")
    
    # Mostrar amostra
    print(f"\nPrimeiras 3 linhas:")
    for i, line in enumerate(lines[:3], 1):
        print(f"  {i}: {line[:70]}...")


# ============================================================================
# EXEMPLO 6: Processar e Salvar em Diferentes Formatos
# ============================================================================

def exemplo_exportar_dados_limpos():
    """
    Depois de processar, os dados estão disponíveis para exportar.
    """
    
    from pathlib import Path
    
    pipeline = DataCleaningPipeline()
    pipeline.process_file('dados.csv')
    
    # Os dados processados estão em pipeline.processed_data
    print(f"\n✅ {len(pipeline.processed_data)} registros processados\n")
    
    # Exemplo: Exportar em CSV
    import csv
    
    with open('dados_exportados.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter='|')
        writer.writerow(['nome', 'endereço', 'email', 'estado'])
        
        for record in pipeline.processed_data:
            output_line = record['output_line']
            fields = [f.strip() for f in output_line.split('|')]
            writer.writerow(fields)
    
    print("✅ Dados exportados para dados_exportados.csv")


# ============================================================================
# EXEMPLO 7: Processar Múltiplos Arquivos em Lote
# ============================================================================

def exemplo_processar_lote():
    """
    Processar vários arquivos em sequência.
    """
    
    from pathlib import Path
    
    # Listar todos os CSVs em um diretório
    arquivos = list(Path('data/input').glob('*.csv'))
    
    print(f"Processando {len(arquivos)} arquivos...\n")
    
    pipeline = DataCleaningPipeline()
    resultados = {}
    
    for arquivo in arquivos:
        try:
            output = pipeline.process_file(str(arquivo), verbose=False)
            resultados[arquivo.name] = {
                'status': 'sucesso',
                'registros': len(pipeline.processed_data)
            }
            
            # Reset para próximo arquivo
            pipeline.processed_data = []
            pipeline.validation_logs = []
            
        except Exception as e:
            resultados[arquivo.name] = {
                'status': 'erro',
                'mensagem': str(e)
            }
    
    # Mostrar resumo
    print(f"\n📋 RESUMO\n")
    for arquivo, resultado in resultados.items():
        status = "✅" if resultado['status'] == 'sucesso' else "❌"
        print(f"{status} {arquivo}")


# ============================================================================
# EXEMPLO 8: Testar Extrator Individualmente
# ============================================================================

def exemplo_testar_extrator():
    """
    Testar o módulo de extração com diferentes tipos de dados.
    """
    
    test_cases = [
        "João Silva | Rua A, 123 | joao@email.com | SP",
        "Maria Santos, Avenida B 456, maria@gmail.com, RJ",
        "xxxxx | lixo | dados_ruins | estranho",
        "Pedro Oliveira, pedro@yahoo.com.br, Rua C, MG",
        "Anna Costa Anna Costa, Travessa C, 789, , , CPF: 123.456.789-00",
    ]
    
    print("Testando extrator com diferentes inputs:\n")
    
    for i, line in enumerate(test_cases, 1):
        print(f"Input {i}: {line}")
        entities = EntityExtractor.extract_entities(line)
        
        print(f"  Nome: {entities['name']}")
        print(f"  Email: {entities['email']}")
        print(f"  Endereço: {entities['address']}")
        print(f"  Estado: {entities['state']}\n")


# ============================================================================
# EXEMPLO 9: Validação Customizada
# ============================================================================

def exemplo_validacao_customizada():
    """
    Criar regras de validação customizadas.
    """
    
    def validar_custom(entities):
        """Adicionar regras de validação customizadas."""
        
        # Regra 1: Nome não pode conter números
        if any(char.isdigit() for char in entities['name']):
            entities['name'] = 'não usável'
        
        # Regra 2: Email deve conter domínio específico (exemplo)
        # if 'empresa.com' not in entities['email']:
        #     entities['email'] = 'não usável'
        
        # Regra 3: Endereço deve ter número
        if not any(char.isdigit() for char in entities['address']):
            entities['address'] = 'não usável'
        
        return entities
    
    # Testar
    line = "Maria Silva 123 | Rua sem numero | maria@email.com | SP"
    entities = EntityExtractor.extract_entities(line)
    
    print("Antes de validação customizada:")
    print(f"  {entities}\n")
    
    entities = validar_custom(entities)
    
    print("Depois de validação customizada:")
    print(f"  {entities}")


# ============================================================================
# EXEMPLO 10: Gerar Relatório Detalhado
# ============================================================================

def exemplo_gerar_relatorio():
    """
    Gerar um relatório detalhado do processamento.
    """
    
    pipeline = DataCleaningPipeline()
    pipeline.process_file('dados.csv', verbose=False)
    
    # Analisar resultados
    total = len(pipeline.processed_data)
    valid = pipeline.stats['valid_records']
    partial = pipeline.stats['partial_valid_records']
    invalid = pipeline.stats['invalid_records']
    
    print(f"""
    📊 RELATÓRIO DE PROCESSAMENTO
    {'='*50}
    
    Total de registros:     {total}
    Completamente válidos:  {valid} ({valid*100//total}%)
    Parcialmente válidos:   {partial} ({partial*100//total}%)
    Inválidos:              {invalid} ({invalid*100//total}%)
    
    Campos mais problemáticos:
    """)
    
    # Contar campos inválidos
    field_issues = {
        'nome': 0,
        'endereço': 0,
        'email': 0,
        'estado': 0
    }
    
    for record in pipeline.processed_data:
        validation = record['validation']
        if validation['name_status'] == 'inválido':
            field_issues['nome'] += 1
        if validation['address_status'] == 'inválido':
            field_issues['endereço'] += 1
        if validation['email_status'] == 'inválido':
            field_issues['email'] += 1
        if validation['state_status'] == 'inválido':
            field_issues['estado'] += 1
    
    for field, count in sorted(field_issues.items(), key=lambda x: -x[1]):
        if count > 0:
            print(f"    • {field}: {count} registros")


# ============================================================================
# MAIN: Executar Exemplos
# ============================================================================

if __name__ == '__main__':
    import sys
    
    exemplos = {
        '1': ('Pipeline Completo', exemplo_pipeline_completo),
        '2': ('Módulos Individuais', exemplo_modulos_individuais),
        '3': ('Múltiplos Formatos', exemplo_leitura_multiplos_formatos),
        '4': ('Opções Personalizadas', exemplo_opcoes_personalizadas),
        '5': ('Diagnóstico', exemplo_diagnostico),
        '6': ('Exportar Dados', exemplo_exportar_dados_limpos),
        '7': ('Processar Lote', exemplo_processar_lote),
        '8': ('Testar Extrator', exemplo_testar_extrator),
        '9': ('Validação Customizada', exemplo_validacao_customizada),
        '10': ('Relatório Detalhado', exemplo_gerar_relatorio),
    }
    
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║  EXEMPLOS DE USO - Pipeline de Limpeza de Dados               ║
    ╚════════════════════════════════════════════════════════════════╝
    
    Escolha um exemplo para executar:
    """)
    
    for num, (nome, _) in exemplos.items():
        print(f"  {num}. {nome}")
    
    print("\n  0. Executar todos")
    print("  Q. Sair\n")
    
    escolha = input("Digite a opção: ").strip().upper()
    
    if escolha == 'Q':
        sys.exit()
    
    elif escolha == '0':
        for num, (nome, func) in exemplos.items():
            print(f"\n{'='*60}")
            print(f"  Exemplo {num}: {nome}")
            print('='*60)
            try:
                func()
            except Exception as e:
                print(f"❌ Erro: {e}")
    
    elif escolha in exemplos:
        nome, func = exemplos[escolha]
        print(f"\n{'='*60}")
        print(f"  {nome}")
        print('='*60 + '\n')
        try:
            func()
        except Exception as e:
            print(f"❌ Erro: {e}")
            import traceback
            traceback.print_exc()
    
    else:
        print("❌ Opção inválida")
