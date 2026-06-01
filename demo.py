"""
Script de Demonstração: Mostra inputs e outputs de forma clara e visual.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))


def print_section(title):
    """Imprime um título de seção."""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")


def demonstrate_file_processing(input_file, output_file):
    """Demonstra o processamento de um arquivo."""
    
    base_name = Path(input_file).stem
    
    print_section(f"📄 DEMONSTRAÇÃO: {base_name}")
    
    # ENTRADA
    print("📥 ENTRADA (Input)")
    print("-" * 80)
    
    with open(input_file, 'r', encoding='utf-8') as f:
        input_lines = f.readlines()
    
    print(f"Arquivo: {input_file}")
    print(f"Total de linhas: {len(input_lines)}")
    print(f"\nPrimeiras 5 linhas (ou tudo se < 5):\n")
    
    for i, line in enumerate(input_lines[:5], 1):
        print(f"  {i}: {line.rstrip()}")
    
    if len(input_lines) > 5:
        print(f"\n  ... (+{len(input_lines) - 5} linhas)")
    
    # SAÍDA
    print("\n\n📤 SAÍDA (Output - Dados Limpos)")
    print("-" * 80)
    
    with open(output_file, 'r', encoding='utf-8') as f:
        output_lines = f.readlines()
    
    print(f"Arquivo: {output_file}")
    print(f"Total de registros processados: {len(output_lines)}")
    print(f"\nRegistros limpos (formato: nome | endereço | email | estado):\n")
    
    for i, line in enumerate(output_lines[:10], 1):
        print(f"  {i}: {line.rstrip()}")
    
    if len(output_lines) > 10:
        print(f"\n  ... (+{len(output_lines) - 10} registros)")
    
    # COMPARAÇÃO
    print("\n\n🔄 TRANSFORMAÇÃO VISUAL")
    print("-" * 80)
    
    print("\nExemplo de linha processada (primeira linha com email):\n")
    
    # Encontrar primeira linha com email
    input_with_email = None
    output_with_all = None
    
    for in_line in input_lines:
        if '@' in in_line:
            input_with_email = in_line.rstrip()
            break
    
    if output_lines:
        output_with_all = output_lines[1].rstrip() if len(output_lines) > 1 else output_lines[0].rstrip()
    
    if input_with_email:
        print(f"  INPUT:  {input_with_email[:100]}")
    
    if output_with_all:
        print(f"  OUTPUT: {output_with_all[:100]}")


def demonstrate_validation_data(validation_file):
    """Demonstra dados de validação."""
    
    print("\n\n📊 RELATÓRIO DE VALIDAÇÃO")
    print("-" * 80)
    
    import csv
    
    with open(validation_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    print(f"Arquivo: {validation_file}")
    print(f"Total de registros: {len(rows)}\n")
    
    # Contar status
    valid_count = sum(1 for r in rows if r.get('record_usable') == 'sim')
    
    print(f"Status dos registros:")
    print(f"  ✅ Usáveis: {valid_count}")
    print(f"  ⚠️  Não usáveis: {len(rows) - valid_count}\n")
    
    print(f"Amostra dos primeiros 3 registros:\n")
    
    for i, row in enumerate(rows[:3], 1):
        status_symbol = "✅" if row.get('record_usable') == 'sim' else "⚠️"
        print(f"  {status_symbol} Linha {row.get('line_num')}:")
        print(f"     Input:  {row.get('input_line', '?')[:60]}...")
        print(f"     Output: {row.get('output_line', '?')[:60]}...")
        print(f"     Status: {row.get('name_status')} | {row.get('email_status')} | {row.get('state_status')}")
        print()


def main():
    """Função principal."""
    
    # Usar o CWD como base (assumindo que o script é executado do projeto root)
    base_dir = Path.cwd()
    
    # Se não estamos no diretório certo, procurar pelo diretório parent
    if not (base_dir / 'data').exists():
        # Tentar parent
        parent = base_dir.parent
        if (parent / 'file-ingestion-python' / 'data').exists():
            base_dir = parent / 'file-ingestion-python'
        else:
            print(f"❌ Não consegui encontrar o diretório de dados")
            print(f"   CWD: {base_dir}")
            return
    
    # Dados para demonstração
    demos = [
        {
            'name': 'Dados Limpos (TXT)',
            'input': base_dir / 'data/input/test_data_clean.txt',
            'output': base_dir / 'data/output/test_data_clean_cleaned.txt',
            'validation': base_dir / 'data/validation/test_data_clean_validation.csv'
        },
        {
            'name': 'Dados Desordenados (CSV)',
            'input': base_dir / 'data/input/test_data_messy.csv',
            'output': base_dir / 'data/output/test_data_messy_cleaned.txt',
            'validation': base_dir / 'data/validation/test_data_messy_validation.csv'
        },
        {
            'name': 'Dados Muito Bagunçados (TXT)',
            'input': base_dir / 'data/input/test_data_very_messy.txt',
            'output': base_dir / 'data/output/test_data_very_messy_cleaned.txt',
            'validation': base_dir / 'data/validation/test_data_very_messy_validation.csv'
        },
        {
            'name': 'Planilha Excel (XLSX)',
            'input': base_dir / 'data/input/test_data_excel.xlsx',
            'output': base_dir / 'data/output/test_data_excel_cleaned.txt',
            'validation': base_dir / 'data/validation/test_data_excel_validation.csv'
        },
        {
            'name': 'Documento Word (DOCX)',
            'input': base_dir / 'data/input/test_data_docx.docx',
            'output': base_dir / 'data/output/test_data_docx_cleaned.txt',
            'validation': base_dir / 'data/validation/test_data_docx_validation.csv'
        }
    ]
    
    print("\n" + "🎯 "*40)
    print("  DEMONSTRAÇÃO VISUAL DO PIPELINE DE LIMPEZA DE DADOS")
    print("🎯 "*40)
    
    for demo in demos:
        if not Path(demo['input']).exists():
            print(f"\n⚠️  Arquivo não encontrado: {demo['input']}")
            continue
        
        try:
            demonstrate_file_processing(str(demo['input']), str(demo['output']))
            
            if Path(demo['validation']).exists():
                demonstrate_validation_data(str(demo['validation']))
        
        except Exception as e:
            print(f"\n❌ Erro: {str(e)}")
    
    print("\n\n" + "="*80)
    print("✅ DEMONSTRAÇÃO CONCLUÍDA")
    print("="*80)
    
    print("""
📂 Arquivos gerados:
   - data/output/*.txt           → Dados limpos no formato padrão
   - data/validation/*_validation.csv  → Relatórios detalhados por linha
   - data/validation/*_stats.txt  → Estatísticas de processamento

📊 Formato de saída padrão:
   nome | endereço | email | estado
   
   Campos inválidos são marcados como "não usável"

🔍 Para investigar mais, verifique:
   """)
    
    print(f"   data/validation/ → Arquivos CSV com análise detalhada")


if __name__ == '__main__':
    main()
